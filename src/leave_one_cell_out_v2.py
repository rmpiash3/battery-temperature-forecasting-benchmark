"""Revision v2: leave-one-cell-out (LOCO) and leave-one-protocol-out (LOPO) evaluation on Oxford (comment C19),
plus cross-cell conformal calibration of the gate's predictive std (step-3 finding: one validation cell under-covers).

Folds (Oxford: 3 load protocols BMP / BMR / SPM x 2 cells):
  LOCO  test = one cell; val = the same-index cell of the next protocol; train = the other 4 cells (incl. the sibling cell).
  LOPO  test = both cells of one protocol; val = cell1 of the next protocol; train = the remaining 3 cells.
Models are identical to train_sequence_models_v2.py (same features, targets, hyper-parameters, gate rule).

Cross-cell conformal: per LOCO fold, the gate's normalised residual |y - mu| / std on the held-out cell is stored.
The std scale for a cell is the 90 % quantile of the normalised residuals pooled over the OTHER five folds / 1.645,
so coverage on each cell is evaluated out-of-sample. The scale pooled over all six folds is the one to use downstream.

Usage: python leave_one_cell_out_v2.py [--horizon 60] [--seed 42] [--epochs 8] [--quick]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

import train_sequence_models_v2 as tsm

HERE = Path(__file__).resolve().parent
CELLS = ["BMP_cell1", "BMP_cell2", "BMR_cell1", "BMR_cell2", "SPM_cell1", "SPM_cell2"]
PROTOCOLS = ["BMP", "BMR", "SPM"]
NEXT = {"BMP": "BMR", "BMR": "SPM", "SPM": "BMP"}
SEQ_KINDS = ["gru", "lstm", "transformer", "physics_gru"]


def folds():
    out = []
    for c in CELLS:
        p, i = c.split("_")
        out.append({"scheme": "LOCO", "fold": c, "test": [c], "val": [f"{NEXT[p]}_{i}"]})
    for p in PROTOCOLS:
        test = [f"{p}_cell1", f"{p}_cell2"]
        out.append({"scheme": "LOPO", "fold": p, "test": test, "val": [f"{NEXT[p]}_cell1"]})
    for f in out:
        f["train"] = [c for c in CELLS if c not in f["test"] + f["val"]]
    return out


def ends_of(fr: tsm.Frame, cells: list[str], n_max: int | None, seed: int) -> np.ndarray:
    e = np.flatnonzero(fr.end_ok & np.isin(fr.split, cells))
    if n_max is not None and len(e) > n_max:
        e = np.sort(np.random.default_rng(seed).choice(e, n_max, replace=False))
    return e


def run_fold(fr: tsm.Frame, f: dict, h: float, seed: int, epochs: int, n_train: int, n_eval: int, log):
    tr_e = ends_of(fr, f["train"], n_train, seed)
    va_e = ends_of(fr, f["val"], n_eval, seed)
    te_e = ends_of(fr, f["test"], n_eval, 7)
    y = fr.y[te_e].astype(np.float64)
    cur = fr.X[te_e, tsm.FI["cell_temperature_C"]].astype(np.float64)
    preds = {"persistence": (cur, None)}
    for kind in SEQ_KINDS:
        t0 = time.time()
        model, st, _ = tsm.train_seq(kind, fr, tr_e, va_e, h, seed, epochs)
        preds[kind] = tsm.predict_seq(model, fr, te_e, st, kind == "physics_gru")
        log(f"   {kind} {time.time() - t0:.0f}s")
    x_tr = fr.X[tr_e]
    trees = {k: m.fit(x_tr, fr.y[tr_e] - x_tr[:, tsm.FI["cell_temperature_C"]]) for k, m in tsm.tree_models(seed).items()}
    comp_val = tsm.hybrid_components(trees, fr, va_e, h)
    w, _ = tsm.fit_hybrid_weights(comp_val, fr.y[va_e].astype(np.float64))
    wv = np.array([w[c] for c in comp_val.columns])
    q90 = float(np.quantile(np.abs(fr.y[va_e] - comp_val.to_numpy() @ wv), 0.90))
    cols = [tsm.FI[c] for c in tsm.OOD_FEATURES]
    om, osd = x_tr[:, cols].mean(0), x_tr[:, cols].std(0)
    osd[osd < 1e-6] = 1.0
    ood_thr = float(np.quantile(tsm.ood_score(fr, tr_e, om, osd), 0.95))
    amb_thr = float(x_tr[:, tsm.FI["ambient_temperature_C"]].max())
    comp = tsm.hybrid_components(trees, fr, te_e, h)
    for k in ["extra_trees", "hist_gradient_boosting", "ridge"]:
        preds[f"{k}_increment"] = (comp[k].to_numpy(), None)
    hyb = comp.to_numpy() @ wv
    hyb_s = np.sqrt(comp.std(axis=1).to_numpy() ** 2 + (q90 / 1.645) ** 2)
    preds["hybrid_conformal"] = (hyb, hyb_s)
    pm, ps = preds["physics_gru"]
    use = (fr.X[te_e, tsm.FI["ambient_temperature_C"]] > amb_thr) | (tsm.ood_score(fr, te_e, om, osd) > ood_thr)
    preds["adaptive_gate"] = (np.where(use, pm, hyb), np.where(use, ps, hyb_s))

    base = {"scheme": f["scheme"], "fold": f["fold"], "test_cells": "+".join(f["test"]), "val_cells": "+".join(f["val"]),
            "train_cells": "+".join(f["train"]), "n_train": len(tr_e), "n_test": len(y), "target_std_C": float(y.std()),
            "gate_physics_fraction": float(use.mean())}
    rows, boots = [], []
    for name, (p, s) in preds.items():
        rows.append({**base, "model": name, **tsm.metrics_row(y, p, cur, s)})
        if name != "persistence":
            for ref in ["persistence", "extra_trees_increment"]:
                if ref != name:
                    d, lo, hi = tsm.paired_bootstrap(y, p, preds[ref][0], 500, seed)
                    boots.append({**base, "model": name, "reference": ref, "rmse_diff_C": d, "ci95_lo": lo, "ci95_hi": hi})
    gm, gs = preds["adaptive_gate"]
    nres = pd.DataFrame({"fold": f["fold"], "nres": np.abs(y - gm) / np.maximum(gs, 1e-9), "abs_err": np.abs(y - gm),
                         "std": gs, "persist_abs_err": np.abs(y - cur)})
    return rows, boots, nres


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizon", type=int, default=60)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=8)
    ap.add_argument("--n-train", type=int, default=120_000)
    ap.add_argument("--n-eval", type=int, default=40_000)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    if a.quick:
        a.epochs, a.n_train, a.n_eval = 1, 5_000, 3_000
    # seed 42 keeps the original folder; other seeds get their own so nothing is overwritten
    out = HERE / "loco_v2_outputs" / (f"h{a.horizon}" + ("" if a.seed == 42 else f"_seed{a.seed}")
                                      + ("_quick" if a.quick else ""))
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    logf = open(out / "run.log", "w", encoding="utf-8")

    def log(msg):
        line = f"[{time.time() - t0:6.0f}s] {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    ox = pd.read_pickle(HERE / "oxford_v2_grid.pkl")
    fr = tsm.Frame(ox, f"future_temp_C_h{a.horizon}", "cell_id")  # split boundaries = cell boundaries
    del ox
    log("frame ready")
    all_rows, all_boot, all_nres = [], [], []
    for f in (folds()[:1] if a.quick else folds()):
        log(f"{f['scheme']} fold {f['fold']}: test {f['test']} val {f['val']} train {f['train']}")
        r, b, n = run_fold(fr, f, float(a.horizon), a.seed, a.epochs, a.n_train, a.n_eval, log)
        all_rows += r
        all_boot += b
        if f["scheme"] == "LOCO":
            all_nres.append(n)
        pd.DataFrame(all_rows).to_csv(out / "fold_metrics.csv", index=False)
        pd.DataFrame(all_boot).to_csv(out / "fold_bootstrap.csv", index=False)
        m = pd.DataFrame(r).set_index("model")
        log(f"   persistence {m.loc['persistence', 'rmse_C']:.3f}  ET {m.loc['extra_trees_increment', 'rmse_C']:.3f}  "
            f"transformer {m.loc['transformer', 'rmse_C']:.3f}  gate {m.loc['adaptive_gate', 'rmse_C']:.3f}")

    met = pd.DataFrame(all_rows)
    summ = (met.groupby(["scheme", "model"])
            .agg(folds=("fold", "nunique"), rmse_mean_C=("rmse_C", "mean"), rmse_min_C=("rmse_C", "min"),
                 rmse_max_C=("rmse_C", "max"), skill_mean=("skill_vs_persistence", "mean"),
                 skill_min=("skill_vs_persistence", "min"), bias_mean_C=("bias_C", "mean"))
            .reset_index().sort_values(["scheme", "rmse_mean_C"]))
    summ.to_csv(out / "summary_by_model.csv", index=False)
    bt = pd.DataFrame(all_boot)
    bt["significant"] = (bt["ci95_lo"] > 0) | (bt["ci95_hi"] < 0)
    sig = (bt.groupby(["scheme", "model", "reference"])
           .agg(folds=("fold", "nunique"), better_sig=("ci95_hi", lambda s: int((s < 0).sum())),
                worse_sig=("ci95_lo", lambda s: int((s > 0).sum())), mean_diff_C=("rmse_diff_C", "mean")).reset_index())
    sig.to_csv(out / "bootstrap_tally.csv", index=False)

    # ---- cross-cell conformal calibration of the gate std
    conf_rows, info = [], {}
    if len(all_nres) > 1:
        nr = pd.concat(all_nres, ignore_index=True)
        info["std_scale_pooled_6cells"] = float(np.quantile(nr["nres"], 0.90) / 1.645)
        info["persistence_q90_pooled_C"] = float(np.quantile(nr["persist_abs_err"], 0.90))
        for c in nr["fold"].unique():
            te, oth = nr[nr["fold"] == c], nr[nr["fold"] != c]
            sc = float(np.quantile(oth["nres"], 0.90) / 1.645)
            qp = float(np.quantile(oth["persist_abs_err"], 0.90))
            conf_rows.append({"held_out_cell": c, "std_scale_from_other_cells": sc,
                              "picp90_gate": float(np.mean(te["nres"] <= 1.645 * sc)),
                              "mpiw90_gate_C": float(np.mean(2 * 1.645 * sc * te["std"])),
                              "picp90_persistence_conformal": float(np.mean(te["persist_abs_err"] <= qp)),
                              "mpiw90_persistence_conformal_C": 2 * qp})
        pd.DataFrame(conf_rows).to_csv(out / "cross_cell_conformal.csv", index=False)
        (out / "cross_cell_conformal.json").write_text(json.dumps(info, indent=2), encoding="utf-8")

    f = lambda t: "```\n" + t.round(4).to_string(index=False) + "\n```"
    md = [f"# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = {a.horizon} s, seed {a.seed}", "",
          "## RMSE across folds", "", f(summ), "", "## Paired bootstrap tally (significant at 95 %)", "", f(sig), ""]
    if conf_rows:
        md += ["## Cross-cell conformal calibration of the gate std", "", "```", json.dumps(info, indent=1), "```", "",
               f(pd.DataFrame(conf_rows)), ""]
    (out / "summary.md").write_text("\n".join(md), encoding="utf-8")
    log("done")
    print("\n".join(md))


if __name__ == "__main__":
    main()
