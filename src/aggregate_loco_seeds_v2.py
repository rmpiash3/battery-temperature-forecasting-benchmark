"""Combine leave-one-cell-out / leave-one-protocol-out runs over seeds (C19: spread over seeds and held-out cells).

Reads loco_v2_outputs/h{H} (seed 42) and loco_v2_outputs/h{H}_seed{S}; writes loco_v2_outputs/seeds_summary.md
and seeds_*.csv. Seed spread = SD over seeds of the fold-mean skill; cell spread = range over folds and seeds.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE / "loco_v2_outputs"
HORIZONS = [60, 300, 600]
SEEDS = [42, 43, 44]


def folder(h: int, s: int) -> Path:
    return BASE / (f"h{h}" if s == 42 else f"h{h}_seed{s}")


def main() -> None:
    fm, bt, cc = [], [], []
    for h in HORIZONS:
        for s in SEEDS:
            d = folder(h, s)
            need = ["fold_metrics.csv", "bootstrap_tally.csv", "cross_cell_conformal.csv", "summary.md"]
            if not all((d / f).exists() for f in need):  # summary.md is written last: run complete
                print(f"missing or incomplete: {d.name}")
                continue
            fm.append(pd.read_csv(d / "fold_metrics.csv").assign(horizon_s=h, seed=s))
            bt.append(pd.read_csv(d / "bootstrap_tally.csv").assign(horizon_s=h, seed=s))
            cc.append(pd.read_csv(d / "cross_cell_conformal.csv").assign(horizon_s=h, seed=s))
    fm, bt, cc = pd.concat(fm), pd.concat(bt), pd.concat(cc)
    fm = fm[fm.model != "persistence"]

    per_seed = fm.groupby(["horizon_s", "scheme", "model", "seed"]).skill_vs_persistence.mean().rename("skill_mean")
    s1 = per_seed.groupby(["horizon_s", "scheme", "model"]).agg(skill_mean="mean", skill_sd_over_seeds="std",
                                                                n_seeds="count")
    s2 = fm.groupby(["horizon_s", "scheme", "model"]).skill_vs_persistence.agg(skill_min_fold="min",
                                                                               skill_max_fold="max")
    s3 = (fm.assign(neg=fm.skill_vs_persistence < 0).groupby(["horizon_s", "scheme", "model"]).neg.sum()
          .rename("folds_below_persistence"))
    summ = s1.join(s2).join(s3).reset_index().sort_values(["horizon_s", "scheme", "skill_mean"],
                                                          ascending=[True, True, False])
    tally = (bt.groupby(["horizon_s", "scheme", "model", "reference"])[["folds", "better_sig", "worse_sig"]].sum()
             .reset_index())
    conf = (cc.groupby(["horizon_s", "held_out_cell"]).agg(picp90_gate_mean=("picp90_gate", "mean"),
                                                            picp90_gate_min=("picp90_gate", "min"),
                                                            picp90_gate_max=("picp90_gate", "max"),
                                                            mpiw90_gate_C=("mpiw90_gate_C", "mean"))
            .reset_index())
    conf_mean = cc.groupby(["horizon_s", "seed"]).picp90_gate.mean().groupby("horizon_s").agg(["mean", "min", "max"])

    summ.to_csv(BASE / "seeds_skill_summary.csv", index=False)
    tally.to_csv(BASE / "seeds_bootstrap_tally.csv", index=False)
    conf.to_csv(BASE / "seeds_cross_cell_conformal.csv", index=False)
    fmt = {"float_format": lambda v: f"{v:.3f}"}
    md = ["# Leave-one-cell-out over seeds " + ", ".join(map(str, sorted(fm.seed.unique()))), "",
          "Skill = 1 - RMSE/RMSE_persistence. skill_mean = mean over seeds of the fold-mean skill;",
          "skill_sd_over_seeds = SD of that mean over seeds; min/max over all folds and seeds;",
          "folds_below_persistence counts fold x seed combinations with negative skill.", ""]
    for h in HORIZONS:
        md += [f"## h = {h} s", "", "```", summ[summ.horizon_s == h].drop(columns="horizon_s").to_string(index=False, **fmt),
               "```", ""]
    md += ["## Paired bootstrap, summed over seeds (significant at 95 %)", "",
           "```", tally[tally.reference == "persistence"].to_string(index=False), "```", "",
           "## Cross-cell conformal 90 % coverage of the gate, per held-out cell over seeds", "",
           "```", conf.to_string(index=False, **fmt), "```", "",
           "Mean over cells, per seed (mean / min / max over seeds):", "", "```", conf_mean.to_string(**fmt), "```"]
    (BASE / "seeds_summary.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    (BASE / "seeds_runs.json").write_text(json.dumps(sorted(map(int, fm.seed.unique()))), encoding="utf-8")


if __name__ == "__main__":
    main()
