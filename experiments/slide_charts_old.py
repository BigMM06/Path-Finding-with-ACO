"""Large-font charts for the presentation.

    python experiments/slide_charts.py
Needs results/summary.csv (analyze.py) and results/versions.csv (compare_versions.py).
"""

import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIG = os.path.join(RES, "figures")

plt.rcParams.update({"font.size": 17, "axes.titlesize": 19, "axes.labelsize": 17,
                     "xtick.labelsize": 15, "ytick.labelsize": 15, "legend.fontsize": 15,
                     "axes.spines.top": False, "axes.spines.right": False})
PROBS = ["open_10x10", "wall_gap_15x15", "u_trap_20x20", "random_20x20"]
COLORS = {"open_10x10": "#4C78A8", "wall_gap_15x15": "#F58518", "u_trap_20x20": "#54A24B",
          "random_20x20": "#B279A2"}
NAMES = {"alpha": "α (pheromone weight)", "beta": "β (heuristic weight)", "evaporation_rate": "ρ (evaporation)",
         "Q": "Q (deposit)", "ants": "number of ants", "iterations": "iterations"}
BASE = {"alpha": 1, "beta": 2, "evaporation_rate": 0.5, "Q": 100, "ants": 10, "iterations": 50}


def read(name):
    with open(os.path.join(RES, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sweep_overview():
    rows = read("summary.csv")
    fig, axes = plt.subplots(2, 3, figsize=(19, 10))
    for ax, sweep in zip(axes.flat, NAMES):
        for p in PROBS:
            pts = [r for r in rows if r["problem"] == p and r["sweep"] == sweep]
            xs = [float(r["value"]) for r in pts]
            ys = [float(r["gap_mean"]) if r["gap_mean"] not in ("", "nan") else np.nan for r in pts]
            ax.plot(xs, ys, marker="o", lw=2.5, ms=8, color=COLORS[p], label=p)
        ax.axvline(BASE[sweep], color="#888", ls=":", lw=1.5)
        ax.set_title(NAMES[sweep])
        if sweep == "Q":
            ax.set_xscale("log")
        ax.set_ylim(bottom=0)
        ax.grid(alpha=.3)
    for ax in axes[:, 0]:
        ax.set_ylabel("gap to optimum (%)")
    axes[0, 0].legend(loc="upper left", frameon=False)
    fig.suptitle("Lower is better · dotted line = value used in Main.py · 10 seeds per point", fontsize=17,
                 color="#555")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(FIG, "slide_sweeps.png"), dpi=100)
    plt.close(fig)


def versions_bar():
    rows = read("versions.csv")
    versions = [("original", "original code", "#9AA5B1"), ("original_tuned", "original + tuned params", "#4C78A8"),
                ("backtracking_only", "fix: backtracking", "#F58518"), ("mmas_only", "fix: MAX-MIN pheromone", "#B279A2"),
                ("improved", "both fixes", "#54A24B")]
    probs = PROBS + ["random_30x30"]
    fig, ax = plt.subplots(figsize=(19, 8.2))
    width = 0.16
    for i, (v, label, color) in enumerate(versions):
        means, notes = [], []
        for p in probs:
            sel = [r for r in rows if r["version"] == v and r["problem"] == p]
            found = [float(r["gap_pct"]) for r in sel if r["found"] == "1"]
            means.append(np.mean(found) if found else 0)
            notes.append(f"{100 * len(found) // len(sel)}%" if len(found) < len(sel) else "")
        x = np.arange(len(probs)) + (i - 2) * width
        bars = ax.bar(x, means, width, label=label, color=color)
        for b, m, n in zip(bars, means, notes):
            if n:
                ax.text(b.get_x() + b.get_width() / 2, m + 1.5, "found\n" + n if m else "none\nfound",
                        ha="center", va="bottom", fontsize=11, color="#333")
    ax.set_xticks(np.arange(len(probs)))
    ax.set_xticklabels(probs)
    ax.set_ylabel("mean gap to optimum (%)")
    ax.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    ax.grid(axis="y", alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "slide_versions.png"), dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    sweep_overview()
    versions_bar()
    print("ok")
