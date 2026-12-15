"""alpha x beta landscape: how alpha and beta work together.

    python experiments/run_landscape.py
Writes experiments/results/landscape.csv (mean gap to optimum per cell).
"""

import csv
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run_experiments import BASELINE, one_run  # noqa: E402,F401
import run_experiments  # noqa: E402

ALPHAS = [0.0, 0.5, 1.0, 2.0, 3.0]
BETAS = [0.0, 1.0, 2.0, 3.0, 5.0]
PROBLEMS = ["wall_gap_15x15", "u_trap_20x20", "random_20x20"]


def job(args):
    problem, a, b, seed = args
    # reuse one_run with a custom two-parameter override
    saved = dict(run_experiments.BASELINE)
    run_experiments.BASELINE.update(alpha=a, beta=b)
    try:
        r = one_run((problem, "baseline", 0, seed))
    finally:
        run_experiments.BASELINE.clear()
        run_experiments.BASELINE.update(saved)
    return dict(problem=problem, alpha=a, beta=b, seed=seed, found=r["found"],
                gap_pct=r["gap_pct"], optimal=r["optimal"])


if __name__ == "__main__":
    jobs = [(p, a, b, s) for p in PROBLEMS for a in ALPHAS for b in BETAS for s in range(10)]
    with Pool() as pool:
        rows = pool.map(job, jobs, chunksize=2)
    out = os.path.join(HERE, "results", "landscape.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for p in PROBLEMS:
        print(p)
        for a in ALPHAS:
            cells = []
            for b in BETAS:
                sel = [r for r in rows if r["problem"] == p and r["alpha"] == a and r["beta"] == b]
                g = [float(r["gap_pct"]) for r in sel if r["found"]]
                cells.append(f"{np.mean(g):5.1f}" if g else "  -  ")
            print(f"  a={a}: " + " ".join(cells))
