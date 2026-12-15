"""Turn experiments/results/runs.csv into summary tables and figures.

    python experiments/analyze.py
"""

import contextlib
import io
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
sys.path.insert(0, HERE)
import ACO  # noqa: E402
from problems import PROBLEMS, bfs_shortest  # noqa: E402
from run_experiments import BASELINE, SWEEPS  # noqa: E402

RES = os.path.join(HERE, "results")
FIG = os.path.join(RES, "figures")
LABELS = {"alpha": "alpha (pheromone weight)", "beta": "beta (heuristic weight)",
          "evaporation_rate": "rho (evaporation rate)", "Q": "Q (deposit amount)",
          "ants": "number of ants", "iterations": "iterations"}


def load():
    import csv
    with open(os.path.join(RES, "runs.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def agg(rows):
    gaps = [float(r["gap_pct"]) for r in rows if r["found"] == "1"]
    conv = [int(r["iter_to_optimum"]) for r in rows if r["iter_to_optimum"]]
    return {
        "n": len(rows),
        "found_pct": 100 * np.mean([r["found"] == "1" for r in rows]),
        "optimal_pct": 100 * np.mean([r["optimal"] == "1" for r in rows]),
        "gap_mean": np.mean(gaps) if gaps else np.nan,
        "ant_success": np.mean([float(r["ant_success_pct"]) for r in rows]),
        "iter_to_opt": np.median(conv) if conv else np.nan,
        "seconds": np.median([float(r["seconds"]) for r in rows]),  # median: a few runs include laptop sleep time
    }


def summary(rows):
    out = []
    for p in PROBLEMS:
        for sweep, values in SWEEPS.items():
            for v in values:
                sel = [r for r in rows if r["problem"] == p and r["sweep"] == sweep and float(r["value"]) == v]
                out.append({"problem": p, "sweep": sweep, "value": v, **agg(sel)})
    return out


def plot_sweeps(summ):
    os.makedirs(FIG, exist_ok=True)
    metrics = [("optimal_pct", "runs that found the optimum (%)"),
               ("gap_mean", "mean gap to optimum (%)"),
               ("ant_success", "ants reaching the goal (%)"),
               ("seconds", "median runtime per run (s)")]
    for sweep, values in SWEEPS.items():
        fig, axes = plt.subplots(1, 4, figsize=(18, 4.2))
        for p in PROBLEMS:
            pts = [s for s in summ if s["problem"] == p and s["sweep"] == sweep]
            for ax, (m, title) in zip(axes, metrics):
                ax.plot(values, [s[m] for s in pts], marker="o", label=p)
        for ax, (m, title) in zip(axes, metrics):
            ax.set_title(title, fontsize=10)
            ax.set_xlabel(LABELS[sweep])
            ax.axvline(BASELINE[sweep], color="grey", ls=":", lw=1)
            if sweep in ("Q",):
                ax.set_xscale("log")
            ax.grid(alpha=.3)
        axes[0].legend(fontsize=7)
        fig.suptitle(f"Effect of {LABELS[sweep]} (other parameters at baseline, 10 seeds)")
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, f"sweep_{sweep}.png"), dpi=110)
        plt.close(fig)


def plot_convergence(rows):
    # Baseline settings with 100 iterations: best cost so far / optimum.
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for p in PROBLEMS:
        sel = [r for r in rows if r["problem"] == p and r["sweep"] == "iterations" and float(r["value"]) == 100]
        curves = []
        for r in sel:
            opt = int(r["optimum"])
            c = [float(x) / opt if x else np.nan for x in r["best_curve"].split(" ")]
            curves.append(c)
        arr = np.array(curves, float)
        arr = arr[~np.isnan(arr).all(axis=1)]  # keep only seeds that found a path
        if len(arr) == 0:
            continue  # never found a path (e.g. random_30x30 at baseline)
        # Average only from the iteration where every kept seed has a path, so a
        # seed joining late cannot push the mean upwards.
        first = int(np.argmax(~np.isnan(arr).any(axis=0)))
        x = np.arange(first + 1, 101)
        ax.plot(x, arr[:, first:].mean(axis=0), label=f"{p} ({len(arr)}/{len(curves)} seeds)")
    ax.axhline(1, color="k", lw=.8)
    ax.set_xlabel("iteration")
    ax.set_ylabel("best length so far / optimum")
    ax.set_title("Convergence at baseline settings (mean of 10 seeds)")
    ax.grid(alpha=.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "convergence.png"), dpi=110)
    plt.close(fig)


def plot_problems():
    fig, axes = plt.subplots(2, 3, figsize=(14, 9.5))
    for ax, (name, fn) in zip(axes.flat, PROBLEMS.items()):
        p = fn()
        np.random.seed(0)
        with contextlib.redirect_stdout(io.StringIO()):
            path, _, cost = ACO.ACO(p, **BASELINE).run()
        ax.imshow(p.grid, cmap="Greys", vmin=0, vmax=1.4)
        if path:
            ys, xs = zip(*path)
            ax.plot(xs, ys, color="tab:orange", lw=2)
        ax.plot(p.start[1], p.start[0], "go", ms=9)
        ax.plot(p.dest[1], p.dest[0], "r*", ms=13)
        ax.set_title(f"{name}\nACO={cost if path else 'none'}  optimum={bfs_shortest(p)}", fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle("Benchmark problems with the path found at baseline (seed 0)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "problems.png"), dpi=110)
    plt.close(fig)


def write_tables(summ, rows):
    import csv
    with open(os.path.join(RES, "summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0]))
        w.writeheader()
        for s in summ:
            w.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items()})
    # Baseline per problem (sweep rows where the swept value equals the baseline).
    print("\n## baseline")
    print("problem | optimum | found% | optimal% | gap% | ant success% | median iter to opt | s")
    for p in PROBLEMS:
        sel = [r for r in rows if r["problem"] == p and r["sweep"] == "alpha" and float(r["value"]) == BASELINE["alpha"]]
        a = agg(sel)
        print(f"{p} | {sel[0]['optimum']} | {a['found_pct']:.0f} | {a['optimal_pct']:.0f} | {a['gap_mean']:.1f} | "
              f"{a['ant_success']:.1f} | {a['iter_to_opt']} | {a['seconds']:.2f}")
    for sweep in SWEEPS:
        print(f"\n## {sweep}  (optimal% / gap% / ant success%)")
        print("value | " + " | ".join(PROBLEMS))
        for v in SWEEPS[sweep]:
            cells = []
            for p in PROBLEMS:
                s = next(x for x in summ if x["problem"] == p and x["sweep"] == sweep and x["value"] == v)
                cells.append(f"{s['optimal_pct']:.0f} / {s['gap_mean']:.1f} / {s['ant_success']:.0f}")
            print(f"{v} | " + " | ".join(cells))


if __name__ == "__main__":
    rows = load()
    summ = summary(rows)
    write_tables(summ, rows)
    plot_sweeps(summ)
    plot_convergence(rows)
    plot_problems()
    print("\nfigures in", FIG)
