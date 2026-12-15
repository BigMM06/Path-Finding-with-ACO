"""Original ACO vs. tuned parameters vs. the proposed fixes (with an ablation).

    python experiments/compare_versions.py
Writes experiments/results/versions.csv and prints a summary table.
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
from improved_aco import ImprovedACO  # noqa: E402
from problems import PROBLEMS, bfs_shortest  # noqa: E402
from run_experiments import BASELINE, RecordingACO  # noqa: E402

FIX_PARAMS = dict(iterations=50, ants=10, alpha=1.0, beta=2.0, evaporation_rate=0.1, Q=1.0)
VERSIONS = {
    "original": (RecordingACO, BASELINE, {}),
    "original_tuned": (RecordingACO, dict(iterations=50, ants=40, alpha=0.5, beta=3.0, evaporation_rate=0.1, Q=10.0), {}),
    "no_fixes": (ImprovedACO, FIX_PARAMS, dict(backtrack=False, mmas=False)),
    "backtracking_only": (ImprovedACO, FIX_PARAMS, dict(backtrack=True, mmas=False)),
    "mmas_only": (ImprovedACO, FIX_PARAMS, dict(backtrack=False, mmas=True)),
    "improved": (ImprovedACO, FIX_PARAMS, dict(backtrack=True, mmas=True)),
}


def run(job):
    version, name, seed = job
    cls, params, extra = VERSIONS[version]
    p = PROBLEMS[name]()
    opt = bfs_shortest(p)
    np.random.seed(seed)
    aco = cls(p, **params, **extra)
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        _, _, cost = aco.run()
    found = cost != float("inf")
    succ = sum(h[0] for h in aco.iter_stats) / (params["ants"] * params["iterations"])
    return dict(version=version, problem=name, seed=seed, optimum=opt, found=int(found),
                cost=cost if found else "", gap_pct=round(100 * (cost - opt) / opt, 2) if found else "",
                optimal=int(found and cost == opt), ant_success_pct=round(100 * succ, 2),
                seconds=round(time.perf_counter() - t0, 2),
                best_curve=" ".join("" if h[1] == float("inf") else str(int(h[1])) for h in aco.iter_stats))


if __name__ == "__main__":
    jobs = [(v, p, s) for v in VERSIONS for p in PROBLEMS for s in range(10)]
    with Pool() as pool:
        rows = pool.map(run, jobs, chunksize=1)
    out = os.path.join(HERE, "results", "versions.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("problem | version | found% | optimal% | mean gap% | ant success% | median s")
    for p in PROBLEMS:
        for v in VERSIONS:
            sel = [r for r in rows if r["problem"] == p and r["version"] == v]
            gaps = [r["gap_pct"] for r in sel if r["found"]]
            print(f"{p} | {v} | {100 * np.mean([r['found'] for r in sel]):.0f} | "
                  f"{100 * np.mean([r['optimal'] for r in sel]):.0f} | "
                  f"{np.mean(gaps) if gaps else float('nan'):.1f} | "
                  f"{np.mean([r['ant_success_pct'] for r in sel]):.1f} | "
                  f"{np.median([r['seconds'] for r in sel]):.1f}")
