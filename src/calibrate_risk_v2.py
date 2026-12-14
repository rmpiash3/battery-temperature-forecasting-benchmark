"""Revision v2: uncertainty calibration, exceedance-probability recalibration and thermal risk index.

Replaces 14_uncertainty_calibration_risk_index/calibrate_uncertainty_and_risk_index.py and addresses
supervisor comments C23 (interval score, persistence+conformal baseline), C24 (held-out isotonic
recalibration, risk must not fall at the hottest states), C25 (band thresholds, band x actual cross-tab,
false-alarm rate) and C15 / C30(iii) (does the TRI add anything over P(T>=45) or UCB90?).

Model: adaptive gate, seed 42, cross-cell training (re-built exactly as in train_sequence_models_v2.py).
Interval calibration: Oxford cross-cell validation cell (BMP_cell2); additionally, with --pybamm v2, a
domain-matched conformal scale fitted on the PyBaMM calibration scenarios.
Exceedance recalibration (isotonic):
  --pybamm v2   (default) fitted on the 24 'calib' scenarios of pybamm_v2_scenarios.csv, evaluated on the 24 'test' ones;
  --pybamm old  leave-one-scenario-out on the 8 original scenarios (11_pybamm_stress_scenarios).

Usage: python calibrate_risk_v2.py [--horizon 60|300|600] [--pybamm v2|old]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import norm
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

import preprocess_v2 as pp
import train_sequence_models_v2 as tsm

HERE = Path(__file__).resolve().parent
PYBAMM_FILES = {"old": HERE.parent / "11_pybamm_stress_scenarios" / "pybamm_stress_scenarios_combined.csv",
                "v2": HERE / "pybamm_v2_scenarios.csv"}
SEED = 42
T_SAFE, T_CAUTION, T_ALERT = 45.0, 50.0, 55.0
PYBAMM_CAP_AH = 5.0  # Chen2020 parameter set
BAND_EDGES = [-0.01, 0.25, 0.50, 0.75, 1.01]
BAND_LABELS = ["low", "watch", "warning", "critical"]
TEMP_CLASSES = [-np.inf, T_SAFE, T_CAUTION, T_ALERT, np.inf]
TEMP_CLASS_LABELS = ["<45", "45-50", "50-55", ">=55"]
FINE_BINS = [-np.inf, 40, 45, 50, 55, 60, 65, 70, np.inf]
FINE_LABELS = ["<40", "40-45", "45-50", "50-55", "55-60", "60-65", "65-70", ">=70"]
RISK_SCORES = [("p_gauss", True), ("p_iso", True), ("tri_gauss", False), ("tri_iso", False),
               ("ucb90_C", False), ("current_C", False)]


# ------------------------------------------------------------------ data
def pybamm_frame(path: Path, horizon: int) -> pd.DataFrame:
    """PyBaMM runs resampled to the common 30 s grid, with a rest history prepended (never evaluated)."""
    tgt = f"future_temp_C_h{horizon}"
    raw = pd.read_csv(path).sort_values(["scenario_id", "time_s"]).drop_duplicates(["scenario_id", "time_s"])
    ev = pd.concat([pp.resistance_events(g, PYBAMM_CAP_AH) for _, g in raw.groupby("scenario_id")])
    r_fallback = float(ev.median())
    has_split = "scenario_split" in raw.columns
    frames = []
    for sid, g in raw.groupby("scenario_id", sort=False):
        t = g["time_s"].to_numpy(float)
        grid = np.arange(t[0], t[-1] + 1e-9, pp.GRID_S)
        f = pd.DataFrame({"time_s": grid})
        for col_out, col_in in [("cell_temperature_C", "observed_cell_temperature_C"),  # what the BMS sees
                                ("true_temperature_C", "cell_temperature_C"), ("current_A", "current_A"),
                                ("voltage_V", "voltage_V")]:
            f[col_out] = np.interp(grid, t, g[col_in].to_numpy(float))
        fut = np.interp(grid + horizon, t, g["cell_temperature_C"].to_numpy(float))
        fut[grid + horizon > t[-1]] = np.nan
        f[tgt] = fut
        amb = float(g["ambient_temperature_C"].iloc[0])
        meta = {"ambient_temperature_C": amb, "resistance_proxy_ohm": r_fallback, "segment_id": sid, "scenario_id": sid,
                "sensor_fault": g["sensor_fault"].iloc[0],
                "scenario_split": g["scenario_split"].iloc[0] if has_split else "all"}
        f = f.assign(**meta)
        # The cell can reach 45 C inside the first 8-min input window, so prepend a rest period
        # (I = 0, T = ambient) as sequence history; padded rows are never evaluated (target NaN).
        n_pad = tsm.SEQ_LEN - 1 + int(round(300 / pp.GRID_S))  # window + the 5-min lag of dT_dt_5min
        pad = pd.DataFrame({"time_s": grid[0] - pp.GRID_S * np.arange(n_pad, 0, -1), "cell_temperature_C": amb,
                            "true_temperature_C": amb, "current_A": 0.0, "voltage_V": f["voltage_V"].iloc[0], tgt: np.nan,
                            **meta})
        frames.append(pd.concat([pad, f], ignore_index=True))
    return pp.add_features(pd.concat(frames, ignore_index=True), PYBAMM_CAP_AH)


# ------------------------------------------------------------------ gate re-build
def build_gate(fr_cross: tsm.Frame, horizon: int):
    """Adaptive gate exactly as in train_sequence_models_v2.py (seed 42, cross-cell). Returns predict(fr, ends)."""
    tr_e = fr_cross.ends("train", 120_000, SEED)
    va_e = fr_cross.ends("val", 40_000, SEED)
    pkg = torch.load(HERE / "sequence_models_v2_outputs" / f"h{horizon}" / "sequence_models_cross_cell_seed.pt",
                     map_location="cpu", weights_only=False)
    phys = tsm.PhysicsGRU(len(tsm.FEATURES))
    phys.load_state_dict(pkg["physics_gru"]["state"])
    st = pkg["physics_gru"]["norm"]
    x_tr = fr_cross.X[tr_e]
    inc = fr_cross.y[tr_e] - x_tr[:, tsm.FI["cell_temperature_C"]]
    trees = {k: m.fit(x_tr, inc) for k, m in tsm.tree_models(SEED).items()}
    comp_val = tsm.hybrid_components(trees, fr_cross, va_e, horizon)
    w, _ = tsm.fit_hybrid_weights(comp_val, fr_cross.y[va_e].astype(np.float64))
    wv = np.array([w[c] for c in comp_val.columns])
    q90 = float(np.quantile(np.abs(fr_cross.y[va_e] - comp_val.to_numpy() @ wv), 0.90))
    cols = [tsm.FI[c] for c in tsm.OOD_FEATURES]
    ood_mean, ood_std = x_tr[:, cols].mean(0), x_tr[:, cols].std(0)
    ood_std[ood_std < 1e-6] = 1.0
    ood_thr = float(np.quantile(tsm.ood_score(fr_cross, tr_e, ood_mean, ood_std), 0.95))
    amb_thr = float(x_tr[:, tsm.FI["ambient_temperature_C"]].max())

    def predict(fr: tsm.Frame, ends: np.ndarray):
        pm, ps = tsm.predict_seq(phys, fr, ends, st, True)
        comp = tsm.hybrid_components(trees, fr, ends, horizon)
        hm = comp.to_numpy() @ wv
        hs = np.sqrt(comp.std(axis=1).to_numpy() ** 2 + (q90 / 1.645) ** 2)
        use = (fr.X[ends, tsm.FI["ambient_temperature_C"]] > amb_thr) | (tsm.ood_score(fr, ends, ood_mean, ood_std) > ood_thr)
        return np.where(use, pm, hm), np.where(use, ps, hs), use

    info = {"weights": w, "conformal_q90_C": q90, "ood_threshold": ood_thr, "ambient_threshold_C": amb_thr}
    return predict, va_e, info


def oxford_std_scale(predict, fr_cross: tsm.Frame, va_e: np.ndarray) -> float:
    mu, s, _ = predict(fr_cross, va_e)
    return float(np.quantile(np.abs(fr_cross.y[va_e] - mu) / np.maximum(s, 1e-9), 0.90) / 1.645)


# ------------------------------------------------------------------ scores
def gaussian_crps(y, mu, s):
    s = np.maximum(s, 1e-9)
    z = (y - mu) / s
    return s * (z * (2 * norm.cdf(z) - 1) + 2 * norm.pdf(z) - 1 / math.sqrt(math.pi))


def winkler(y, lo, hi, alpha):
    return (hi - lo) + (2 / alpha) * (lo - y) * (y < lo) + (2 / alpha) * (y - hi) * (y > hi)


def interval_metrics(y, mu, s):
    row = {}
    for lvl, z in [(80, norm.ppf(0.90)), (90, norm.ppf(0.95)), (95, norm.ppf(0.975))]:
        lo, hi = mu - z * s, mu + z * s
        row[f"picp{lvl}"] = float(np.mean((y >= lo) & (y <= hi)))
        row[f"mpiw{lvl}_C"] = float(np.mean(hi - lo))
    row["winkler90_C"] = float(np.mean(winkler(y, mu - 1.645 * s, mu + 1.645 * s, 0.10)))
    row["crps_C"] = float(np.mean(gaussian_crps(y, mu, s)))
    return row


def ece(y_bin, p, n_bins=10):
    idx = np.clip(np.digitize(p, np.linspace(0, 1, n_bins + 1)) - 1, 0, n_bins - 1)
    return float(sum((idx == b).mean() * abs(p[idx == b].mean() - y_bin[idx == b].mean())
                     for b in range(n_bins) if (idx == b).any()))


def prob_metrics(y_bin, score, is_prob: bool):
    row = {"n": len(y_bin), "events": int(y_bin.sum()), "event_rate": float(y_bin.mean()) if len(y_bin) else np.nan}
    if 0 < y_bin.sum() < len(y_bin):
        row["auroc"] = float(roc_auc_score(y_bin, score))
        thr = np.quantile(score[y_bin == 0], 0.95)
        row["recall_at_fa5"] = float(np.mean(score[y_bin == 1] > thr))
    if is_prob and len(y_bin):
        row["brier"] = float(brier_score_loss(y_bin, score))
        row["ece"] = ece(y_bin, score)
        row["max_prob"] = float(score.max())
    return row


def tri(p, ucb90, std):
    """Thermal risk index (formula unchanged from the manuscript, Section 4.4)."""
    sig = lambda x: 1 / (1 + np.exp(-np.clip(x, -60, 60)))
    return np.clip(0.45 * p + 0.35 * sig((ucb90 - T_SAFE) / 3) + 0.15 * sig((ucb90 - T_CAUTION) / 3)
                   + 0.05 * sig((std - 3) / 2), 0, 1)


# ------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizon", type=int, default=60)
    ap.add_argument("--pybamm", choices=["v2", "old"], default="v2")
    ap.add_argument("--oxford-scale", choices=["val", "loco"], default="val",
                    help="val: conformal std scale from the single validation cell; loco: pooled over 6 leave-one-cell-out folds")
    a = ap.parse_args()
    H = a.horizon
    TGT = f"future_temp_C_h{H}"
    OUT = HERE / (f"risk_v2_outputs_h{H}_pybamm-{a.pybamm}" + ("_loco" if a.oxford_scale == "loco" else ""))
    OUT.mkdir(exist_ok=True)

    ox = pd.read_pickle(HERE / "oxford_v2_grid.pkl")
    fr_cross = tsm.Frame(ox, TGT, "cross_cell_split")
    del ox
    fr_calce = tsm.Frame(pd.read_pickle(HERE / "calce_v2_grid.pkl"), TGT, None)
    fr_pyb = tsm.Frame(pybamm_frame(PYBAMM_FILES[a.pybamm], H), TGT, None)

    predict, va_e, info = build_gate(fr_cross, H)
    sets = {"oxford_cross_val": (fr_cross, va_e),
            "oxford_cross_test": (fr_cross, fr_cross.ends("test", 40_000, 7)),
            "calce_cx2_external": (fr_calce, fr_calce.ends(None, None, 7))}
    pe = fr_pyb.ends(None, None, 7)
    if a.pybamm == "v2":
        split = fr_pyb.df.loc[pe, "scenario_split"].to_numpy()
        sets["pybamm_calib"] = (fr_pyb, pe[split == "calib"])
        sets["pybamm_test"] = (fr_pyb, pe[split == "test"])
    else:
        sets["pybamm_stress"] = (fr_pyb, pe)
    pyb_names = [k for k in sets if k.startswith("pybamm")]
    pyb_eval = [k for k in pyb_names if k != "pybamm_calib"]

    data = {}
    for name, (fr, e) in sets.items():
        mu, s, use = predict(fr, e)
        d = pd.DataFrame({"actual_C": fr.y[e].astype(float), "current_C": fr.X[e, tsm.FI["cell_temperature_C"]].astype(float),
                          "mu_C": mu, "std_raw_C": s, "physics_branch": use})
        if name in pyb_names:
            for c in ["scenario_id", "sensor_fault", "scenario_split"]:
                d[c] = fr.df.loc[e, c].to_numpy()
        data[name] = d

    # --- interval calibration (C23): Oxford validation; plus domain-matched PyBaMM calibration if available
    v = data["oxford_cross_val"]
    scale = float(np.quantile(np.abs(v["actual_C"] - v["mu_C"]) / np.maximum(v["std_raw_C"], 1e-9), 0.90) / 1.645)
    q_pers = float(np.quantile(np.abs(v["actual_C"] - v["current_C"]), 0.90))
    info |= {"std_scale_conformal90_oxford_valcell": scale, "persistence_conformal_q90_valcell_C": q_pers}
    if a.oxford_scale == "loco":  # cross-cell conformal (leave_one_cell_out_v2.py), never below the val-cell scale
        loco = json.loads((HERE / "loco_v2_outputs" / f"h{H}" / "cross_cell_conformal.json").read_text(encoding="utf-8"))
        scale = max(scale, loco["std_scale_pooled_6cells"])
        q_pers = max(q_pers, loco["persistence_q90_pooled_C"])
    info |= {"std_scale_conformal90_oxford": scale, "persistence_conformal_q90_C": q_pers, "oxford_scale_source": a.oxford_scale}
    scale_pyb = None
    if "pybamm_calib" in data:
        c = data["pybamm_calib"]
        scale_pyb = float(np.quantile(np.abs(c["actual_C"] - c["mu_C"]) / np.maximum(c["std_raw_C"], 1e-9), 0.90) / 1.645)
        q_pers_pyb = float(np.quantile(np.abs(c["actual_C"] - c["current_C"]), 0.90))
        info |= {"std_scale_conformal90_pybamm_calib": scale_pyb, "persistence_conformal_q90_pybamm_calib_C": q_pers_pyb}

    rows_int = []
    for name, d in data.items():
        y = d["actual_C"].to_numpy()
        d["std_cal_C"] = d["std_raw_C"] * scale
        methods = [("gate_raw", d["mu_C"], d["std_raw_C"]), ("gate_conformal_oxford", d["mu_C"], d["std_cal_C"]),
                   ("persistence_conformal_oxford", d["current_C"], np.full(len(d), q_pers / 1.645))]
        if scale_pyb is not None:
            methods += [("gate_conformal_pybamm", d["mu_C"], d["std_raw_C"] * scale_pyb),
                        ("persistence_conformal_pybamm", d["current_C"], np.full(len(d), q_pers_pyb / 1.645))]
        for method, mu, s in methods:
            rows_int.append({"eval_setting": name, "method": method, "n": len(y),
                             "rmse_C": float(np.sqrt(np.mean((np.asarray(mu) - y) ** 2))),
                             "bias_C": float(np.mean(np.asarray(mu) - y)),
                             **interval_metrics(y, np.asarray(mu), np.asarray(s))})
    t_int = pd.DataFrame(rows_int)
    t_int.to_csv(OUT / "interval_calibration.csv", index=False)

    # --- exceedance probability: Gaussian vs isotonic (C24)
    for d in data.values():
        d["p_gauss"] = norm.sf(T_SAFE, loc=d["mu_C"], scale=np.maximum(d["std_cal_C"], 1e-9))
        d["ucb90_C"] = d["mu_C"] + 1.645 * d["std_cal_C"]
        d["event"] = (d["actual_C"] >= T_SAFE).astype(int)
    mk_iso = lambda x, y: IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(x, y)
    if "pybamm_calib" in data:
        iso = mk_iso(data["pybamm_calib"]["p_gauss"], data["pybamm_calib"]["event"])
        for d in data.values():
            d["p_iso"] = iso.predict(d["p_gauss"])
        iso_note = "fitted on PyBaMM v2 calib scenarios (24), applied to all sets; PyBaMM metrics reported on the 24 test scenarios"
    else:
        pb = data["pybamm_stress"]
        pb["p_iso"] = np.nan
        for sid in pb["scenario_id"].unique():
            tr, te = pb["scenario_id"] != sid, pb["scenario_id"] == sid
            pb.loc[te, "p_iso"] = mk_iso(pb.loc[tr, "p_gauss"], pb.loc[tr, "event"]).predict(pb.loc[te, "p_gauss"])
        iso_all = mk_iso(pb["p_gauss"], pb["event"])
        for name in ["oxford_cross_val", "oxford_cross_test", "calce_cx2_external"]:
            data[name]["p_iso"] = iso_all.predict(data[name]["p_gauss"])
        iso_note = "leave-one-scenario-out on the 8 old PyBaMM scenarios"

    # --- TRI and competing risk scores (C15, C30iii)
    for d in data.values():
        d["tri_gauss"] = tri(d["p_gauss"], d["ucb90_C"], d["std_cal_C"])
        d["tri_iso"] = tri(d["p_iso"], d["ucb90_C"], d["std_cal_C"])
        d["band"] = pd.cut(d["tri_iso"], BAND_EDGES, labels=BAND_LABELS)
        d["temp_class"] = pd.cut(d["actual_C"], TEMP_CLASSES, labels=TEMP_CLASS_LABELS, right=False)
        d["fine_bin"] = pd.cut(d["actual_C"], FINE_BINS, labels=FINE_LABELS, right=False)

    rows_p = []
    for name in ["calce_cx2_external"] + pyb_eval:
        d = data[name]
        yb = d["event"].to_numpy()
        onset = (d["current_C"] < T_SAFE).to_numpy()  # not yet hot: is the coming exceedance foreseen?
        for score, is_prob in RISK_SCORES:
            sc = d[score].to_numpy()
            rows_p.append({"eval_setting": name, "score": score, **prob_metrics(yb, sc, is_prob)})
            rows_p.append({"eval_setting": f"{name}_onset", "score": score, **prob_metrics(yb[onset], sc[onset], is_prob)})
    t_prob = pd.DataFrame(rows_p)
    t_prob.to_csv(OUT / "exceedance_scores.csv", index=False)

    # --- monotonicity by actual temperature (C24)
    mono = []
    for name in ["calce_cx2_external"] + pyb_eval:
        d = data[name]
        g = d.assign(err=d["mu_C"] - d["actual_C"]).groupby("fine_bin", observed=True)
        mono.append(g.agg(n=("actual_C", "size"), mean_pred_C=("mu_C", "mean"), bias_C=("err", "mean"),
                          p_gauss=("p_gauss", "mean"), p_iso=("p_iso", "mean"), tri_iso=("tri_iso", "mean"),
                          tri_iso_min=("tri_iso", "min")).assign(eval_setting=name).reset_index())
    t_mono = pd.concat(mono, ignore_index=True)
    t_mono.to_csv(OUT / "risk_by_temperature_bin.csv", index=False)

    # --- band x actual class, false alarms, misses (C25)
    xt_rows, rate_rows = [], []
    for name, d in data.items():
        ct = pd.crosstab(d["temp_class"], d["band"]).reindex(index=TEMP_CLASS_LABELS, columns=BAND_LABELS, fill_value=0)
        ct.insert(0, "eval_setting", name)
        xt_rows.append(ct.reset_index())
        safe = d["actual_C"] < T_SAFE
        alarm = d["band"].isin(["warning", "critical"])
        rate_rows.append({"eval_setting": name, "n": len(d), "n_actual_ge45": int((~safe).sum()),
                          "false_alarm_rate": float(alarm[safe].mean()) if safe.any() else np.nan,
                          "miss_rate": float((~alarm[~safe]).mean()) if (~safe).any() else np.nan})
    t_xt = pd.concat(xt_rows, ignore_index=True)
    t_xt.to_csv(OUT / "band_vs_actual_crosstab.csv", index=False)
    t_rate = pd.DataFrame(rate_rows)
    t_rate.to_csv(OUT / "alarm_rates.csv", index=False)

    for name, d in data.items():
        d.to_csv(OUT / f"risk_rows_{name}.csv", index=False)
    (OUT / "risk_v2_manifest.json").write_text(json.dumps({
        "model": "adaptive gate, seed 42, cross-cell", "horizon_s": H, "pybamm": a.pybamm, **info,
        "tri_formula": "0.45*P + 0.35*sig((UCB90-45)/3) + 0.15*sig((UCB90-50)/3) + 0.05*sig((std-3)/2)",
        "tri_bands": dict(zip(BAND_LABELS, ["<=0.25", "0.25-0.50", "0.50-0.75", ">0.75"])),
        "thresholds_C": {"safe": T_SAFE, "caution": T_CAUTION, "alert": T_ALERT},
        "isotonic": iso_note, "pybamm_capacity_Ah": PYBAMM_CAP_AH}, indent=2), encoding="utf-8")

    f = lambda t: "```\n" + t.round(4).to_string(index=False) + "\n```"
    lines = [f"# Risk v2 summary (adaptive gate, seed 42, h = {H} s, PyBaMM set: {a.pybamm})", "",
             "```", json.dumps(info, indent=1, default=float), "```",
             "Gate physics-branch fraction: " + ", ".join(f"{k} {d['physics_branch'].mean():.2f}" for k, d in data.items()), "",
             "## Interval calibration", "", f(t_int), "", "## Exceedance scores (event: actual T >= 45 C)", "", f(t_prob), "",
             "## Risk by actual temperature bin", "", f(t_mono), "", "## Band x actual class (TRI with isotonic P)", "", f(t_xt), "",
             "## Alarm rates (alarm = warning or critical)", "", f(t_rate), ""]
    (OUT / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
