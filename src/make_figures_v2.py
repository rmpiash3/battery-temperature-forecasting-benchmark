"""Revision v2: manuscript figures regenerated from the v2 outputs (comment C11: clean, no embedded titles,
no code labels, units in axis titles, same names as the text).

Output: figures_v2/*.png (300 dpi) and *.pdf. Each figure's data is also written as figures_v2/<name>_data.csv.
Usage: python make_figures_v2.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures_v2"
OUT.mkdir(exist_ok=True)
HORIZONS = [60, 300, 600]

# validated categorical order (dataviz reference palette, light mode; contrast relief = markers + legends + data csv)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
MARK = ["o", "s", "^", "D", "v", "P"]
NEUTRAL = "#8a8a8a"
BLUE_RAMP = ["#84b9f3", "#257de0", "#0f4a96"]  # sequential, for horizons 60 / 300 / 600 s
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

MODEL_NAMES = {"persistence": "Persistence", "transformer": "Transformer", "lstm": "LSTM", "gru": "GRU",
               "physics_gru": "ODE-constrained GRU", "extra_trees_increment": "Tree ensemble (ExtraTrees)",
               "adaptive_gate": "Routing gate"}
POLICY_NAMES = {"no_derating": "No derating", "fixed_80": "Fixed 80 % cap", "measured_T_steps": "Measured-T steps",
                "ucb90_steps": "Forecast UCB90 steps", "measured_T_early": "Measured-T steps, 5 °C earlier",
                "tri_adaptive": "TRI adaptive"}
SET_NAMES = {"oxford_cross_test": "Oxford (held-out cells)", "calce_cx2_external": "CALCE CX2-4",
             "pybamm_test": "PyBaMM (24 test scenarios)"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "legend.fontsize": 8,
    "lines.linewidth": 1.6, "lines.markersize": 5.5, "axes.axisbelow": True, "savefig.dpi": 300,
})


def save(fig, name, data: pd.DataFrame):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    data.to_csv(OUT / f"{name}_data.csv", index=False)
    plt.close(fig)
    print("wrote", name)


def risk_dir(h):
    # prefer the run whose Oxford conformal scale comes from leave-one-cell-out (other numbers identical)
    loco = HERE / f"risk_v2_outputs_h{h}_pybamm-v2_loco"
    return loco if loco.exists() else HERE / f"risk_v2_outputs_h{h}_pybamm-v2"


# ---------------------------------------------------------------- Fig. A: RMSE vs horizon, persistence reference
def fig_rmse_horizon():
    rows = []
    for h in HORIZONS:
        m = pd.read_csv(HERE / "sequence_models_v2_outputs" / f"h{h}" / "metrics_mean_std.csv")
        m = m[(m.train_setting == "oxford_cross_cell") & m.model.isin(MODEL_NAMES)]
        rows.append(m.assign(horizon_s=h))
    d = pd.concat(rows)[["horizon_s", "eval_setting", "model", "rmse_C_mean", "rmse_C_std", "skill_vs_persistence_mean"]]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
    for ax, es in zip(axes, ["oxford_cross_test", "calce_cx2_external"]):
        k = 0
        for mod, lab in MODEL_NAMES.items():
            s = d[(d.eval_setting == es) & (d.model == mod)].sort_values("horizon_s")
            if mod == "persistence":
                ax.plot(s.horizon_s, s.rmse_C_mean, ls="--", color=NEUTRAL, lw=1.4, label=lab, zorder=3)
                continue
            ax.errorbar(s.horizon_s, s.rmse_C_mean, yerr=s.rmse_C_std, color=C[k], marker=MARK[k], capsize=2,
                        label=lab, mec="white", mew=0.8)
            k += 1
        ax.set_xticks(HORIZONS)
        ax.set_xlabel("Forecast horizon (s)")
        ax.set_ylabel("RMSE (°C)")
        ax.set_ylim(bottom=0)
        ax.set_title(SET_NAMES[es], loc="left", fontsize=9, color=INK)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout()
    save(fig, "fig_rmse_vs_horizon", d)


# ---------------------------------------------------------------- Fig. B: bias by actual temperature (C22)
def fig_bias_by_bin():
    d = pd.concat([pd.read_csv(risk_dir(h) / "risk_by_temperature_bin.csv").assign(horizon_s=h) for h in HORIZONS])
    order = ["<40", "40-45", "45-50", "50-55", "55-60", "60-65", "65-70", ">=70"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
    for ax, es in zip(axes, ["calce_cx2_external", "pybamm_test"]):
        for i, h in enumerate(HORIZONS):
            s = d[(d.eval_setting == es) & (d.horizon_s == h)].set_index("fine_bin").reindex(order).dropna(subset=["n"])
            s = s[s.n >= 30]  # CALCE 55-60 C holds a single file-boundary transient (23 -> 55 C in 60 s)
            x = [order.index(b) for b in s.index]
            ax.plot(x, s.bias_C, marker="o", color=BLUE_RAMP[i], label=f"{h} s", mec="white", mew=0.8)
        ax.axhline(0, color=AXIS, lw=1)
        ax.set_xticks(range(len(order)), [o.replace(">=", "≥") for o in order], rotation=30)
        ax.set_xlabel("Actual future temperature (°C)")
        ax.set_title(SET_NAMES[es], loc="left", fontsize=9, color=INK)
    axes[0].set_ylabel("Mean error, predicted − actual (°C)")
    axes[1].legend(title="Horizon", loc="lower left", title_fontsize=8)
    fig.tight_layout()
    save(fig, "fig_bias_by_temperature", d)


# ---------------------------------------------------------------- Fig. C: risk monotonic in temperature (C24)
def fig_risk_by_bin():
    d = pd.concat([pd.read_csv(risk_dir(h) / "risk_by_temperature_bin.csv").assign(horizon_s=h) for h in HORIZONS])
    d = d[d.eval_setting == "pybamm_test"]
    order = ["<40", "40-45", "45-50", "50-55", "55-60", "60-65", "65-70", ">=70"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
    for ax, col, lab in zip(axes, ["p_iso", "tri_iso"], ["recalibrated P(T ≥ 45 °C)", "thermal risk index (TRI)"]):
        for i, h in enumerate(HORIZONS):
            s = d[d.horizon_s == h].set_index("fine_bin").reindex(order)
            ax.plot(range(len(order)), s[col], marker="o", color=BLUE_RAMP[i], label=f"{h} s", mec="white", mew=0.8)
        ax.axvline(1.5, color=AXIS, lw=1, ls=":")
        ax.set_xticks(range(len(order)), [o.replace(">=", "≥") for o in order], rotation=30)
        ax.set_xlabel("Actual future temperature (°C)")
        ax.set_ylabel(f"Mean {lab}")
        ax.set_ylim(0, 1.02)
        ax.tick_params(labelleft=True)
    axes[0].legend(title="Horizon", loc="lower right", title_fontsize=8)
    fig.tight_layout()
    save(fig, "fig_risk_by_temperature", d)


# ---------------------------------------------------------------- Fig. D: reliability diagram, PyBaMM test, 300 s
def fig_reliability(h=300):
    r = pd.read_csv(risk_dir(h) / "risk_rows_pybamm_test.csv")
    edges = np.linspace(0, 1, 11)
    rows = []
    for col, lab in [("p_gauss", "Gaussian"), ("p_iso", "Isotonic (fitted on calibration scenarios)")]:
        b = np.clip(np.digitize(r[col], edges) - 1, 0, 9)
        g = r.groupby(b).agg(pred=(col, "mean"), obs=("event", "mean"), n=("event", "size")).reset_index()
        rows.append(g.assign(method=lab))
    d = pd.concat(rows)
    fig, ax = plt.subplots(figsize=(3.6, 3.3))
    ax.plot([0, 1], [0, 1], color=AXIS, lw=1, ls="--")
    for i, (lab, s) in enumerate(d.groupby("method", sort=False)):
        ax.plot(s.pred, s.obs, marker=MARK[i], color=C[i], label=lab, mec="white", mew=0.8)
    ax.set_xlabel("Predicted P(T ≥ 45 °C)")
    ax.set_ylabel("Observed frequency")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.legend(loc="upper left")
    fig.tight_layout()
    save(fig, f"fig_reliability_h{h}", d)


# ---------------------------------------------------------------- Fig. E: 90 % interval coverage transfer (C23)
def fig_coverage():
    d = pd.concat([pd.read_csv(risk_dir(h) / "interval_calibration.csv").assign(horizon_s=h) for h in HORIZONS])
    meth = {"gate_conformal_oxford": "Routing gate, Oxford-calibrated",
            "gate_conformal_pybamm": "Routing gate, PyBaMM-calibrated",
            "persistence_conformal_oxford": "Persistence + conformal, Oxford-calibrated",
            "persistence_conformal_pybamm": "Persistence + conformal, PyBaMM-calibrated"}
    sets = ["oxford_cross_test", "calce_cx2_external", "pybamm_test"]
    d = d[d.method.isin(meth) & d.eval_setting.isin(sets)]
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.8), sharey=True)
    w = 0.2
    for ax, h in zip(axes, HORIZONS):
        for i, (m, lab) in enumerate(meth.items()):
            s = d[(d.horizon_s == h) & (d.method == m)].set_index("eval_setting").reindex(sets)
            ax.bar(np.arange(3) + (i - 1.5) * w, s.picp90, width=w - 0.03, color=C[i], label=lab)
        ax.axhline(0.9, color=INK2, lw=1, ls="--")
        ax.set_xticks(range(3), ["Oxford", "CALCE", "PyBaMM"])
        ax.set_ylim(0, 1.05)
        ax.set_title(f"Horizon {h} s", loc="left", fontsize=9, color=INK)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("90 % interval coverage")
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.14))
    fig.tight_layout()
    save(fig, "fig_interval_coverage", d)


# ---------------------------------------------------------------- Fig. F: onset detection (early warning)
def fig_onset():
    d = pd.concat([pd.read_csv(risk_dir(h) / "exceedance_scores.csv").assign(horizon_s=h) for h in HORIZONS])
    d = d[d.eval_setting == "pybamm_test_onset"]
    scores = {"p_gauss": "P(T ≥ 45 °C), forecast", "ucb90_C": "UCB90, forecast", "tri_iso": "TRI",
              "current_C": "Measured temperature"}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for ax, col, lab in zip(axes, ["auroc", "recall_at_fa5"], ["AUROC", "Recall at 5 % false alarms"]):
        k = 0
        for sc, name in scores.items():
            s = d[d.score == sc].sort_values("horizon_s")
            if sc == "current_C":
                ax.plot(s.horizon_s, s[col], ls="--", color=NEUTRAL, marker="o", label=name)
            else:
                ax.plot(s.horizon_s, s[col], color=C[k], marker=MARK[k], label=name, mec="white", mew=0.8)
                k += 1
        ax.set_xticks(HORIZONS)
        ax.set_xlabel("Forecast horizon (s)")
        ax.set_ylabel(lab)
        ax.set_ylim(0, 1.02)
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout()
    save(fig, "fig_onset_detection", d)


# ---------------------------------------------------------------- Fig. G/H: closed loop (C26-C29)
def fig_closed_loop():
    s = pd.read_csv(HERE / "closed_loop_v2_outputs" / "closed_loop_summary.csv")
    pols = list(POLICY_NAMES)
    # change relative to no derating in the same scenario; marker = mean of 8 scenarios, bars = min-max
    ref = s[s.policy == "no_derating"].set_index("scenario_id")
    dd = s[s.policy != "no_derating"].copy()
    for c in ["charge_time_min", "peak_T_C", "seconds_ge_55C"]:
        dd[f"d_{c}"] = dd[c].to_numpy() - ref.loc[dd.scenario_id, c].to_numpy()
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharex=True)
    for ax, col, lab in zip(axes, ["d_peak_T_C", "d_seconds_ge_55C"],
                            ["Change in peak temperature (°C)", "Change in time at ≥ 55 °C (s)"]):
        for i, p in enumerate(pols):
            if p == "no_derating":
                continue
            sp = dd[dd.policy == p]
            x, y = sp.d_charge_time_min, sp[col]
            ax.errorbar(x.mean(), y.mean(), xerr=[[x.mean() - x.min()], [x.max() - x.mean()]],
                        yerr=[[y.mean() - y.min()], [y.max() - y.mean()]], fmt=MARK[i], color=C[i], ms=7,
                        mec="white", mew=1, elinewidth=1, capsize=0, label=POLICY_NAMES[p], zorder=3)
        ax.axhline(0, color=AXIS, lw=1)
        ax.axvline(0, color=AXIS, lw=1)
        ax.set_xlabel("Added charging time vs no derating (min)")
        ax.set_ylabel(lab)
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.14))
    fig.tight_layout()
    save(fig, "fig_closed_loop_tradeoff", dd)

    tr = pd.read_csv(HERE / "closed_loop_v2_outputs" / "closed_loop_traces.csv")
    sc = "cl_3C_35C_h1.0"
    t = tr[tr.scenario_id == sc]
    fig, axes = plt.subplots(2, 1, figsize=(6.0, 4.4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    for i, p in enumerate(pols):
        tp = t[t.policy == p]
        axes[0].plot(tp.time_s / 60, tp.cell_temperature_C, color=C[i], label=POLICY_NAMES[p])
        axes[1].step(tp.time_s / 60, tp.factor, where="pre", color=C[i])
    for y in (45, 50, 55):
        axes[0].axhline(y, color=AXIS, lw=0.8, ls=":")
    axes[0].set_ylabel("Cell temperature (°C)")
    axes[1].set_ylabel("Current factor (–)")
    axes[1].set_xlabel("Time (min)")
    axes[1].set_ylim(0.3, 1.05)
    axes[0].legend(loc="lower right", ncol=2)
    fig.tight_layout()
    save(fig, "fig_closed_loop_trace_3C_35C", t)


# ---------------------------------------------------------------- Fig. I: leave-one-cell-out spread (C19)
def fig_loco():
    # Mean over the available seeds per fold; the vertical bar spans min-max over seeds.
    rows = []
    for h in [60, 300, 600]:
        for seed in [42, 43, 44]:
            f = HERE / "loco_v2_outputs" / (f"h{h}" + ("" if seed == 42 else f"_seed{seed}")) / "fold_metrics.csv"
            if f.exists():
                rows.append(pd.read_csv(f).assign(horizon_s=h, seed=seed))
    if not rows:
        print("skip LOCO figure (no outputs yet)")
        return
    d = pd.concat(rows)
    d = d[(d.scheme == "LOCO") & d.model.isin(MODEL_NAMES)]
    n_seeds = d.seed.nunique()
    d = (d.groupby(["horizon_s", "fold", "model"]).skill_vs_persistence
          .agg(skill_mean="mean", skill_min="min", skill_max="max", n_seeds="count").reset_index())
    mods = [m for m in MODEL_NAMES if m != "persistence"]
    n_h = d.horizon_s.nunique()
    fig, axes = plt.subplots(1, n_h, figsize=(3.3 * n_h, 3.0), squeeze=False, sharey=True)
    for ax, (h, dh) in zip(axes[0], d.groupby("horizon_s")):
        folds = sorted(dh.fold.unique())
        for i, m in enumerate(mods):
            s = dh[dh.model == m].set_index("fold").reindex(folds)
            x = np.arange(len(folds)) + (i - 2.5) * 0.1
            if n_seeds > 1:
                ax.vlines(x, s.skill_min, s.skill_max, color=C[i], lw=1, zorder=2)
            ax.scatter(x, s.skill_mean, color=C[i], marker=MARK[i],
                       s=22, label=MODEL_NAMES[m], edgecolor="white", lw=0.6, zorder=3)
        ax.axhline(0, color=INK2, lw=1, ls="--")
        ax.set_xticks(range(len(folds)), [f.replace("_cell", " c") for f in folds], rotation=30)
        ax.set_xlabel("Held-out Oxford cell")
        ax.set_title(f"Horizon {h} s", loc="left", fontsize=9, color=INK)
    axes[0][0].set_ylabel("Skill vs persistence" + (f"\n(mean, bar = range over {n_seeds} seeds)" if n_seeds > 1 else ""))
    h_, l_ = axes[0][0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.16))
    fig.tight_layout()
    save(fig, "fig_leave_one_cell_out", d)


# ---------------------------------------------------------------- Fig. J: thermal parameters (C14)
def fig_thermal():
    base = HERE / "thermal_identification_v2_outputs"
    if not (base / "pybamm_method_check.csv").exists():
        print("skip thermal figure (no outputs yet)")
        return
    a = pd.read_csv(base / "pybamm_method_check.csv")
    b = pd.read_csv(base / "greybox_parameters.csv")
    c = pd.read_csv(base / "ode_branch_effective_parameters.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1, 1.25]})
    lim = [400, 3000]
    ax1.plot(lim, lim, color=NEUTRAL, lw=1, ls="--", zorder=1)
    ax1.scatter(a.tau_true_s, a.A1_tau_s, color=C[0], marker=MARK[0], s=26, edgecolor="white", lw=0.6, zorder=3,
                label="Heat from the model (exact)")
    ax1.scatter(a.tau_true_s, a.A2_tau_s, color=C[1], marker=MARK[1], s=26, edgecolor="white", lw=0.6, zorder=3,
                label="Heat assumed I²R, constant R")
    ax1.set(xscale="log", yscale="log", xlim=lim, ylim=[250, 3000], xlabel="True τ = m c_p / hA (s)",
            ylabel="Identified τ (s)")
    from matplotlib.ticker import NullFormatter
    for axis, ticks in [(ax1.xaxis, [500, 1000, 2000]), (ax1.yaxis, [300, 500, 1000, 2000])]:
        axis.set_major_locator(plt.FixedLocator(ticks))
        axis.set_major_formatter(plt.FixedFormatter([str(t) for t in ticks]))
        axis.set_minor_formatter(NullFormatter())
    ax1.set_title("PyBaMM, 12 scenarios", loc="left", fontsize=9, color=INK)
    ax1.legend(loc="upper left", fontsize=7)
    names = {"oxford_test_cells": "Oxford test cells", "calce_cx2_4": "CALCE CX2-4", "pybamm_test": "PyBaMM test"}
    ox_ref = b[(b.dataset == "oxford") & b.unit.isin(["BMR_cell2", "SPM_cell2"])].tau_s
    refs = {"oxford_test_cells": (ox_ref.min(), ox_ref.max(), "grey-box"),
            "pybamm_test": (c.loc[c.dataset == "pybamm_test", "tau_true_s_min"].iloc[0],
                            c.loc[c.dataset == "pybamm_test", "tau_true_s_max"].iloc[0], "true")}
    rows = []
    for i, (_, r) in enumerate(c.iterrows()):
        y = len(c) - 1 - i
        if r.dataset in refs:
            lo, hi, kind = refs[r.dataset]
            ax2.fill_betweenx([y - 0.32, y + 0.32], lo, hi, color=GRID, zorder=1)
            ax2.text(hi * 1.15, y + 0.33, f"{kind} τ", fontsize=7, color=INK2, va="bottom")
        ax2.plot([r.tau_eff_s_p5, r.tau_eff_s_p95], [y, y], color=C[3], lw=1.2, zorder=2)
        ax2.plot([r.tau_eff_s_p25, r.tau_eff_s_p75], [y, y], color=C[3], lw=5, solid_capstyle="butt", zorder=2)
        ax2.scatter(r.tau_eff_s_median, y, color=INK, s=18, zorder=3)
        rows.append({"dataset": r.dataset, **{k: r[k] for k in c.columns if k.startswith("tau_")}})
    ax2.set_yticks(range(len(c)), [names[d] for d in c.dataset[::-1]])
    ax2.set(xscale="log", xlabel="Effective τ of the ODE-constrained GRU (s)", ylim=[-0.7, len(c) - 0.3])
    ax2.set_title("Per-sample spread: median, 25-75 %, 5-95 %", loc="left", fontsize=9, color=INK)
    fig.tight_layout()
    save(fig, "fig_thermal_parameters", pd.concat([a.assign(panel="a"), pd.DataFrame(rows).assign(panel="b")]))


if __name__ == "__main__":
    fig_thermal()
    fig_rmse_horizon()
    fig_bias_by_bin()
    fig_risk_by_bin()
    fig_reliability()
    fig_coverage()
    fig_onset()
    fig_closed_loop()
    fig_loco()
