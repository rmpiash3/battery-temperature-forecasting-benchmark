"""Revision v2: closed-loop PyBaMM derating with the trained model in the loop (comments C26, C28, C29, C30).

Fixes relative to 17_closed_loop_pybamm_derating/run_closed_loop_pybamm_derating.py:
  1. Runs no longer stop at the first 4.2 V event or silently on a solver exception. Charging is CC-CV with a
     derating current cap: CC at the capped current until 4.2 V, then CV at 4.2 V. In CV the cap still applies
     (if the CV current exceeds the cap the controller returns to CC at the cap).
  2. Every run charges from SOC 0.20 to the same target SOC 0.80, so policies are compared at equal charge
     throughput. Charging time to target is the performance metric. Exposure is reported as seconds above
     45/50/55 C, not as a rate over runs of different length.
  3. The model-based policies use the trained adaptive gate (h = 300 s, seed 42) on the 30 s history of the
     simulated cell, not the hand-coded slope rule with a fixed 4 C standard deviation.
  4. A reactive baseline that applies the same step map to the measured temperature isolates the value of prediction.
  5. Solver: Casadi "safe" with dt_max = 10 s; model upper cut-off 4.4 V (see generate_pybamm_v2.py). Failures are recorded.

Usage: python closed_loop_v2.py [--quick]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pybamm

import calibrate_risk_v2 as cr
import preprocess_v2 as pp
import train_sequence_models_v2 as tsm

HERE = Path(__file__).resolve().parent
OUT = HERE / "closed_loop_v2_outputs"
CTRL_S = 30.0
H_MODEL = 300
SOC0, SOC_TARGET = 0.20, 0.80
MAX_TIME_S = 3 * 3600
T_SAFE, T_CAUTION, T_ALERT = 45.0, 50.0, 55.0
CAP_AH = 5.0
STEP_MAP = [(T_ALERT, 0.50), (T_CAUTION, 0.65), (T_SAFE, 0.80)]  # same map for measured T and predicted UCB90
POLICIES = ["no_derating", "fixed_80", "measured_T_steps", "measured_T_early", "ucb90_steps", "tri_adaptive"]
EARLY_SHIFT_C = 5.0  # measured_T_early: same step map, 5 C earlier (40/45/50 C) - is TRI just "derate earlier"?
CC_RETURN_HYST = 1.02  # return from CV to CC only if the CV current exceeds the cap by > 2 %


def scenarios(quick: bool) -> list[dict]:
    out = []
    for c in [2.0, 3.0]:
        for amb in [25.0, 35.0]:
            for hs in [1.0, 0.35]:
                out.append({"scenario_id": f"cl_{c:.0f}C_{amb:.0f}C_h{hs}", "c_rate": c, "ambient_c": amb, "heat_transfer_scale": hs})
    return out[:1] if quick else out


def parameter_values(amb: float, hs: float) -> pybamm.ParameterValues:
    pv = pybamm.ParameterValues("Chen2020")
    h = float(pv["Total heat transfer coefficient [W.m-2.K-1]"])
    pv.update({"Ambient temperature [K]": 273.15 + amb, "Initial temperature [K]": 273.15 + amb,
               "Total heat transfer coefficient [W.m-2.K-1]": h * hs, "Upper voltage cut-off [V]": 4.4})
    return pv


def step_factor(signal: float) -> float:
    for thr, f in STEP_MAP:
        if signal >= thr:
            return f
    return 1.0


class Controller:
    def __init__(self, predict, std_scale: float, r_proxy: float):
        self.predict, self.scale, self.r = predict, std_scale, r_proxy

    def signals(self, hist: pd.DataFrame) -> dict:
        h = hist.tail(tsm.SEQ_LEN + 12).copy()
        h["segment_id"] = "loop"
        h["resistance_proxy_ohm"] = self.r
        g = pp.add_features(h, CAP_AH)
        g["dummy_target"] = 0.0
        fr = tsm.Frame(g, "dummy_target", None)
        e = np.array([len(g) - 1])
        if not fr.end_ok[e[0]]:
            raise RuntimeError("controller history invalid")
        mu, s, use = self.predict(fr, e)
        s = s * self.scale
        p = float(cr.norm.sf(T_SAFE, loc=mu[0], scale=max(s[0], 1e-9)))
        ucb = float(mu[0] + 1.645 * s[0])
        return {"pred_mean_C": float(mu[0]), "pred_std_C": float(s[0]), "ucb90_C": ucb, "p_ge45": p,
                "tri": float(cr.tri(np.array([p]), np.array([ucb]), np.array([s[0]]))[0]), "physics_branch": bool(use[0])}


def choose(policy: str, t_meas: float, sig: dict | None, prev: float) -> float:
    if policy == "no_derating":
        return 1.0
    if policy == "fixed_80":
        return 0.8
    if policy == "measured_T_steps":
        return step_factor(t_meas)
    if policy == "measured_T_early":
        return step_factor(t_meas + EARLY_SHIFT_C)
    if policy == "ucb90_steps":
        return step_factor(sig["ucb90_C"])
    if policy == "tri_adaptive":  # rule of the manuscript's "UA adaptive risk" policy, now fed by the model
        f = 1.0 - 0.62 * sig["tri"]
        for thr, cap in [(T_SAFE, 0.85), (T_CAUTION, 0.70), (T_ALERT, 0.55)]:
            if sig["ucb90_C"] >= thr:
                f = min(f, cap)
        return float(np.clip(np.clip(f, 0.35, 1.0), prev - 0.10, prev + 0.10))
    raise ValueError(policy)


def solve(pv, steps: list[str], start):
    sim = pybamm.Simulation(pybamm.lithium_ion.SPMe({"thermal": "lumped"}), parameter_values=pv,
                            experiment=pybamm.Experiment(steps, period=f"{int(CTRL_S)} seconds"),
                            solver=pybamm.CasadiSolver(mode="safe", dt_max=10))
    return sim.solve(initial_soc=SOC0) if start is None else sim.solve(starting_solution=start)


def run(sc: dict, policy: str, ctrl: Controller) -> tuple[dict, pd.DataFrame]:
    pv = parameter_values(sc["ambient_c"], sc["heat_transfer_scale"])
    i_req = sc["c_rate"] * CAP_AH
    sol = solve(pv, [f"Rest for {int(CTRL_S)} seconds"], None)
    v0 = float(sol["Terminal voltage [V]"].entries[-1])
    # 12.5 min rest history before the charge starts (what a BMS would have logged): 16-step window + 5-min lag
    n_hist = tsm.SEQ_LEN + int(round(300 / pp.GRID_S))
    hist = pd.DataFrame({"time_s": -CTRL_S * np.arange(n_hist, 0, -1) + CTRL_S, "cell_temperature_C": sc["ambient_c"],
                         "current_A": 0.0, "voltage_V": v0, "ambient_temperature_C": sc["ambient_c"]})
    log, factor, status, t, n_cv_fallback = [], 1.0, "running", 0.0, 0
    while True:
        t_meas = float(hist["cell_temperature_C"].iloc[-1])
        # model signals drive the model-based policies; for the others they are computed once, at the first
        # step, only to report what each controller sees at t = 0 (C29)
        sig = ctrl.signals(hist) if policy in ("ucb90_steps", "tri_adaptive") or len(log) == 0 else None
        factor = choose(policy, t_meas, sig, factor)
        i_cap = i_req * factor
        v_last = float(sol["Terminal voltage [V]"].entries[-1])
        i_last = abs(float(sol["Current [A]"].entries[-1]))
        try:
            cc_ok = False
            if v_last < 4.199 or i_last > i_cap * CC_RETURN_HYST:
                try:
                    new = solve(pv, [f"Charge at {i_cap:.4f} A for {int(CTRL_S)} seconds or until 4.2 V"], sol)
                    cc_ok = float(new["Time [s]"].entries[-1]) > t + CTRL_S + 0.5
                except ValueError:  # zero-length CC step: cell still at 4.2 V at the capped current
                    cc_ok = False
                if cc_ok:
                    sol = new
                    rem = CTRL_S - (float(sol["Time [s]"].entries[-1]) - (t + CTRL_S))
                    if rem > 1.0:
                        sol = solve(pv, [f"Hold at 4.2 V for {rem:.1f} seconds"], sol)
                elif v_last < 4.15:  # CV voltage settles at 4.1989-4.2001 V; only far below that is a real failure
                    raise RuntimeError(f"CC step failed at {v_last:.4f} V")
                else:
                    n_cv_fallback += 1
            if not cc_ok:
                sol = solve(pv, [f"Hold at 4.2 V for {int(CTRL_S)} seconds"], sol)
        except Exception as exc:  # recorded, never silently treated as a finished run
            status = f"solver_failed: {type(exc).__name__}: {str(exc)[:100]}"
            break
        t_end = float(sol["Time [s]"].entries[-1]) - CTRL_S  # charge time (initial rest excluded)
        T = sol["X-averaged cell temperature [K]"].entries - 273.15
        tt = sol["Time [s]"].entries - CTRL_S
        seg = tt > t + 1e-9
        soc = SOC0 - float(sol["Discharge capacity [A.h]"].entries[-1]) / CAP_AH
        i_now = float(sol["Current [A]"].entries[-1])
        log.append({"time_s": t_end, "factor": factor, "i_cap_A": i_cap, "current_A": i_now,
                    "voltage_V": float(sol["Terminal voltage [V]"].entries[-1]), "cell_temperature_C": float(T[-1]),
                    "seg_max_T_C": float(T[seg].max()) if seg.any() else float(T[-1]), "soc": soc,
                    "measured_T_at_decision_C": t_meas, **({f"sig_{k}": v for k, v in sig.items()} if sig else {})})
        hist = pd.concat([hist, pd.DataFrame([{"time_s": t_end, "cell_temperature_C": float(T[-1]), "current_A": i_now,
                                                "voltage_V": log[-1]["voltage_V"], "ambient_temperature_C": sc["ambient_c"]}])],
                         ignore_index=True)
        t = t_end
        if soc >= SOC_TARGET:
            status = "reached_target"
            break
        if t >= MAX_TIME_S:
            status = "timeout"
            break
    lg = pd.DataFrame(log)
    full_T = sol["X-averaged cell temperature [K]"].entries - 273.15
    full_t = sol["Time [s]"].entries - CTRL_S
    dt = np.diff(full_t, prepend=full_t[0])
    first = log[0] if log else {}
    summary = {**sc, "policy": policy, "status": status, "charge_time_min": t / 60, "cv_fallback_steps": n_cv_fallback,
               "final_soc": float(lg["soc"].iloc[-1]) if len(lg) else np.nan, "peak_T_C": float(full_T.max()),
               **{f"seconds_ge_{int(x)}C": float(dt[full_T >= x].sum()) for x in (T_SAFE, T_CAUTION, T_ALERT)},
               "mean_factor": float(lg["factor"].mean()) if len(lg) else np.nan,
               "min_factor": float(lg["factor"].min()) if len(lg) else np.nan,
               "first_step_factor": first.get("factor"), "first_step_measured_T_C": first.get("measured_T_at_decision_C"),
               "first_step_ucb90_C": first.get("sig_ucb90_C"), "first_step_tri": first.get("sig_tri")}
    return summary, lg.assign(scenario_id=sc["scenario_id"], policy=policy)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    pybamm.settings.enable_telemetry = False
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    ox = pd.read_pickle(HERE / "oxford_v2_grid.pkl")
    fr_cross = tsm.Frame(ox, f"future_temp_C_h{H_MODEL}", "cross_cell_split")
    del ox
    predict, va_e, info = cr.build_gate(fr_cross, H_MODEL)
    scale = max(1.0, cr.oxford_std_scale(predict, fr_cross, va_e))  # never shrink intervals (step 3 finding)
    raw = pd.read_csv(HERE / "pybamm_v2_scenarios.csv")
    r_proxy = float(pd.concat([pp.resistance_events(g, CAP_AH) for _, g in raw.groupby("scenario_id")]).median())
    ctrl = Controller(predict, scale, r_proxy)
    print(f"gate ready ({time.time() - t0:.0f}s); std scale {scale:.3f}; R proxy {r_proxy:.4f} ohm", flush=True)

    summ, logs = [], []
    pols = POLICIES[:2] + POLICIES[3:4] if a.quick else POLICIES
    for sc in scenarios(a.quick):
        for pol in pols:
            ts = time.time()
            s, lg = run(sc, pol, ctrl)
            summ.append(s)
            logs.append(lg)
            print(f"[{time.time() - t0:6.0f}s] {sc['scenario_id']:18s} {pol:17s} {s['status']:15s} "
                  f"t={s['charge_time_min']:6.1f} min peak={s['peak_T_C']:5.1f} C >45C {s['seconds_ge_45C']:6.0f}s "
                  f"({time.time() - ts:.0f}s)", flush=True)
    sm = pd.DataFrame(summ)
    tag = "_quick" if a.quick else ""
    sm.to_csv(OUT / f"closed_loop_summary{tag}.csv", index=False)
    pd.concat(logs, ignore_index=True).to_csv(OUT / f"closed_loop_traces{tag}.csv", index=False)
    (OUT / f"closed_loop_config{tag}.json").write_text(json.dumps({
        "model": "adaptive gate h=300 s seed 42", "std_scale": scale, "r_proxy_ohm": r_proxy, "ctrl_period_s": CTRL_S,
        "soc0": SOC0, "soc_target": SOC_TARGET, "max_time_s": MAX_TIME_S, "step_map": STEP_MAP,
        "pybamm": pybamm.__version__, "model_options": "SPMe, lumped thermal, Chen2020, upper cut-off 4.4 V, CasadiSolver safe dt_max 10 s",
        **{k: v for k, v in info.items() if k != "weights"}}, indent=2, default=float), encoding="utf-8")
    cols = ["scenario_id", "policy", "status", "charge_time_min", "peak_T_C", "seconds_ge_45C", "seconds_ge_50C",
            "seconds_ge_55C", "mean_factor", "first_step_factor", "first_step_ucb90_C"]
    md = ["# Closed-loop v2 summary", "", "```", sm[cols].round(2).to_string(index=False), "```"]
    (OUT / f"summary{tag}.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
