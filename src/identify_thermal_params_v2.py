"""Revision v2 (supervisor comment C14): lumped thermal parameters, identified from data, and the
effective parameters actually produced by the ODE-constrained GRU branch.

Lumped energy balance (Eq. T1):
    m c_p dT/dt = Q_gen(t) - hA (T - T_amb) + Q_0,        Q_gen = I^2 R  (irreversible Joule heat only)
Integral form over a window of L grid steps of dt = 30 s (Eq. T2); avoids differentiating a noisy,
quantised temperature signal:
    T(t + L dt) - T(t) = theta_1 * sum_k I_k^2 dt  -  theta_2 * sum_k (T_k - T_amb,k) dt  +  theta_3 * L dt
    theta_1 = R / (m c_p),  theta_2 = hA / (m c_p) = 1 / tau,  theta_3 = Q_0 / (m c_p)
Only theta_1 and theta_2 are identifiable from (I, T, T_amb). Absolute R and hA need m c_p, which is taken
from the cell mass and a literature specific heat (c_p = 1050 J/kg/K, range 950-1150).
Bounded least squares (theta_1, theta_2 >= 0), block bootstrap 95 % intervals.

Parts
  A. PyBaMM check of the method: scenarios re-simulated with the model's own heat output.
     A1 uses the true Q_gen (identifies m c_p and hA directly, compared with the parameter set);
     A2 uses Q = I^2 R as for the measured data (shows the bias of ignoring reversible heat).
  B. Oxford (per cell and pooled training cells, with held-out check) and CALCE CX2-4.
  C. Effective parameters of the ODE-constrained GRU (h = 60 s, seed 42) on each dataset.

Outputs: thermal_identification_v2_outputs/
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pybamm
import torch
from scipy.optimize import lsq_linear

import calibrate_risk_v2 as crv
import generate_pybamm_v2 as gpv
import train_sequence_models_v2 as tsm

HERE = Path(__file__).resolve().parent
OUT = HERE / "thermal_identification_v2_outputs"
DT = 30.0
L = 10                      # window length in grid steps (300 s)
CP = 1050.0                 # J/kg/K, literature value for Li-ion cells; range below
CP_RANGE = (950.0, 1150.0)
N_BOOT = 300
SEED = 42
CELLS = {
    "oxford": {"cell": "Kokam SLPB78205130H pouch, NMC/graphite, 16 Ah", "cap_ah": 16.0, "mass_kg": 0.39,
               "mass_source": "estimated: 150 Wh/kg (Kokam brochure) x 16 Ah x 3.7 V; confirm with datasheet",
               "dims_mm": (217.0, 137.0, 7.8), "r_reference": "AC-IR about 1.2 mOhm (Kokam brochure)"},
    "calce": {"cell": "CALCE CX2 prismatic, LiCoO2/graphite, 1.35 Ah", "cap_ah": 1.35, "mass_kg": 0.028,
              "mass_source": "CALCE battery data archive (safety circuit removed)",
              "dims_mm": (6.6, 33.8, 50.0), "r_reference": "not published"},
}


def surface_m2(d):
    a, b, c = (x / 1000 for x in d)
    return 2 * (a * b + a * c + b * c)


# ------------------------------------------------------------------ windows and fit
def make_windows(df: pd.DataFrame, heat_col: str | None = None, skip_s: float = 0.0) -> pd.DataFrame:
    """Non-overlapping windows of L steps inside contiguous segments; integrals of Eq. T2."""
    out = []
    for sid, g in df.groupby("segment_id", sort=False):
        T = g["cell_temperature_C"].to_numpy(float)
        A = g["ambient_temperature_C"].to_numpy(float)
        I = g["current_A"].to_numpy(float)
        ts = g["time_s"].to_numpy(float)
        Q = g[heat_col].to_numpy(float) if heat_col else np.zeros_like(T)
        n = len(T)
        if n <= L:
            continue
        s = np.arange(0, n - L, L)
        s = s[ts[s] - ts[0] >= skip_s]
        idx = s[:, None] + np.arange(L + 1)[None, :]
        ok = (np.isfinite(T[idx]).all(1) & np.isfinite(A[idx]).all(1) & np.isfinite(I[idx]).all(1)
              & np.isclose(ts[idx[:, -1]] - ts[idx[:, 0]], L * DT))
        idx, s = idx[ok], s[ok]
        if not len(s):
            continue
        dtheta = T[idx] - A[idx]
        out.append(pd.DataFrame({
            "segment_id": sid, "start": s,
            "dT": T[idx[:, -1]] - T[idx[:, 0]],
            "int_I2": (I[idx[:, :-1]] ** 2).sum(1) * DT,                       # zero-order hold of current
            "int_dtheta": 0.5 * (dtheta[:, :-1] + dtheta[:, 1:]).sum(1) * DT,  # trapezoid
            "int_Q": 0.5 * (Q[idx[:, :-1]] + Q[idx[:, 1:]]).sum(1) * DT,
            "T_mean": T[idx].mean(1), "I_rms": np.sqrt((I[idx[:, :-1]] ** 2).mean(1)),
        }))
    w = pd.concat(out, ignore_index=True)
    w["block"] = w["segment_id"].astype(str) + "|" + (w["start"] // (20 * L)).astype(str)
    return w


def design(w: pd.DataFrame, heat: str):
    """heat = 'I2' (Q = I^2 R, R unknown) or 'Q' (true heat known)."""
    x1 = w["int_I2"] if heat == "I2" else w["int_Q"]
    return np.column_stack([x1, -w["int_dtheta"], np.full(len(w), L * DT)]), w["dT"].to_numpy(float)


def fit(w: pd.DataFrame, heat: str = "I2", boot: bool = True) -> dict:
    X, y = design(w, heat)
    sc = np.abs(X).max(0)
    sc[sc == 0] = 1.0
    lo, hi = [0.0, 0.0, -np.inf], [np.inf, np.inf, np.inf]
    th = lsq_linear(X / sc, y, bounds=(lo, hi)).x / sc
    res = y - X @ th
    r = {"theta1": th[0], "theta2": th[1], "theta3": th[2], "n_windows": len(y),
         "r2": 1 - res.var() / y.var(), "rmse_dT_C": float(np.sqrt(np.mean(res ** 2))),
         "rmse_dT_zero_C": float(np.sqrt(np.mean(y ** 2)))}
    if boot:
        rng = np.random.default_rng(SEED)
        blocks = w["block"].to_numpy()
        ub, inv = np.unique(blocks, return_inverse=True)
        members = [np.flatnonzero(inv == k) for k in range(len(ub))]
        bs = []
        for _ in range(N_BOOT):
            pick = np.concatenate([members[k] for k in rng.integers(0, len(ub), len(ub))])
            bs.append(lsq_linear(X[pick] / sc, y[pick], bounds=(lo, hi)).x / sc)
        bs = np.array(bs)
        for j, k in enumerate(["theta1", "theta2", "theta3"]):
            r[f"{k}_lo"], r[f"{k}_hi"] = np.percentile(bs[:, j], [2.5, 97.5])
    return r


def predict_dT(w: pd.DataFrame, r: dict, heat: str = "I2") -> np.ndarray:
    X, _ = design(w, heat)
    return X @ np.array([r["theta1"], r["theta2"], r["theta3"]])


def to_physical(r: dict, mcp: float) -> dict:
    """theta -> R [mOhm], hA [W/K], tau [s], Q_0 [W] for a given m c_p (with CI where available)."""
    o = {"mcp_J_per_K": mcp, "tau_s": 1 / r["theta2"] if r["theta2"] > 0 else np.inf,
         "R_mOhm": 1e3 * r["theta1"] * mcp, "hA_W_per_K": r["theta2"] * mcp, "Q0_W": r["theta3"] * mcp}
    if "theta1_lo" in r:
        o |= {"R_mOhm_lo": 1e3 * r["theta1_lo"] * mcp, "R_mOhm_hi": 1e3 * r["theta1_hi"] * mcp,
              "hA_lo": r["theta2_lo"] * mcp, "hA_hi": r["theta2_hi"] * mcp,
              "tau_lo_s": 1 / r["theta2_hi"] if r["theta2_hi"] > 0 else np.inf,
              "tau_hi_s": 1 / r["theta2_lo"] if r["theta2_lo"] > 0 else np.inf}
    return o


# ------------------------------------------------------------------ A. PyBaMM check
def pybamm_truth(h_scale: float) -> dict:
    pv = pybamm.ParameterValues("Chen2020")
    layers = ["Negative current collector", "Negative electrode", "Separator", "Positive electrode",
              "Positive current collector"]
    num = sum(pv[f"{p} density [kg.m-3]"] * pv[f"{p} specific heat capacity [J.kg-1.K-1]"] * pv[f"{p} thickness [m]"]
              for p in layers)
    den = sum(pv[f"{p} thickness [m]"] for p in layers)
    mcp = num / den * pv["Cell volume [m3]"]
    ha = pv["Total heat transfer coefficient [W.m-2.K-1]"] * h_scale * pv["Cell cooling surface area [m2]"]
    return {"mcp_true_J_per_K": mcp, "hA_true_W_per_K": ha, "tau_true_s": mcp / ha}


def simulate(cfg: dict) -> pd.DataFrame:
    pv = gpv.parameter_values(cfg["ambient_c"], cfg["heat_transfer_scale"])
    # a 30-min rest after the charge adds a pure cooling phase, which helps identify hA
    exp = pybamm.Experiment([f"Charge at {cfg['c_rate']}C until 4.2 V", "Hold at 4.2 V until C/20",
                             "Rest for 30 minutes"], period="30 seconds")
    sim = pybamm.Simulation(pybamm.lithium_ion.SPMe({"thermal": "lumped"}), parameter_values=pv, experiment=exp,
                            solver=pybamm.CasadiSolver(mode="safe", dt_max=10))
    sol = sim.solve(initial_soc=cfg["initial_soc"])

    def v(name):
        e = np.asarray(sol[name].entries, float)
        return e if e.ndim == 1 else e.mean(axis=0)

    df = pd.DataFrame({"time_s": v("Time [s]"), "current_A": v("Current [A]"),
                       "cell_temperature_C": v("X-averaged cell temperature [K]") - 273.15,
                       "Q_total_W": v("Total heating [W]"),
                       "Q_irr_W": v("Ohmic heating [W]") + v("Irreversible electrochemical heating [W]")})
    df = df.drop_duplicates("time_s").reset_index(drop=True)
    grid = np.arange(df.time_s.iloc[0], df.time_s.iloc[-1] + 1e-9, DT)
    g = pd.DataFrame({"time_s": grid, **{c: np.interp(grid, df.time_s, df[c]) for c in df.columns if c != "time_s"}})
    return g.assign(ambient_temperature_C=cfg["ambient_c"], segment_id=cfg["scenario_id"])


def part_a(log) -> pd.DataFrame:
    s = pd.read_csv(HERE / "pybamm_v2_scenario_summary.csv")
    s = s[s.status == "ok"].sort_values("heat_transfer_scale")
    s = s.iloc[np.linspace(0, len(s) - 1, 12).round().astype(int)]  # 12 scenarios spanning the cooling range
    rows = []
    for _, cfg in s.iterrows():
        t0 = time.time()
        try:
            g = simulate(cfg.to_dict())
            w = make_windows(g, heat_col="Q_total_W")
        except Exception as exc:  # solver failure: record and skip, never silently drop
            log(f"A {cfg.scenario_id} skipped: {type(exc).__name__}: {str(exc)[:80]}")
            continue
        if len(w) < 8:  # a full run (charge + 30 min rest) gives about 15-20 windows of 300 s
            log(f"A {cfg.scenario_id} skipped: only {len(w)} windows (solver stopped early)")
            continue
        tr = pybamm_truth(cfg.heat_transfer_scale)
        a1 = fit(w, "Q", boot=False)            # theta1 = 1/mcp, theta2 = hA/mcp
        a2 = fit(w, "I2", boot=False)           # theta1 = R/mcp
        mcp1 = 1 / a1["theta1"]
        q_irr_over_i2 = float(g.Q_irr_W.sum() / max((g.current_A ** 2).sum(), 1e-9))
        rows.append({"scenario_id": cfg.scenario_id, "c_rate": cfg.c_rate, "ambient_C": cfg.ambient_c,
                     "heat_transfer_scale": cfg.heat_transfer_scale, **tr,
                     "A1_mcp_J_per_K": mcp1, "A1_hA_W_per_K": a1["theta2"] * mcp1, "A1_tau_s": 1 / a1["theta2"],
                     "A1_r2": a1["r2"],
                     "A2_tau_s": 1 / a2["theta2"] if a2["theta2"] > 0 else np.inf,
                     "A2_hA_W_per_K_with_true_mcp": a2["theta2"] * tr["mcp_true_J_per_K"],
                     "A2_R_eff_mOhm_with_true_mcp": 1e3 * a2["theta1"] * tr["mcp_true_J_per_K"],
                     "R_irr_equiv_mOhm": 1e3 * q_irr_over_i2, "A2_r2": a2["r2"],
                     "share_reversible_heat": float(1 - g.Q_irr_W.sum() / g.Q_total_W.sum())})
        log(f"A {cfg.scenario_id} h x{cfg.heat_transfer_scale:.2f}: tau true {tr['tau_true_s']:.0f} s, "
            f"A1 {rows[-1]['A1_tau_s']:.0f} s, A2 {rows[-1]['A2_tau_s']:.0f} s ({time.time() - t0:.0f} s)")
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ B. measured data
def part_b(ox: pd.DataFrame, ca: pd.DataFrame, log) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, held = [], []
    mcp_ox = CELLS["oxford"]["mass_kg"] * CP
    mcp_ca = CELLS["calce"]["mass_kg"] * CP
    w_ox = make_windows(ox)
    w_ox["cell_id"] = w_ox["segment_id"].map(ox.drop_duplicates("segment_id").set_index("segment_id")["cell_id"])
    for cell, w in w_ox.groupby("cell_id"):
        r = fit(w)
        rows.append({"dataset": "oxford", "unit": cell, **r, **to_physical(r, mcp_ox)})
        log(f"B oxford {cell}: tau {rows[-1]['tau_s']:.0f} s, R {rows[-1]['R_mOhm']:.2f} mOhm, r2 {r['r2']:.2f}")
    split = ox.drop_duplicates("cell_id").set_index("cell_id")["cross_cell_split"]
    w_tr = w_ox[w_ox.cell_id.map(split) == "train"]
    r = fit(w_tr)
    rows.append({"dataset": "oxford", "unit": "pooled training cells", **r, **to_physical(r, mcp_ox)})
    for cell, w in w_ox[w_ox.cell_id.map(split) == "test"].groupby("cell_id"):
        p = predict_dT(w, r)
        held.append({"dataset": "oxford", "held_out_cell": cell, "n_windows": len(w),
                     "rmse_dT_300s_model_C": float(np.sqrt(np.mean((w.dT - p) ** 2))),
                     "rmse_dT_300s_no_change_C": float(np.sqrt(np.mean(w.dT ** 2)))})
    # CALCE: ambient is the chamber set-point; skip the first 20 min of each file (set-point transients, C9)
    w_ca = make_windows(ca, skip_s=1200.0)
    r = fit(w_ca)
    rows.append({"dataset": "calce", "unit": "CX2-4, all files (first 20 min skipped)", **r, **to_physical(r, mcp_ca)})
    log(f"B calce: tau {rows[-1]['tau_s']:.0f} s, R {rows[-1]['R_mOhm']:.1f} mOhm, r2 {r['r2']:.2f}")
    r = fit(make_windows(ca))  # sensitivity: keep the set-point transients
    rows.append({"dataset": "calce", "unit": "CX2-4, all files, no skip", **r, **to_physical(r, mcp_ca)})
    log(f"B calce no skip: tau {rows[-1]['tau_s']:.0f} s, R {rows[-1]['R_mOhm']:.1f} mOhm, r2 {r['r2']:.2f}")
    for sp, w in w_ca.assign(sp=w_ca.segment_id.map(ca.drop_duplicates("segment_id").set_index("segment_id")
                                                    ["chamber_setpoint_C"])).groupby("sp"):
        if len(w) >= 30:
            r = fit(w)
            rows.append({"dataset": "calce", "unit": f"chamber {sp:.0f} C", **r, **to_physical(r, mcp_ca)})
    return pd.DataFrame(rows), pd.DataFrame(held)


# ------------------------------------------------------------------ C. ODE-constrained GRU, effective parameters
def part_c(frames: dict, log) -> pd.DataFrame:
    pkg = torch.load(HERE / "sequence_models_v2_outputs" / "h60" / "sequence_models_cross_cell_seed.pt",
                     map_location="cpu", weights_only=False)
    model = tsm.PhysicsGRU(len(tsm.FEATURES))
    model.load_state_dict(pkg["physics_gru"]["state"])
    model.eval()
    mu, sd, tm, ts = pkg["physics_gru"]["norm"]
    raw_idx = [tsm.FI[c] for c in tsm.PHYS_RAW]
    rows = []
    for name, (fr, ends, cap, extra) in frames.items():
        P, phys, mean = [], [], []
        with torch.no_grad():
            for s in range(0, len(ends), 4096):
                e = ends[s:s + 4096]
                m, _, p = model(tsm.to_t((fr.windows(e) - mu) / sd))
                P.append({k: v.numpy() for k, v in p.items()})
                phys.append(tsm.PhysicsGRU.physics_delta(tsm.to_t(fr.X[e][:, raw_idx]), p, 60.0).numpy())
                mean.append(m.numpy() * ts + tm)
        P = {k: np.concatenate([d[k] for d in P]) for k in P[0]}
        phys, mean = np.concatenate(phys), np.concatenate(mean)
        inc = fr.y[ends] - fr.X[ends, tsm.FI["cell_temperature_C"]]
        mcp = cap / P["inv_mcp"]                         # J/K
        ha = P["cooling"] * cap                          # W/K
        tau = 1 / (P["inv_mcp"] * P["cooling"])          # s
        rp =fr.df["resistance_proxy_ohm"].to_numpy(float)[ends]
        r_eff = 1e3 * P["joule_scale"] * rp
        row = {"dataset": name, "n": len(ends), **extra}
        for k, v in [("mcp_eff_J_per_K", mcp), ("hA_eff_W_per_K", ha), ("tau_eff_s", tau), ("R_eff_mOhm", r_eff),
                     ("joule_scale", P["joule_scale"]), ("bias_heat_W_per_Ah", P["bias_heat"])]:
            q = np.nanpercentile(v, [5, 25, 50, 75, 95])
            row |= {f"{k}_p5": q[0], f"{k}_p25": q[1], f"{k}_median": q[2], f"{k}_p75": q[3], f"{k}_p95": q[4]}
        row |= {"rmse_physics_term_vs_actual_C": float(np.sqrt(np.mean((phys - inc) ** 2))),
                "rmse_forecast_head_vs_actual_C": float(np.sqrt(np.mean((mean - inc) ** 2))),
                "rmse_physics_term_vs_forecast_head_C": float(np.sqrt(np.mean((phys - mean) ** 2)))}
        rows.append(row)
        log(f"C {name}: tau_eff median {row['tau_eff_s_median']:.0f} s (p5-p95 {row['tau_eff_s_p5']:.0f}-"
            f"{row['tau_eff_s_p95']:.0f}), mcp_eff median {row['mcp_eff_J_per_K_median']:.1f} J/K")
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    pybamm.settings.enable_telemetry = False
    lines = []

    def log(msg):
        print(msg, flush=True)
        lines.append(msg)

    a = part_a(log)
    a.to_csv(OUT / "pybamm_method_check.csv", index=False)

    ox = pd.read_pickle(HERE / "oxford_v2_grid.pkl")
    ca = pd.read_pickle(HERE / "calce_v2_grid.pkl")
    b, held = part_b(ox, ca, log)
    b.to_csv(OUT / "greybox_parameters.csv", index=False)
    held.to_csv(OUT / "greybox_heldout_check.csv", index=False)

    tgt = "future_temp_C_h60"
    fr_ox = tsm.Frame(ox, tgt, "cross_cell_split")
    del ox
    fr_ca = tsm.Frame(ca, tgt, None)
    fr_pb = tsm.Frame(crv.pybamm_frame(crv.PYBAMM_FILES["v2"], 60), tgt, "scenario_split")
    pb_tau = {}
    for _, s in pd.read_csv(HERE / "pybamm_v2_scenario_summary.csv").query("status == 'ok'").iterrows():
        pb_tau[s.scenario_id] = pybamm_truth(s.heat_transfer_scale)["tau_true_s"]
    pb_e = fr_pb.ends("test", None, SEED)
    taus = fr_pb.df["scenario_id"].map(pb_tau).to_numpy(float)[pb_e]
    frames = {
        "oxford_test_cells": (fr_ox, fr_ox.ends("test", 40_000, 7), 16.0, {}),
        "calce_cx2_4": (fr_ca, fr_ca.ends(None, None, 7), 1.35, {}),
        "pybamm_test": (fr_pb, pb_e, crv.PYBAMM_CAP_AH,
                        {"tau_true_s_median": float(np.median(taus)), "tau_true_s_min": float(taus.min()),
                         "tau_true_s_max": float(taus.max())}),
    }
    c = part_c(frames, log)
    c.to_csv(OUT / "ode_branch_effective_parameters.csv", index=False)

    meta = {"cp_J_per_kgK": CP, "cp_range": CP_RANGE, "window_steps": L, "dt_s": DT, "n_boot": N_BOOT,
            "cells": {k: {**v, "surface_m2": surface_m2(v["dims_mm"])} for k, v in CELLS.items()},
            "pybamm": pybamm.__version__, "torch": torch.__version__, "pandas": pd.__version__}
    (OUT / "config.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    (OUT / "run.log").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
