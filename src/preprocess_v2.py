"""Revision v2 preprocessing for Oxford and CALCE CX2_4.

Fixes relative to 08_preprocessed_oxford / 09_preprocessed_calce (supervisor comments C8, C12, C17, C18):

1. Oxford logger writes event rows in which the temperature channel was not sampled; these
   appear as cell_temperature_C == 0 (25-64 % of rows) and environment_temperature_C == 0 or
   -1000. They are now treated as missing, not as 0 degC measurements.
2. Isolated single-sample temperature spikes (e.g. 46.7 / 50.5 degC among ~25-37 degC
   neighbours) are removed with a rolling-median filter.
3. Both datasets are resampled to one common uniform grid (GRID_S seconds) so that a sequence
   of N steps spans the same physical time in every dataset.
4. Input features are causal (zero-order hold of the last valid sample at or before t); the
   target is the linearly interpolated temperature at t + h, valid only inside a contiguous
   segment (no interpolation across logging gaps / down-time).
5. Current is expressed as C-rate and heat as W per Ah so that features transfer between the
   16 Ah Kokam pouch (Oxford) and the 1.35 Ah CX2 prismatic cell (CALCE).
6. One resistance-proxy definition (|dV/dI| at current steps) is used for both datasets.
7. Absolute experiment time and the non-causal min-max SOC estimate are not used as features.

Outputs (in this folder):
    oxford_v2_grid.pkl, calce_v2_grid.pkl, dataset_description_v2.csv, preprocess_v2_log.md
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OXFORD_RAW = ROOT / "04_Oxford_energy_trading_degradation"
CALCE_PRE = ROOT / "09_preprocessed_calce" / "calce_cx2_4_standardized_thermal_validation.csv"

GRID_S = 30.0
HORIZONS_S = [60, 300, 600]
MAX_GAP_S = 900.0          # gap between valid temperature samples that starts a new segment
SAFE_TEMP_C = 45.0
T_VALID = (-20.0, 80.0)
AMB_VALID = (0.5, 70.0)
SPIKE_C = 3.0              # deviation from rolling median (valid samples) flagged as spike
CAPACITY_AH = {"oxford": 16.0, "calce": 1.35}
V_VALID = {"oxford": (2.5, 4.3), "calce": (2.5, 4.3)}

OXFORD_CROSS_SPLIT = {
    "BMP_cell1": "train", "BMR_cell1": "train", "SPM_cell1": "train",
    "BMP_cell2": "val", "BMR_cell2": "test", "SPM_cell2": "test",
}

LOG: list[str] = []


def log(msg: str) -> None:
    print(msg)
    LOG.append(msg)


# ---------------------------------------------------------------- cleaning
def clean_raw(df: pd.DataFrame, kind: str) -> pd.DataFrame:
    """df columns: time_s, current_A, voltage_V, cell_temperature_C, ambient_temperature_C."""
    df = df.dropna(subset=["time_s"]).sort_values("time_s", kind="mergesort")
    df = df.drop_duplicates(subset=["time_s"], keep="first").reset_index(drop=True)
    n = len(df)
    t = df["cell_temperature_C"].where(df["cell_temperature_C"].between(*T_VALID))
    if kind == "oxford":
        t = t.where(t > 0.5)  # 0 = channel not sampled in this event row
    amb = df["ambient_temperature_C"].where(df["ambient_temperature_C"].between(*AMB_VALID))
    v = df["voltage_V"].where(df["voltage_V"].between(*V_VALID[kind]))

    # spike filter on valid temperature samples only
    tv = t.dropna()
    med = tv.rolling(9, center=True, min_periods=3).median()
    spikes = (tv - med).abs() > SPIKE_C
    t.loc[spikes[spikes].index] = np.nan

    out = df.assign(cell_temperature_C=t, ambient_temperature_C=amb, voltage_V=v)
    stats = {
        "rows": n,
        "temp_invalid_pct": 100 * (1 - (t.notna().sum() + spikes.sum()) / n),
        "temp_spikes_removed": int(spikes.sum()),
        "ambient_invalid_pct": 100 * amb.isna().mean(),
        "voltage_invalid_pct": 100 * v.isna().mean(),
    }
    return out, stats


def resistance_events(df: pd.DataFrame, cap_ah: float) -> pd.Series:
    """|dV/dI| at genuine current steps between consecutive raw rows (same definition for all data)."""
    d = df.dropna(subset=["voltage_V", "current_A"])
    dt = d["time_s"].diff()
    di = d["current_A"].diff()
    dv = d["voltage_V"].diff()
    ok = (di.abs() > 0.1 * cap_ah) & (dt > 0) & (dt <= 60)
    r = (dv[ok] / di[ok]).abs()
    r = r[(r > 1e-5) & (r < 1.0)]
    return pd.Series(r.to_numpy(), index=d.loc[r.index, "time_s"].to_numpy())


def hold(src_t: np.ndarray, src_v: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Zero-order hold: last source value at or before each grid time (NaN before first)."""
    idx = np.searchsorted(src_t, grid, side="right") - 1
    out = np.full(grid.shape, np.nan)
    ok = idx >= 0
    out[ok] = src_v[idx[ok]]
    return out


