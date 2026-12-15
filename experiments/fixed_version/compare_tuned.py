"""Baseline vs. a tuned configuration chosen from the one-at-a-time sweeps.

    python experiments/compare_tuned.py
"""

import contextlib
import csv
import io
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
sys.path.insert(0, HERE)
from problems import PROBLEMS, bfs_shortest  # noqa: E402
from run_experiments import BASELINE, RecordingACO  # noqa: E402

CONFIGS = {
    "baseline": BASELINE,
    "tuned": dict(iterations=50, ants=40, alpha=0.5, beta=3.0, evaporation_rate=0.1, Q=10.0),
}


def run(job):
    cfg, name, seed = job
    p = PROBLEMS[name]()
    opt = bfs_shortest(p)
    np.random.seed(seed)
    aco = RecordingACO(p, **CONFIGS[cfg])
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        _, _, cost = aco.run()
    found = cost != float("inf")
    succ = sum(h[0] for h in aco.iter_stats) / (CONFIGS[cfg]["ants"] * CONFIGS[cfg]["iterations"])
    return dict(config=cfg, problem=name, seed=seed, optimum=opt, found=int(found),
                cost=cost if found else "", gap_pct=round(100 * (cost - opt) / opt, 2) if found else "",
                optimal=int(found and cost == opt), ant_success_pct=round(100 * succ, 2),
                seconds=round(time.perf_counter() - t0, 2))


if __name__ == "__main__":
    jobs = [(c, p, s) for c in CONFIGS for p in PROBLEMS for s in range(10)]
    with Pool() as pool:
        rows = pool.map(run, jobs, chunksize=1)
    out = os.path.join(HERE, "results", "tuned_vs_baseline.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("problem | config | found% | optimal% | mean gap% | ant success% | s")
    for p in PROBLEMS:
        for c in CONFIGS:
            sel = [r for r in rows if r["problem"] == p and r["config"] == c]
            gaps = [r["gap_pct"] for r in sel if r["found"]]
            print(f"{p} | {c} | {100 * np.mean([r['found'] for r in sel]):.0f} | "
                  f"{100 * np.mean([r['optimal'] for r in sel]):.0f} | "
                  f"{np.mean(gaps) if gaps else float('nan'):.1f} | "
                  f"{np.mean([r['ant_success_pct'] for r in sel]):.1f} | "
                  f"{np.mean([r['seconds'] for r in sel]):.1f}")
