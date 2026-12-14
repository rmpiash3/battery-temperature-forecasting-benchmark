"""Revision v2: re-train the sequence models and the adaptive gate on the cleaned data.

Re-implements, on oxford_v2_grid.pkl / calce_v2_grid.pkl (see preprocess_v2.py):
  - GRU, LSTM, Transformer point forecasters      (was 18_sota_sequence_baselines)
  - physics-informed GRU ("Physics-v2")           (was 20_physics_informed_v2)
  - hybrid-conformal tree ensemble                (was 13_.../train_uapbdt_trd_hybrid_ensemble.py)
  - adaptive gate (physics vs hybrid)             (was 22_physics_v2_adaptive_gate)
Architectures, losses and the gate rule are kept as in the original scripts; the changes are
the data, transferable features (C-rate, W/Ah), a sequence of 16 x 30 s = 8 min in every dataset,
increment targets for the tree models, identical evaluation rows for every model (C21),
three seeds (C19) and persistence skill scores (C18).

Usage:  python train_sequence_models_v2.py [--horizon 60] [--seeds 42 43 44] [--quick]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import norm
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from torch import nn

HERE = Path(__file__).resolve().parent
OUT = HERE / "sequence_models_v2_outputs"
GRID_S = 30.0
SEQ_LEN = 16
SAFE_TEMP_C = 45.0
FEATURES = [
    "cell_temperature_C", "ambient_temperature_C", "temp_delta_ambient_C", "voltage_V",
    "c_rate", "c_rate_abs", "c_rate_ma_5min", "c_rate_rms_5min", "temp_ma_5min",
    "dT_dt_60s_C_per_s", "dT_dt_5min_C_per_s", "heat_proxy_W_per_Ah", "heat_proxy_ma_5min",
]
FI = {c: i for i, c in enumerate(FEATURES)}
PHYS_RAW = ["cell_temperature_C", "ambient_temperature_C", "c_rate_abs", "voltage_V",
            "dT_dt_60s_C_per_s", "heat_proxy_W_per_Ah"]
OOD_FEATURES = ["cell_temperature_C", "ambient_temperature_C", "temp_delta_ambient_C", "c_rate_rms_5min", "voltage_V"]
BINS = [-np.inf, 30, 35, 40, 45, np.inf]
BIN_LABELS = ["<30", "30-35", "35-40", "40-45", ">=45"]
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


# ------------------------------------------------------------------ data
class Frame:
    """Numpy view of a grid dataframe with valid sequence ends."""

    def __init__(self, df: pd.DataFrame, target: str, split_col: str | None):
        self.df = df.reset_index(drop=True)
        self.X = self.df[FEATURES].to_numpy(np.float32)
        self.y = self.df[target].to_numpy(np.float32)
        self.split = self.df[split_col].to_numpy() if split_col else np.full(len(self.df), "all", dtype=object)
        key = (self.df["segment_id"].astype(str) + "|" + pd.Series(self.split).astype(str)).to_numpy()
        # history rows need valid features; the end row additionally needs a valid target
        valid = np.isfinite(self.X).all(axis=1)
        prev_valid = np.r_[False, valid[:-1]]
        new_key = np.r_[True, key[1:] != key[:-1]]
        start = valid & (~prev_valid | new_key)
        block = np.cumsum(start)
        cnt = pd.Series(valid.astype(np.int32)).groupby(block).cumsum().to_numpy()
        self.end_ok = valid & np.isfinite(self.y) & (cnt >= SEQ_LEN)

    def ends(self, split_value: str | None, n_max: int | None, seed: int) -> np.ndarray:
        ok = self.end_ok if split_value is None else self.end_ok & (self.split == split_value)
        e = np.flatnonzero(ok)
        if n_max is not None and len(e) > n_max:
            e = np.sort(np.random.default_rng(seed).choice(e, n_max, replace=False))
        return e

    def windows(self, ends: np.ndarray) -> np.ndarray:
        return self.X[ends[:, None] + np.arange(-SEQ_LEN + 1, 1)[None, :]]


# ------------------------------------------------------------------ models
class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 64):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        pos = torch.arange(max_len, dtype=torch.float32).unsqueeze(1)
        div = torch.exp(torch.arange(0, d_model, 2, dtype=torch.float32) * (-math.log(10000.0) / d_model))
        pe[:, 0::2], pe[:, 1::2] = torch.sin(pos * div), torch.cos(pos * div)
        self.register_buffer("pe", pe.unsqueeze(0), persistent=False)

    def forward(self, x):
        return x + self.pe[:, : x.size(1)]


class SequenceRegressor(nn.Module):
    """Point forecaster of the standardised temperature increment (as 18_sota_sequence_baselines)."""

    def __init__(self, n_features: int, kind: str, hidden: int = 64, dropout: float = 0.10):
        super().__init__()
        self.kind = kind
        if kind == "gru":
            self.backbone = nn.GRU(n_features, hidden, batch_first=True)
        elif kind == "lstm":
            self.backbone = nn.LSTM(n_features, hidden, batch_first=True)
        elif kind == "transformer":
            self.proj = nn.Linear(n_features, hidden)
            self.pos = PositionalEncoding(hidden)
            layer = nn.TransformerEncoderLayer(hidden, 4, hidden * 4, dropout, batch_first=True, activation="gelu")
            self.backbone = nn.TransformerEncoder(layer, num_layers=2)
        self.head = nn.Sequential(nn.LayerNorm(hidden), nn.Linear(hidden, hidden), nn.GELU(),
                                  nn.Dropout(dropout), nn.Linear(hidden, 1))

    def forward(self, x):
        if self.kind == "gru":
            rep = self.backbone(x)[1][-1]
        elif self.kind == "lstm":
            rep = self.backbone(x)[1][0][-1]
        else:
            rep = self.backbone(self.pos(self.proj(x)))[:, -1, :]
        return self.head(rep).squeeze(-1)


class PhysicsGRU(nn.Module):
    """Physics-informed probabilistic GRU (as 20_physics_informed_v2, quantities per Ah of capacity)."""

    def __init__(self, n_features: int, hidden: int = 64, dropout: float = 0.10):
        super().__init__()
        self.encoder = nn.GRU(n_features, hidden, batch_first=True)
        self.shared = nn.Sequential(nn.LayerNorm(hidden), nn.Linear(hidden, hidden), nn.SiLU(), nn.Dropout(dropout))
        self.forecast_head = nn.Linear(hidden, 2)
        self.thermal_head = nn.Linear(hidden, 5)

    def forward(self, x):
        rep = self.shared(self.encoder(x)[1][-1])
        f, th = self.forecast_head(rep), self.thermal_head(rep)
        sp = nn.functional.softplus
        params = {"inv_mcp": sp(th[:, 0]) + 1e-4, "cooling": sp(th[:, 1]) + 1e-4,
                  "joule_scale": sp(th[:, 2]) + 1e-4, "ohmic_scale": sp(th[:, 3]) + 1e-4, "bias_heat": th[:, 4]}
        return f[:, 0], torch.clamp(f[:, 1], -8.0, 4.0), params

    @staticmethod
    def physics_delta(raw, p, horizon):
        temp, amb, c_abs, volt, dtdt, q_joule = (raw[:, i] for i in range(6))
        net = (p["joule_scale"] * torch.clamp(q_joule, min=0) + p["ohmic_scale"] * c_abs * volt.abs() * 0.05
               + p["bias_heat"] + 0.1 * dtdt * GRID_S - p["cooling"] * (temp - amb))
        return horizon * p["inv_mcp"] * net


# ------------------------------------------------------------------ training helpers
def norm_stats(fr: Frame, ends: np.ndarray):
    last = fr.X[ends]
    mu, sd = last.mean(0), last.std(0)
    sd[sd < 1e-6] = 1.0
    inc = fr.y[ends] - fr.X[ends, FI["cell_temperature_C"]]
    return mu, sd, float(inc.mean()), float(max(inc.std(), 1e-6))


def batches(n: int, bs: int, shuffle: bool, rng):
    order = rng.permutation(n) if shuffle else np.arange(n)
    for s in range(0, n, bs):
        yield order[s : s + bs]


def to_t(a):
    return torch.from_numpy(np.ascontiguousarray(a, dtype=np.float32)).to(DEVICE)


def predict_seq(model, fr: Frame, ends, st, physics: bool):
    mu, sd, tm, ts = st
    model.eval()
    means, stds = [], []
    with torch.no_grad():
        for s in range(0, len(ends), 4096):
            e = ends[s : s + 4096]
            x = to_t((fr.windows(e) - mu) / sd)
            if physics:
                m, lv, _ = model(x)
                stds.append(np.sqrt(np.exp(lv.cpu().numpy())) * ts)
            else:
                m = model(x)
            means.append(fr.X[e, FI["cell_temperature_C"]] + m.cpu().numpy() * ts + tm)
    return np.concatenate(means), (np.concatenate(stds) if physics else None)


def train_seq(kind: str, fr: Frame, tr_e, va_e, horizon: float, seed: int, epochs: int):
    seed_everything(seed)
    st = norm_stats(fr, tr_e)
    mu, sd, tm, ts = st
    physics = kind == "physics_gru"
    model = (PhysicsGRU(len(FEATURES)) if physics else SequenceRegressor(len(FEATURES), kind)).to(DEVICE)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    rng = np.random.default_rng(seed)
    temp_now = fr.X[:, FI["cell_temperature_C"]]
    raw_idx = [FI[c] for c in PHYS_RAW]
    best, best_state, hist = float("inf"), None, []
    for ep in range(epochs):
        model.train()
        losses = []
        for b in batches(len(tr_e), 512, True, rng):
            e = tr_e[b]
            x = to_t((fr.windows(e) - mu) / sd)
            inc = fr.y[e] - temp_now[e]
            yz = to_t((inc - tm) / ts)
            opt.zero_grad()
            if physics:
                m, lv, p = model(x)
                inc_t = to_t(inc)
                pred_inc = m * ts + tm
                phys = PhysicsGRU.physics_delta(to_t(fr.X[e][:, raw_idx]), p, horizon)
                nll = 0.5 * (lv + (yz - m) ** 2 / torch.exp(lv)).mean()
                loss = (nll + 0.10 * nn.functional.smooth_l1_loss(pred_inc, inc_t)
                        + 0.12 * nn.functional.smooth_l1_loss(pred_inc, phys)
                        + 0.15 * nn.functional.smooth_l1_loss(phys / horizon, inc_t / horizon)
                        + 0.01 * p["bias_heat"].pow(2).mean() + 0.001 * p["inv_mcp"].mean() + 0.001 * p["cooling"].mean())
            else:
                loss = nn.functional.smooth_l1_loss(model(x), yz)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            opt.step()
            losses.append(float(loss.detach()))
        pv, _ = predict_seq(model, fr, va_e, st, physics)
        vr = float(np.sqrt(np.mean((pv - fr.y[va_e]) ** 2)))
        hist.append({"epoch": ep + 1, "train_loss": float(np.mean(losses)), "val_rmse_C": vr})
        if vr < best:
            best, best_state = vr, {k: v.detach().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    return model, st, hist


def tree_models(seed: int):
    return {
        "ridge": Pipeline([("s", StandardScaler()), ("m", Ridge(alpha=1.0))]),
        "hist_gradient_boosting": HistGradientBoostingRegressor(max_iter=200, max_leaf_nodes=31, learning_rate=0.08,
                                                                l2_regularization=0.02, random_state=seed),
        "extra_trees": ExtraTreesRegressor(n_estimators=80, max_depth=18, min_samples_leaf=5, random_state=seed, n_jobs=-1),
    }


def hybrid_components(trees, fr: Frame, ends, horizon):
    x = fr.X[ends]
    cur = x[:, FI["cell_temperature_C"]].astype(np.float64)
    comp = {k: cur + m.predict(x) for k, m in trees.items()}
    comp["persistence"] = cur
    comp["thermal_slope"] = cur + horizon * np.clip(x[:, FI["dT_dt_5min_C_per_s"]], -0.2, 0.2)
    return pd.DataFrame(comp)


def fit_hybrid_weights(comp: pd.DataFrame, y: np.ndarray, step: float = 0.05):
    names = list(comp.columns)
    P = comp.to_numpy()
    vals = np.round(np.arange(0, 1 + 1e-9, step), 4)
    grid = np.array([w for w in itertools.product(vals, repeat=len(names)) if abs(sum(w) - 1) < 1e-6])
    best, best_w = float("inf"), None
    for s in range(0, len(grid), 500):
        g = grid[s : s + 500]
        r = np.sqrt(((P @ g.T - y[:, None]) ** 2).mean(0))
        i = int(np.argmin(r))
        if r[i] < best:
            best, best_w = float(r[i]), g[i]
    return dict(zip(names, best_w.tolist())), best


def ood_score(fr: Frame, ends, mean, std):
    cols = [FI[c] for c in OOD_FEATURES]
    return (np.abs((fr.X[ends][:, cols] - mean) / std)).mean(1)


# ------------------------------------------------------------------ metrics
def metrics_row(y, p, persist, std=None):
    e = p - y
    rmse = float(np.sqrt(np.mean(e**2)))
    rp = float(np.sqrt(np.mean((persist - y) ** 2)))
    row = {"rmse_C": rmse, "mae_C": float(np.mean(np.abs(e))), "bias_C": float(np.mean(e)),
           "max_abs_error_C": float(np.max(np.abs(e))), "rmse_persistence_C": rp,
           "skill_vs_persistence": 1 - rmse / rp if rp > 0 else np.nan}
    if std is not None:
        lo, hi = p - 1.645 * std, p + 1.645 * std
        row["picp90"] = float(np.mean((y >= lo) & (y <= hi)))
        row["mpiw90_C"] = float(np.mean(hi - lo))
        lab = (y >= SAFE_TEMP_C).astype(int)
        if 0 < lab.sum() < len(lab):
            row["auroc_ge45"] = float(roc_auc_score(lab, norm.sf(SAFE_TEMP_C, loc=p, scale=np.maximum(std, 1e-6))))
    return row


def bin_rows(y, p, base):
    out = []
    b = pd.cut(y, BINS, labels=BIN_LABELS, right=False)
    for lab in BIN_LABELS:
        m = np.asarray(b == lab)
        if m.sum():
            out.append({**base, "actual_bin_C": lab, "n": int(m.sum()),
                        "rmse_C": float(np.sqrt(np.mean((p[m] - y[m]) ** 2))), "bias_C": float(np.mean(p[m] - y[m]))})
    return out


def paired_bootstrap(y, p_a, p_b, n_boot=1000, seed=0):
    """CI of RMSE(a) - RMSE(b) on identical rows."""
    rng = np.random.default_rng(seed)
    ea, eb = (p_a - y) ** 2, (p_b - y) ** 2
    d = []
    for _ in range(n_boot):
        i = rng.integers(0, len(y), len(y))
        d.append(np.sqrt(ea[i].mean()) - np.sqrt(eb[i].mean()))
    d = np.asarray(d)
    return float(np.sqrt(ea.mean()) - np.sqrt(eb.mean())), float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))


# ------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizon", type=int, default=60)
    ap.add_argument("--seeds", type=int, nargs="+", default=[42, 43, 44])
    ap.add_argument("--epochs", type=int, default=8)
    ap.add_argument("--n-train", type=int, default=120_000)
    ap.add_argument("--n-eval", type=int, default=40_000)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    if a.quick:
        a.seeds, a.epochs, a.n_train, a.n_eval = [42], 1, 5_000, 3_000
    h = float(a.horizon)
    tgt = f"future_temp_C_h{a.horizon}"
    out = OUT / (f"h{a.horizon}" + ("_quick" if a.quick else ""))
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    ox = pd.read_pickle(HERE / "oxford_v2_grid.pkl")
    ca = pd.read_pickle(HERE / "calce_v2_grid.pkl")
    calce = Frame(ca, tgt, None)
    settings = {
        "oxford_cross_cell": (Frame(ox, tgt, "cross_cell_split"), {"oxford_cross_val": "val", "oxford_cross_test": "test"}),
        "oxford_chronological": (Frame(ox, tgt, "chronological_split"), {"oxford_chron_test": "test"}),
    }
    del ox

    metric_rows, bins_all, boot_rows, gate_info, hist_rows = [], [], [], [], []
    for setting, (fr, eval_map) in settings.items():
        evals = {name: (fr, fr.ends(sp, a.n_eval, 7)) for name, sp in eval_map.items()}
        if setting == "oxford_cross_cell":
            evals["calce_cx2_external"] = (calce, calce.ends(None, None, 7))
        for seed in a.seeds:
            tr_e = fr.ends("train", a.n_train, seed)
            va_e = fr.ends("val", a.n_eval, seed) if "val" in set(fr.split) else fr.ends("val", a.n_eval, seed)
            preds: dict[str, dict[str, tuple]] = {k: {} for k in evals}
            for name, (efr, ee) in evals.items():
                cur = efr.X[ee, FI["cell_temperature_C"]].astype(np.float64)
                preds[name]["persistence"] = (cur, None)

            # sequence models
            seq_models = {}
            for kind in ["gru", "lstm", "transformer", "physics_gru"]:
                ts0 = time.time()
                model, st, hist = train_seq(kind, fr, tr_e, va_e, h, seed, a.epochs)
                seq_models[kind] = (model, st)
                hist_rows += [{"setting": setting, "seed": seed, "model": kind, **r} for r in hist]
                for name, (efr, ee) in evals.items():
                    preds[name][kind] = predict_seq(model, efr, ee, st, kind == "physics_gru")
                print(f"[{time.time() - t0:6.0f}s] {setting} seed {seed} {kind} trained in {time.time() - ts0:.0f}s", flush=True)

            # hybrid-conformal branch (tree ensemble on increment target) + adaptive gate
            x_tr = fr.X[tr_e]
            inc_tr = fr.y[tr_e] - x_tr[:, FI["cell_temperature_C"]]
            trees = {k: m.fit(x_tr, inc_tr) for k, m in tree_models(seed).items()}
            comp_val = hybrid_components(trees, fr, va_e, h)
            w, _ = fit_hybrid_weights(comp_val, fr.y[va_e].astype(np.float64))
            wv = np.array([w[c] for c in comp_val.columns])
            q90 = float(np.quantile(np.abs(fr.y[va_e] - comp_val.to_numpy() @ wv), 0.90))
            ood_mean = fr.X[tr_e][:, [FI[c] for c in OOD_FEATURES]].mean(0)
            ood_std = fr.X[tr_e][:, [FI[c] for c in OOD_FEATURES]].std(0)
            ood_std[ood_std < 1e-6] = 1.0
            ood_thr = float(np.quantile(ood_score(fr, tr_e, ood_mean, ood_std), 0.95))
            amb_thr = float(fr.X[tr_e, FI["ambient_temperature_C"]].max())
            for name, (efr, ee) in evals.items():
                comp = hybrid_components(trees, efr, ee, h)
                for k in ["extra_trees", "hist_gradient_boosting", "ridge"]:
                    preds[name][f"{k}_increment"] = (comp[k].to_numpy(), None)
                hyb = comp.to_numpy() @ wv
                hyb_std = np.sqrt(comp.std(axis=1).to_numpy() ** 2 + (q90 / 1.645) ** 2)
                preds[name]["hybrid_conformal"] = (hyb, hyb_std)
                pp, ps = preds[name]["physics_gru"]
                use_phys = (efr.X[ee, FI["ambient_temperature_C"]] > amb_thr) | (ood_score(efr, ee, ood_mean, ood_std) > ood_thr)
                preds[name]["adaptive_gate"] = (np.where(use_phys, pp, hyb), np.where(use_phys, ps, hyb_std))
                gate_info.append({"setting": setting, "seed": seed, "eval_setting": name, "physics_branch_fraction": float(use_phys.mean()),
                                  "ood_threshold": ood_thr, "ambient_threshold_C": amb_thr, "conformal_q90_C": q90, **{f"w_{k}": v for k, v in w.items()}})

            # metrics on identical rows
            for name, (efr, ee) in evals.items():
                y = efr.y[ee].astype(np.float64)
                persist = preds[name]["persistence"][0]
                for model_name, (p, s) in preds[name].items():
                    base = {"horizon_s": a.horizon, "train_setting": setting, "eval_setting": name, "seed": seed, "model": model_name}
                    metric_rows.append({**base, "n_eval": len(y), "target_std_C": float(y.std()), **metrics_row(y, p, persist, s)})
                    bins_all += bin_rows(y, p, base)
                    if model_name != "persistence":
                        for ref in ["persistence", "extra_trees_increment"]:
                            if ref != model_name:
                                d, lo, hi = paired_bootstrap(y, p, preds[name][ref][0], 500 if not a.quick else 50, seed)
                                boot_rows.append({**base, "reference": ref, "rmse_diff_C": d, "ci95_lo": lo, "ci95_hi": hi})
                if seed == a.seeds[0]:
                    sample_idx = np.random.default_rng(0).choice(len(y), min(10_000, len(y)), replace=False)
                    dump = {"actual_future_temp_C": y[sample_idx], "current_temp_C": persist[sample_idx]}
                    for model_name in ["adaptive_gate", "physics_gru", "hybrid_conformal", "transformer", "lstm", "gru"]:
                        p, s = preds[name][model_name]
                        dump[f"{model_name}_mean_C"] = p[sample_idx]
                        if s is not None:
                            dump[f"{model_name}_std_C"] = s[sample_idx]
                    pd.DataFrame(dump).to_csv(out / f"predictions_{setting}_{name}_seed{seed}.csv", index=False)
            if setting == "oxford_cross_cell" and seed == a.seeds[0]:
                torch.save({k: {"state": m.state_dict(), "norm": st} for k, (m, st) in seq_models.items()}, out / "sequence_models_cross_cell_seed.pt")

    met = pd.DataFrame(metric_rows)
    met.to_csv(out / "metrics_per_seed.csv", index=False)
    pd.DataFrame(bins_all).to_csv(out / "bins_per_seed.csv", index=False)
    pd.DataFrame(boot_rows).to_csv(out / "paired_bootstrap.csv", index=False)
    pd.DataFrame(gate_info).to_csv(out / "gate_info.csv", index=False)
    pd.DataFrame(hist_rows).to_csv(out / "training_history.csv", index=False)
    num = [c for c in met.columns if c not in {"horizon_s", "train_setting", "eval_setting", "seed", "model"}]
    agg = met.groupby(["train_setting", "eval_setting", "model"])[num].agg(["mean", "std"])
    agg.columns = [f"{a_}_{b_}" for a_, b_ in agg.columns]
    agg = agg.reset_index().sort_values(["eval_setting", "rmse_C_mean"])
    agg.to_csv(out / "metrics_mean_std.csv", index=False)

    lines = [f"# Sequence models v2, h = {a.horizon} s", "",
             f"Seeds {a.seeds}; epochs {a.epochs}; train ends {a.n_train:,}; eval ends <= {a.n_eval:,}; runtime {time.time() - t0:.0f} s.", ""]
    for ev, g in agg.groupby("eval_setting"):
        cols = ["model", "rmse_C_mean", "rmse_C_std", "mae_C_mean", "bias_C_mean", "skill_vs_persistence_mean"]
        cols += [c for c in ["picp90_mean", "mpiw90_C_mean", "auroc_ge45_mean"] if c in g]
        lines += [f"## {ev} (n = {int(g['n_eval_mean'].iloc[0]):,}, target std {g['target_std_C_mean'].iloc[0]:.3f} C)", "",
                  "```", g[cols].round(4).to_string(index=False), "```", ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "run_config.json").write_text(json.dumps(vars(a) | {"features": FEATURES, "seq_len": SEQ_LEN, "grid_s": GRID_S,
                                                               "torch": torch.__version__}, indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
