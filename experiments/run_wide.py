"""Wide-range parameter study on the two hardest problems (u_trap_20x20, random_30x30).

One parameter at a time around the Main.py values (iterations=50, ants=10, alpha=1,
beta=2, rho=0.5, Q=100), 10 seeds each. Uses FastACO (identical results to ACO.py,
see check_fast_aco.py). Writes results/wide.csv.

    python experiments/run_wide.py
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
sys.path.insert(0, HERE)
from fast_aco import FastACO  # noqa: E402
from problems import PROBLEMS, bfs_shortest  # noqa: E402

PROBS = ["u_trap_20x20", "random_30x30"]
BASE = dict(iterations=50, ants=10, alpha=1.0, beta=2.0, evaporation_rate=0.5, Q=100.0)
SWEEPS = {
    "alpha": [0, 0.25, 0.5, 1, 2, 3, 5, 10],
    "beta": [0, 1, 2, 3, 5, 7, 10, 15],
    "evaporation_rate": [0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.99],
    "Q": [0.01, 0.1, 1, 10, 100, 1000, 10000],
    "ants": [5, 10, 20, 50, 100, 200, 500, 1000],
    "iterations": [10, 25, 50, 100, 200, 500],
}
SEEDS = 10
OUT = os.path.join(HERE, "results", "wide.csv")


def one(job):
    prob, sweep, value, seed = job
    p = dict(BASE)
    p[sweep] = value
    p["ants"], p["iterations"] = int(p["ants"]), int(p["iterations"])
    problem = PROBLEMS[prob]()
    opt = bfs_shortest(problem)
    np.random.seed(seed)
    aco = FastACO(problem, **p)
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        _, _, cost = aco.run()
    found = cost != float("inf")
    succ = sum(s for s, _ in aco.iter_stats) / (p["ants"] * p["iterations"])
    return {"problem": prob, "sweep": sweep, "value": value, "seed": seed, **p, "optimum": opt,
            "found": int(found), "best_cost": cost if found else "",
            "gap_pct": round(100 * (cost - opt) / opt, 2) if found else "",
            "optimal": int(found and cost == opt), "ant_success_pct": round(100 * succ, 2),
            "seconds": round(time.perf_counter() - t0, 2)}


def main():
    jobs = [(pr, sw, v, s) for pr in PROBS for sw, vs in SWEEPS.items() for v in vs for s in range(SEEDS)]
    cost = lambda j: (j[2] if j[1] == "ants" else 10) * (j[2] if j[1] == "iterations" else 50)
    jobs.sort(key=cost, reverse=True)  # longest first
    print(len(jobs), "runs", flush=True)
    rows, t0 = [], time.time()
    with Pool() as pool:
        for i, r in enumerate(pool.imap_unordered(one, jobs), 1):
            rows.append(r)
            if i % 50 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    rows.sort(key=lambda r: (r["problem"], r["sweep"], float(r["value"]), r["seed"]))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
