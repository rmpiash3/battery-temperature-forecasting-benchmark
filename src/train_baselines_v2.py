"""Revision v2 baselines on the cleaned common-grid data (supervisor comments C17, C18, C22).

Changes relative to 12_baseline_models/train_baseline_models.py:
- uses oxford_v2_grid.pkl / calce_v2_grid.pkl from preprocess_v2.py (zero/sentinel rows removed);
- `time_s` (absolute experiment time) and the non-causal SOC estimate are no longer features;
- currents as C-rate, heat as W/Ah, so features transfer across cell sizes;
- every learned model is trained twice: absolute target T(t+h) and increment target T(t+h) - T(t);
- persistence is reported for every evaluation set, with skill = 1 - RMSE / RMSE_persistence
  on the identical rows;
- error and bias are reported by actual-temperature bin;
- horizons 60, 300 and 600 s.

Outputs: baseline_v2_metrics.csv, baseline_v2_bins.csv, baseline_v2_summary.md
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
HORIZONS = [60, 300, 600]
SEED = 123
N_TRAIN = 200_000
N_EVAL = 200_000
BINS = [-np.inf, 30, 35, 40, 45, np.inf]
BIN_LABELS = ["<30", "30-35", "35-40", "40-45", ">=45"]

FEATURES = [
    "cell_temperature_C",
    "ambient_temperature_C",
    "temp_delta_ambient_C",
    "voltage_V",
    "c_rate",
    "c_rate_abs",
    "c_rate_ma_5min",
    "c_rate_rms_5min",
    "temp_ma_5min",
    "dT_dt_60s_C_per_s",
    "dT_dt_5min_C_per_s",
    "heat_proxy_W_per_Ah",
    "heat_proxy_ma_5min",
]


def model_defs() -> dict:
    return {
        "ridge": Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=1.0))]),
        "hist_gradient_boosting": HistGradientBoostingRegressor(
            max_iter=200, max_leaf_nodes=31, learning_rate=0.08, l2_regularization=0.02, random_state=SEED),
        "extra_trees": ExtraTreesRegressor(
            n_estimators=80, max_depth=18, min_samples_leaf=5, random_state=SEED, n_jobs=-1),
    }


def sample(df: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    return df if len(df) <= n else df.sample(n, random_state=seed)


def err_stats(y: np.ndarray, p: np.ndarray) -> dict:
    e = p - y
    return {
        "rmse_C": float(np.sqrt(np.mean(e**2))),
        "mae_C": float(np.mean(np.abs(e))),
        "bias_C": float(np.mean(e)),
        "max_abs_error_C": float(np.max(np.abs(e))),
    }


def main() -> None:
    t_start = time.time()
    ox = pd.read_pickle(HERE / "oxford_v2_grid.pkl")
    ca = pd.read_pickle(HERE / "calce_v2_grid.pkl")

    metric_rows, bin_rows = [], []
    for h in HORIZONS:
        tgt = f"future_temp_C_h{h}"
        need = FEATURES + [tgt]
        oxh = ox.dropna(subset=need)
        cah = ca.dropna(subset=need)

        settings = {
            "oxford_cross_cell": (
                oxh[oxh["cross_cell_split"] == "train"],
                {
                    "oxford_cross_val": oxh[oxh["cross_cell_split"] == "val"],
                    "oxford_cross_test": oxh[oxh["cross_cell_split"] == "test"],
                    "calce_cx2_external": cah,
                },
            ),
            "oxford_chronological": (
                oxh[oxh["chronological_split"] == "train"],
                {"oxford_chron_test": oxh[oxh["chronological_split"] == "test"]},
            ),
        }

        for setting, (train_df, evals) in settings.items():
            tr = sample(train_df, N_TRAIN, SEED)
            x_tr = tr[FEATURES].to_numpy(np.float32)
            y_abs = tr[tgt].to_numpy(np.float64)
            y_inc = y_abs - tr["cell_temperature_C"].to_numpy(np.float64)
            eval_s = {k: sample(v, N_EVAL, SEED + 1) for k, v in evals.items()}

            preds: dict[tuple[str, str], np.ndarray] = {}
            for name, d in eval_s.items():
                cur = d["cell_temperature_C"].to_numpy(np.float64)
                preds[("persistence", name)] = cur
                preds[("slope_extrapolation_5min", name)] = cur + d["dT_dt_5min_C_per_s"].to_numpy(np.float64) * h

            for mname in model_defs():
                for tmode, ytr in [("abs", y_abs), ("increment", y_inc)]:
                    m = model_defs()[mname]
                    t0 = time.time()
                    m.fit(x_tr, ytr)
                    for name, d in eval_s.items():
                        p = m.predict(d[FEATURES].to_numpy(np.float32)).astype(np.float64)
                        if tmode == "increment":
                            p = p + d["cell_temperature_C"].to_numpy(np.float64)
                        preds[(f"{mname}_{tmode}", name)] = p
                    print(f"h={h} {setting} {mname}_{tmode} fit {time.time() - t0:.1f}s", flush=True)

            for name, d in eval_s.items():
                y = d[tgt].to_numpy(np.float64)
                rmse_p = err_stats(y, preds[("persistence", name)])["rmse_C"]
                bins = pd.cut(y, BINS, labels=BIN_LABELS, right=False)
                for (model, en), p in preds.items():
                    if en != name:
                        continue
                    st = err_stats(y, p)
                    metric_rows.append({
                        "horizon_s": h, "train_setting": setting, "eval_setting": name, "model": model,
                        "n_eval": len(y), "target_std_C": float(np.std(y)), **st,
                        "rmse_persistence_C": rmse_p,
                        "skill_vs_persistence": 1 - st["rmse_C"] / rmse_p if rmse_p > 0 else np.nan,
                    })
                    for b in BIN_LABELS:
                        mk = np.asarray(bins == b)
                        if mk.sum() == 0:
                            continue
                        bs = err_stats(y[mk], p[mk])
                        bin_rows.append({
                            "horizon_s": h, "train_setting": setting, "eval_setting": name, "model": model,
                            "actual_bin_C": b, "n": int(mk.sum()), "rmse_C": bs["rmse_C"], "bias_C": bs["bias_C"],
                        })

    met = pd.DataFrame(metric_rows)
    bins_df = pd.DataFrame(bin_rows)
    met.to_csv(HERE / "baseline_v2_metrics.csv", index=False)
    bins_df.to_csv(HERE / "baseline_v2_bins.csv", index=False)

    lines = ["# Baseline v2 summary", "", f"Runtime {time.time() - t_start:.0f} s. Features: {', '.join(FEATURES)}.", ""]
    for (h, ev), g in met.groupby(["horizon_s", "eval_setting"]):
        g = g.sort_values("rmse_C")
        lines += [f"## h = {h} s, {ev} (n = {g['n_eval'].iloc[0]:,}, target std = {g['target_std_C'].iloc[0]:.3f} C)", "",
                  "```", g[["train_setting", "model", "rmse_C", "mae_C", "bias_C", "max_abs_error_C",
                            "skill_vs_persistence"]].round(4).to_string(index=False), "```", ""]
    (HERE / "baseline_v2_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("done", time.time() - t_start)


if __name__ == "__main__":
    main()