# ---------------------------------------------------------------- resampling + features
def build_grid(df: pd.DataFrame, kind: str, cell_id: str, extra: dict) -> pd.DataFrame:
    cap = CAPACITY_AH[kind]
    tv = df.dropna(subset=["cell_temperature_C"])
    tt, TT = tv["time_s"].to_numpy(float), tv["cell_temperature_C"].to_numpy(float)
    if len(tt) < 10:
        return pd.DataFrame()

    r_ev = resistance_events(df, cap)
    r_roll = r_ev.rolling(51, min_periods=5).median().dropna() if len(r_ev) else r_ev
    r_fallback = float(r_ev.median()) if len(r_ev) else np.nan

    # segments split on long gaps between valid temperature samples
    seg_breaks = np.flatnonzero(np.diff(tt) > MAX_GAP_S) + 1
    seg_bounds = np.split(np.arange(len(tt)), seg_breaks)

    frames = []
    for s_id, ix in enumerate(seg_bounds):
        if len(ix) < 3:
            continue
        t0, t1 = tt[ix[0]], tt[ix[-1]]
        grid = np.arange(np.ceil(t0 / GRID_S) * GRID_S, t1 + 1e-9, GRID_S)
        if len(grid) < 40:
            continue
        seg_raw = df[(df["time_s"] >= t0 - MAX_GAP_S) & (df["time_s"] <= t1)]

        def hold_col(col: str) -> np.ndarray:
            s = seg_raw.dropna(subset=[col])
            return hold(s["time_s"].to_numpy(float), s[col].to_numpy(float), grid)

        t_seg, T_seg = tt[ix], TT[ix]
        g = pd.DataFrame({"time_s": grid})
        g["cell_temperature_C"] = hold(t_seg, T_seg, grid)        # causal input
        g["current_A"] = hold_col("current_A")
        g["voltage_V"] = hold_col("voltage_V")
        g["ambient_temperature_C"] = hold_col("ambient_temperature_C")
        if extra.get("ambient_setpoint") is not None:
            g["ambient_temperature_C"] = extra["ambient_setpoint"]
        if len(r_roll):
            g["resistance_proxy_ohm"] = hold(r_roll.index.to_numpy(float), r_roll.to_numpy(float), grid)
        else:
            g["resistance_proxy_ohm"] = np.nan
        g["resistance_proxy_ohm"] = g["resistance_proxy_ohm"].fillna(r_fallback)

        for h in HORIZONS_S:
            fut = np.interp(grid + h, t_seg, T_seg)
            fut[grid + h > t1] = np.nan
            g[f"future_temp_C_h{h}"] = fut
        g["segment_id"] = f"{cell_id}_s{s_id:04d}"
        frames.append(g)

    if not frames:
        return pd.DataFrame()
    g = pd.concat(frames, ignore_index=True)
    g["dataset"] = kind
    g["cell_id"] = cell_id
    for k, v in extra.items():
        if k != "ambient_setpoint":
            g[k] = v
    return add_features(g, cap)


def add_features(g: pd.DataFrame, cap: float) -> pd.DataFrame:
    by = g.groupby("segment_id", sort=False)
    lag2 = int(round(60 / GRID_S))     # 60 s
    lag10 = int(round(300 / GRID_S))   # 5 min
    g["c_rate"] = g["current_A"] / cap
    g["c_rate_abs"] = g["c_rate"].abs()
    g["c_rate_ma_5min"] = by["c_rate"].transform(lambda s: s.rolling(lag10, min_periods=1).mean())
    g["c_rate_rms_5min"] = np.sqrt(by["c_rate"].transform(lambda s: (s**2).rolling(lag10, min_periods=1).mean()))
    g["temp_ma_5min"] = by["cell_temperature_C"].transform(lambda s: s.rolling(lag10, min_periods=1).mean())
    g["dT_dt_60s_C_per_s"] = by["cell_temperature_C"].diff(lag2) / 60.0
    g["dT_dt_5min_C_per_s"] = by["cell_temperature_C"].diff(lag10) / 300.0
    g["temp_delta_ambient_C"] = g["cell_temperature_C"] - g["ambient_temperature_C"]
    g["heat_proxy_W_per_Ah"] = (g["current_A"] ** 2) * g["resistance_proxy_ohm"] / cap
    g["heat_proxy_ma_5min"] = by["heat_proxy_W_per_Ah"].transform(lambda s: s.rolling(lag10, min_periods=1).mean())
    for c in g.select_dtypes("float64").columns:
        if c != "time_s":
            g[c] = g[c].astype("float32")
    return g


