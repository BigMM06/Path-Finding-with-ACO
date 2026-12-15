"""Animations and picture grids for the presentation.

    python experiments/animate.py
Writes into experiments/results/figures/:
  anim_<problem>.gif        original vs improved: pheromone map + ant paths per iteration
  params_<name>.png         final pheromone map and best path for different values
  snapshots_<problem>.png   a few iterations of one original run
"""

import contextlib
import io
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
sys.path.insert(0, HERE)
import ACO  # noqa: E402
from improved_aco import ImprovedACO  # noqa: E402
from problems import PROBLEMS, bfs_shortest  # noqa: E402
from run_experiments import BASELINE  # noqa: E402
from compare_versions import FIX_PARAMS  # noqa: E402

FIG = os.path.join(HERE, "results", "figures")


class CapturingACO(ACO.ACO):
    """Original algorithm; keeps one snapshot per iteration (not per step)."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.frames = []

    def save_step(self, *a, **kw):
        pass

    def update_pheromone(self, paths, moves, distances):
        super().update_pheromone(paths, moves, distances)
        self.frames.append(dict(paths=[list(p) for p in paths], best=list(self.best_path or []),
                                best_cost=self.best_cost, pher=self.pheromones.copy()))


class CapturingImproved(ImprovedACO):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.frames = []

    def on_iteration(self, walks):
        self.frames.append(dict(paths=[list(w[0]) for w in walks], best=list(self.best_path or []),
                                best_cost=self.best_cost, pher=self.pheromones.copy()))


def run_capture(cls, problem, seed, **params):
    np.random.seed(seed)
    aco = cls(problem, **params)
    with contextlib.redirect_stdout(io.StringIO()):
        aco.run()
    return aco.frames


def cell_pheromone(pher, grid):
    """Total pheromone leaving each cell; walls become NaN (drawn dark)."""
    total = pher.sum(axis=2).astype(float)
    total[grid == 1] = np.nan
    return total


def draw_frame(ax, problem, frame, title, norm):
    ax.clear()
    data = cell_pheromone(frame["pher"], problem.grid)
    cmap = plt.get_cmap("YlOrBr").copy()
    cmap.set_bad("#2b2b2b")
    ax.imshow(np.where(np.isnan(data), np.nan, np.maximum(data, norm.vmin)), cmap=cmap, norm=norm)
    for path in frame["paths"][:40]:
        ys, xs = zip(*path)
        ax.plot(xs, ys, color="#3b6fb6", alpha=0.25, lw=1)
    if frame["best"]:
        ys, xs = zip(*frame["best"])
        ax.plot(xs, ys, color="#d62728", lw=2.5)
    ax.plot(problem.start[1], problem.start[0], "o", color="#2ca02c", ms=10, mec="k")
    ax.plot(problem.dest[1], problem.dest[0], "*", color="#d62728", ms=16, mec="k")
    ax.set_title(title, fontsize=11)
    ax.set_xticks([])
    ax.set_yticks([])


def animate(problem_name, seed=0, iterations=40):
    problem = PROBLEMS[problem_name]()
    opt = bfs_shortest(problem)
    orig = run_capture(CapturingACO, problem, seed, **dict(BASELINE, iterations=iterations))
    impr = run_capture(CapturingImproved, problem, seed, **dict(FIX_PARAMS, iterations=iterations))
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.4))

    def norm_for(frames):
        vals = np.concatenate([cell_pheromone(f["pher"], problem.grid).ravel() for f in frames])
        vals = vals[np.isfinite(vals) & (vals > 0)]
        hi = np.percentile(vals, 99.5)
        return LogNorm(vmin=max(hi * 1e-3, 1e-6), vmax=hi)

    n1, n2 = norm_for(orig), norm_for(impr)

    def label(frames, i, name):
        c = frames[i]["best_cost"]
        c = "—" if c == float("inf") else int(c)
        return f"{name}\niteration {i + 1}   best = {c}   (optimum {opt})"

    def update(i):
        draw_frame(axes[0], problem, orig[i], label(orig, i, "Original code (baseline)"), n1)
        draw_frame(axes[1], problem, impr[i], label(impr, i, "With proposed fixes"), n2)
        return []

    fig.suptitle(f"{problem_name}: pheromone (colour), ant paths (blue), best path (red)", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    anim = FuncAnimation(fig, update, frames=iterations, interval=300)
    out = os.path.join(FIG, f"anim_{problem_name}.gif")
    anim.save(out, writer=PillowWriter(fps=4))
    # also a static "final frame" image for slides / print
    update(iterations - 1)
    fig.savefig(os.path.join(FIG, f"final_{problem_name}.png"), dpi=110)
    plt.close(fig)
    print("wrote", out)


def snapshots(problem_name, seed=0, at=(1, 3, 10, 50)):
    problem = PROBLEMS[problem_name]()
    frames = run_capture(CapturingACO, problem, seed, **BASELINE)
    vals = np.concatenate([cell_pheromone(f["pher"], problem.grid).ravel() for f in frames])
    vals = vals[np.isfinite(vals) & (vals > 0)]
    norm = LogNorm(vmin=np.percentile(vals, 99.5) * 1e-3, vmax=np.percentile(vals, 99.5))
    fig, axes = plt.subplots(1, len(at), figsize=(4 * len(at), 4.4))
    for ax, i in zip(axes, at):
        c = frames[i - 1]["best_cost"]
        draw_frame(ax, problem, frames[i - 1], f"iteration {i}  best={'—' if c == float('inf') else int(c)}", norm)
    fig.suptitle(f"Original code on {problem_name} (optimum {bfs_shortest(problem)}): the colony locks in early",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    fig.savefig(os.path.join(FIG, f"snapshots_{problem_name}.png"), dpi=110)
    plt.close(fig)


def parameter_grid(param, values, problem_name="u_trap_20x20", seed=0):
    """Final pheromone + best path of the ORIGINAL code for several values of one parameter."""
    problem = PROBLEMS[problem_name]()
    opt = bfs_shortest(problem)
    runs = []
    for v in values:
        params = dict(BASELINE)
        params[param] = v
        if param in ("ants", "iterations"):
            params[param] = int(v)
        frames = run_capture(CapturingACO, problem, seed, **params)
        runs.append((v, frames[-1]))
    fig, axes = plt.subplots(1, len(values), figsize=(3.6 * len(values), 4.1))
    for ax, (v, fr) in zip(axes, runs):
        vals = cell_pheromone(fr["pher"], problem.grid)
        vals = vals[np.isfinite(vals) & (vals > 0)]
        hi = np.percentile(vals, 99.5) if len(vals) else 1
        c = fr["best_cost"]
        cost = "no path" if c == float("inf") else f"{int(c)} (+{100 * (c - opt) / opt:.0f}%)"
        draw_frame(ax, problem, fr, f"{param} = {v}\nbest = {cost}", LogNorm(vmin=hi * 1e-3, vmax=hi))
    fig.suptitle(f"Original code on {problem_name} (optimum {opt}), seed {seed}: effect of {param}", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    fig.savefig(os.path.join(FIG, f"params_{param}.png"), dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    for name in ("u_trap_20x20", "wall_gap_15x15", "random_20x20"):
        animate(name)
    snapshots("wall_gap_15x15")
    parameter_grid("alpha", [0.0, 0.5, 1.0, 3.0])
    parameter_grid("beta", [0.0, 1.0, 2.0, 5.0])
    parameter_grid("evaporation_rate", [0.1, 0.5, 0.9])
    parameter_grid("ants", [5, 10, 40])
    print("done")
