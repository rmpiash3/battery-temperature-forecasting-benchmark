"""Revision v2: randomised open-loop PyBaMM charging scenarios for risk calibration and testing.

Replaces the 8 hand-picked scenarios of 11_pybamm_stress_scenarios (too few events to calibrate
or test exceedance risk). Each scenario is a CC-CV charge:
    "Charge at <c>C until 4.2 V", "Hold at 4.2 V until C/20"
with randomised C-rate, ambient temperature, cooling (heat-transfer scale), initial SOC and sensor fault.
Scenarios are split 50/50 into 'calib' and 'test' by scenario (seeded), so exceedance probabilities
can be recalibrated on one half and evaluated on the other.

Model: PyBaMM SPMe, lumped thermal, Chen2020 (LG M50, 5 Ah). Output period 30 s.
Output: pybamm_v2_scenarios.csv, pybamm_v2_scenario_summary.csv
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
import pybamm

HERE = Path(__file__).resolve().parent
N_SCENARIOS = 48
SEED = 2026
PERIOD = "30 seconds"
T_SAFE = 45.0


def parameter_values(ambient_c: float, h_scale: float) -> pybamm.ParameterValues:
    pv = pybamm.ParameterValues("Chen2020")
    h = float(pv["Total heat transfer coefficient [W.m-2.K-1]"])
    pv.update({"Ambient temperature [K]": 273.15 + ambient_c, "Initial temperature [K]": 273.15 + ambient_c,
               "Total heat transfer coefficient [W.m-2.K-1]": h * h_scale,
               # Chen2020's model cut-off equals the 4.2 V charge limit, so at >2C the transient overshoot
               # fires the model event and PyBaMM aborts the experiment after ~1 min. The protocol itself
               # (CC until 4.2 V, CV at 4.2 V) still enforces 4.2 V; the model event is only a safety stop.
               "Upper voltage cut-off [V]": 4.4})
    return pv


def draw_scenarios(rng) -> list[dict]:
    out = []
    for i in range(N_SCENARIOS):
        fault = rng.choice(["clean", "clean", "clean", "gaussian_noise", "drift"])
        out.append({
            "scenario_id": f"pb2_{i:03d}",
            "c_rate": float(np.round(rng.uniform(0.75, 3.0), 2)),
            "ambient_c": float(np.round(rng.uniform(15.0, 40.0), 1)),
            "heat_transfer_scale": float(np.round(np.exp(rng.uniform(np.log(0.3), np.log(1.5))), 3)),
            "initial_soc": float(np.round(rng.uniform(0.1, 0.4), 2)),
            "sensor_fault": str(fault),
        })
    split = rng.permutation(N_SCENARIOS)
    for k, idx in enumerate(split):
        out[idx]["scenario_split"] = "calib" if k < N_SCENARIOS // 2 else "test"
    return out


def run(cfg: dict, rng) -> pd.DataFrame:
    pv = parameter_values(cfg["ambient_c"], cfg["heat_transfer_scale"])
    exp = pybamm.Experiment([f"Charge at {cfg['c_rate']}C until 4.2 V", "Hold at 4.2 V until C/20"], period=PERIOD)
    # The default IDAKLU solver fails at the stiff CC->CV switch above ~2C (IDA_ERR_FAIL) and PyBaMM then returns
    # only the first ~30 s; Casadi "safe" mode with dt_max = 10 s solves the full CC-CV charge.
    sim = pybamm.Simulation(pybamm.lithium_ion.SPMe({"thermal": "lumped"}), parameter_values=pv, experiment=exp,
                            solver=pybamm.CasadiSolver(mode="safe", dt_max=10))
    sol = sim.solve(initial_soc=cfg["initial_soc"])
    cap = float(pv["Nominal cell capacity [A.h]"])
    T = sol["X-averaged cell temperature [K]"].entries - 273.15
    obs = T.copy()
    if cfg["sensor_fault"] == "gaussian_noise":
        obs = T + rng.normal(0, 0.7, len(T))
    elif cfg["sensor_fault"] == "drift":
        obs = T + np.linspace(0, 3.0, len(T))
    df = pd.DataFrame({
        "dataset_id": "PyBaMM_v2_SPMe_lumped_Chen2020", **{k: cfg[k] for k in cfg},
        "derating_policy": "none",
        "time_s": sol["Time [s]"].entries, "current_A": sol["Current [A]"].entries,
        "voltage_V": sol["Terminal voltage [V]"].entries, "cell_temperature_C": T, "observed_cell_temperature_C": obs,
        "discharge_capacity_Ah": sol["Discharge capacity [A.h]"].entries,
    })
    df["soc"] = np.clip(cfg["initial_soc"] - df["discharge_capacity_Ah"] / cap, 0, 1)
    df["ambient_temperature_C"] = cfg["ambient_c"]
    df = df.drop(columns=["ambient_c"])
    return df.drop_duplicates("time_s").reset_index(drop=True)


def main() -> None:
    pybamm.settings.enable_telemetry = False
    rng = np.random.default_rng(SEED)
    frames, summ = [], []
    for cfg in draw_scenarios(rng):
        t0 = time.time()
        try:
            df = run(cfg, rng)
        except Exception as exc:  # record, never silently drop
            summ.append({**cfg, "status": f"failed: {type(exc).__name__}: {str(exc)[:120]}"})
            print(cfg["scenario_id"], "FAILED", exc, flush=True)
            continue
        if df["soc"].iloc[-1] < 0.95:  # partial (infeasible) run: record, do not use
            summ.append({**cfg, "status": f"partial: final SOC {df['soc'].iloc[-1]:.2f}", "rows": len(df)})
            print(cfg["scenario_id"], "PARTIAL", flush=True)
            continue
        frames.append(df)
        summ.append({**cfg, "status": "ok", "rows": len(df), "duration_min": df["time_s"].max() / 60,
                     "final_soc": df["soc"].iloc[-1], "max_temp_C": df["cell_temperature_C"].max(),
                     "seconds_above_45C": float(30 * (df["cell_temperature_C"] >= T_SAFE).sum())})
        print(f"{cfg['scenario_id']} {cfg['c_rate']}C amb {cfg['ambient_c']} h {cfg['heat_transfer_scale']} "
              f"Tmax {df['cell_temperature_C'].max():.1f} ({time.time() - t0:.1f}s)", flush=True)
    pd.concat(frames, ignore_index=True).to_csv(HERE / "pybamm_v2_scenarios.csv", index=False)
    s = pd.DataFrame(summ)
    s.to_csv(HERE / "pybamm_v2_scenario_summary.csv", index=False)
    print(s.groupby("scenario_split")[["max_temp_C"]].describe().to_string())
    print("scenarios reaching 45 C:", int((s["max_temp_C"] >= T_SAFE).sum()), "of", len(s))


if __name__ == "__main__":
    main()