# ---------------------------------------------------------------- datasets
def chronological_split(g: pd.DataFrame) -> pd.Series:
    q70, q85 = g["time_s"].quantile([0.70, 0.85])
    return pd.Series(np.where(g["time_s"] <= q70, "train", np.where(g["time_s"] <= q85, "val", "test")), index=g.index)


def process_oxford() -> pd.DataFrame:
    frames = []
    for path in sorted(OXFORD_RAW.glob("*_profileData.csv")):
        cell = path.name.replace("_profileData.csv", "")
        raw = pd.read_csv(path).rename(columns={"environment_temperature_C": "ambient_temperature_C"})
        clean, st = clean_raw(raw, "oxford")
        g = build_grid(clean, "oxford", cell, {"protocol_id": cell.split("_")[0]})
        g["cross_cell_split"] = OXFORD_CROSS_SPLIT[cell]
        g["chronological_split"] = chronological_split(g)
        log(f"- Oxford {cell}: raw rows {st['rows']:,}; temperature invalid {st['temp_invalid_pct']:.1f} %; "
            f"spikes removed {st['temp_spikes_removed']}; ambient invalid {st['ambient_invalid_pct']:.1f} %; "
            f"voltage invalid {st['voltage_invalid_pct']:.1f} %; grid rows {len(g):,}; segments {g['segment_id'].nunique()}")
        frames.append(g)
    return pd.concat(frames, ignore_index=True)


def process_calce() -> pd.DataFrame:
    cols = ["source_file", "time_s", "current_A", "voltage_V", "cell_temperature_C", "ambient_temperature_C"]
    raw = pd.read_csv(CALCE_PRE, usecols=cols)
    frames, tot = [], {"rows": 0, "spikes": 0}
    for src, part in raw.groupby("source_file", sort=True):
        setpoint = float(part["ambient_temperature_C"].iloc[0])
        clean, st = clean_raw(part.drop(columns="source_file"), "calce")
        tot["rows"] += st["rows"]
        tot["spikes"] += st["temp_spikes_removed"]
        m = re.search(r"CX2_4_(.+)\.txt", src)
        fid = m.group(1) if m else str(len(frames))
        g = build_grid(clean, "calce", f"CX2_4_{int(setpoint)}C_{fid}",
                       {"ambient_setpoint": setpoint, "source_file": src, "chamber_setpoint_C": setpoint})
        if len(g):
            frames.append(g)
    g = pd.concat(frames, ignore_index=True)
    g["cell_group"] = "CX2_4"
    log(f"- CALCE CX2_4: raw rows {tot['rows']:,}; files {raw['source_file'].nunique()}; spikes removed {tot['spikes']}; "
        f"grid rows {len(g):,}; segments {g['segment_id'].nunique()}")
    return g


def describe(ox: pd.DataFrame, ca: pd.DataFrame) -> pd.DataFrame:
    rows = []

    def add(name, split, d):
        T = d["cell_temperature_C"].dropna()
        y = d["future_temp_C_h60"].dropna()
        rows.append({
            "dataset": name, "split": split, "cells_or_files": d["cell_id"].nunique(),
            "segments": d["segment_id"].nunique(), "grid_rows": len(d),
            "hours": len(d) * GRID_S / 3600, "T_min_C": T.min(), "T_max_C": T.max(),
            "T_mean_C": T.mean(), "T_std_C": T.std(), "target_h60_std_C": y.std(),
            "frac_T_ge_45C": (T >= SAFE_TEMP_C).mean(), "c_rate_abs_p95": d["c_rate_abs"].quantile(0.95),
        })

    for sp in ["train", "val", "test"]:
        add("Oxford (cross-cell)", sp, ox[ox["cross_cell_split"] == sp])
    for sp_val, d in ca.groupby("chamber_setpoint_C"):
        add("CALCE CX2_4", f"chamber {int(sp_val)} C", d)
    add("CALCE CX2_4", "all", ca)
    return pd.DataFrame(rows)


def main() -> None:
    log(f"# Preprocess v2 log\n\nGrid {GRID_S:.0f} s; horizons {HORIZONS_S} s; segment gap {MAX_GAP_S:.0f} s; "
        f"spike threshold {SPIKE_C} C\n")
    ox = process_oxford()
    ca = process_calce()
    ox.to_pickle(HERE / "oxford_v2_grid.pkl")
    ca.to_pickle(HERE / "calce_v2_grid.pkl")
    desc = describe(ox, ca)
    desc.to_csv(HERE / "dataset_description_v2.csv", index=False)
    log("\n## Dataset description\n\n```\n" + desc.round(3).to_string(index=False) + "\n```")
    (HERE / "preprocess_v2_log.md").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
