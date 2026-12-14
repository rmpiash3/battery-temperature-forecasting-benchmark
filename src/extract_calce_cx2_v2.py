"""Stage 0 for CALCE: raw CX2_4 zip -> the per-sample CSV that preprocess_v2.py reads.

Same logic as the earlier 09_preprocessed_calce/preprocess_calce.py (CX2 part only, relative paths).
Columns used downstream: source_file, time_s, current_A, voltage_V, cell_temperature_C, ambient_temperature_C.
The ambient temperature is the chamber set-point parsed from the file name (e.g. "25degC"); no air
temperature was logged.

If the target CSV already exists it is NOT overwritten: the new extraction is written next to this script
and compared with it (verification mode).
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ZIP = ROOT / "03_CALCE_selected_thermal_drive" / "CX2_4_temperature_cycled.zip"
TARGET = ROOT / "09_preprocessed_calce" / "calce_cx2_4_standardized_thermal_validation.csv"
COLS = ["source_file", "time_s", "current_A", "voltage_V", "cell_temperature_C", "ambient_temperature_C"]


def extract() -> pd.DataFrame:
    frames = []
    with zipfile.ZipFile(ZIP) as z:
        for name in sorted(n for n in z.namelist() if n.lower().endswith(".txt") and "source data/" in n):
            if "readme" in name.lower():
                continue
            m = re.search(r"(\d+)degC", name)
            with z.open(name) as f:
                df = pd.read_csv(f, sep="\t", encoding="latin1", low_memory=False)
            if not {"Time", "mV", "mA", "Temperature"}.issubset(df.columns):
                continue
            out = pd.DataFrame({
                "source_file": name,
                "time_s": pd.to_numeric(df["Time"], errors="coerce"),
                "current_A": pd.to_numeric(df["mA"], errors="coerce") / 1000.0,
                "voltage_V": pd.to_numeric(df["mV"], errors="coerce") / 1000.0,
                "cell_temperature_C": pd.to_numeric(df["Temperature"], errors="coerce"),
                "ambient_temperature_C": float(m.group(1)) if m else np.nan,
            })
            out = (out.sort_values("time_s").drop_duplicates(subset=["time_s"])
                   .dropna(subset=["time_s", "current_A", "voltage_V", "cell_temperature_C"]).reset_index(drop=True))
            frames.append(out)
    return pd.concat(frames, ignore_index=True)[COLS]


def main() -> None:
    new = extract()
    if not TARGET.exists():
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        new.to_csv(TARGET, index=False)
        print(f"wrote {TARGET} rows={len(new)}")
        return
    old = pd.read_csv(TARGET, usecols=COLS, low_memory=False)[COLS]
    new.to_csv(HERE / "calce_cx2_4_extracted_check.csv", index=False)
    same_shape = old.shape == new.shape
    diff = (np.nanmax(np.abs(old.select_dtypes("number").to_numpy() - new.select_dtypes("number").to_numpy()))
            if same_shape else np.nan)
    print(f"existing CSV kept. rows old {len(old)} new {len(new)}; same shape {same_shape}; "
          f"max abs numeric difference {diff}; same files {bool((old.source_file == new.source_file).all()) if same_shape else False}")


if __name__ == "__main__":
    main()
