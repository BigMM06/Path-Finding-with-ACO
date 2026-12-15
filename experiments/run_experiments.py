"""Hyperparameter study for the ACO path finder.

Runs the project's own ACO class (unmodified) on every benchmark problem,
varying one hyperparameter at a time around a baseline, with several random
seeds each. Results go to experiments/results/runs.csv.

    python experiments/run_experiments.py            # full study
    python experiments/run_experiments.py --quick    # smoke test
"""

import argparse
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
import ACO  # noqa: E402
from problems import PROBLEMS, bfs_shortest  # noqa: E402

BASELINE = dict(iterations=50, ants=10, alpha=1.0, beta=2.0, evaporation_rate=0.5, Q=100.0)  # Main.py values

SWEEPS = {
    "alpha": [0.0, 0.5, 1.0, 2.0, 3.0, 5.0],
    "beta": [0.0, 1.0, 2.0, 3.0, 5.0],
    "evaporation_rate": [0.1, 0.3, 0.5, 0.7, 0.9],
    "Q": [1.0, 10.0, 100.0, 1000.0],
    "ants": [5, 10, 20, 40],
    "iterations": [10, 25, 50, 100],
}


class RecordingACO(ACO.ACO):
    """Same algorithm; only records what happens each iteration.

    The per-step history (a full pheromone copy after every move) is skipped
    because it is only needed by the visualization and costs hundreds of MB.
    """

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.iter_stats = []  # (successful_ants, best_cost_so_far)

    def save_step(self, *a, **kw):
        pass

    def update_pheromone(self, paths, moves, distances):
        self.iter_stats.append((len(paths), self.best_cost))
        super().update_pheromone(paths, moves, distances)


def one_run(job):
    problem_name, sweep, value, seed = job
    params = dict(BASELINE)
    if sweep != "baseline":
        params[sweep] = value
    params["iterations"] = int(params["iterations"])
    params["ants"] = int(params["ants"])
    problem = PROBLEMS[problem_name]()
    optimum = bfs_shortest(problem)
    np.random.seed(seed)
    aco = RecordingACO(problem, **params)
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        _, _, cost = aco.run()
    elapsed = time.perf_counter() - t0
    found = cost != float("inf")
    succ = sum(h[0] for h in aco.iter_stats)
    total_ants = params["ants"] * params["iterations"]
    conv = next((i + 1 for i, h in enumerate(aco.iter_stats) if h[1] == optimum), "")
    return {
        "problem": problem_name, "sweep": sweep, "value": value, "seed": seed,
        **params, "optimum": optimum, "found": int(found),
        "best_cost": cost if found else "", "gap_pct": round(100 * (cost - optimum) / optimum, 2) if found else "",
        "optimal": int(found and cost == optimum), "ant_success_pct": round(100 * succ / total_ants, 2),
        "iter_to_optimum": conv, "seconds": round(elapsed, 3),
        "best_curve": " ".join("" if h[1] == float("inf") else str(int(h[1])) for h in aco.iter_stats),
    }


def build_jobs(seeds, problems):
    jobs = []
    for p in problems:
        for s in range(seeds):
            for sweep, values in SWEEPS.items():
                for v in values:
                    jobs.append((p, sweep, v, s))
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "runs.csv"))
    args = ap.parse_args()
    problems = list(PROBLEMS)
    seeds = 2 if args.quick else args.seeds
    if args.quick:
        problems = problems[:2]
    jobs = build_jobs(seeds, problems)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    print(f"{len(jobs)} runs on {os.cpu_count()} cores", flush=True)
    t0 = time.time()
    rows = []
    with Pool() as pool:
        for i, r in enumerate(pool.imap_unordered(one_run, jobs, chunksize=2), 1):
            rows.append(r)
            if i % 100 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)}  {time.time() - t0:.0f}s", flush=True)
    rows.sort(key=lambda r: (r["problem"], r["sweep"], float(r["value"]), r["seed"]))
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
