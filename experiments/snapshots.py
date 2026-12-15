"""Final pheromone map + best path of the original ACO for a few parameter
values per problem (used by the animated slides and the live lab).

    python experiments/snapshots.py   ->  results/snapshots/snapshots.json, problems.json
"""
import contextlib, io, json, os, sys
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from problems import PROBLEMS, bfs_shortest  # noqa: E402
from run_experiments import BASELINE, RecordingACO  # noqa: E402

VALUES = {
    "alpha": [0.0, 1.0, 5.0],
    "beta": [0.0, 2.0, 5.0],
    "evaporation_rate": [0.1, 0.5, 0.9],
    "ants": [5, 10, 40],
}
OUT = os.path.join(HERE, "results", "snapshots")


def run(job):
    name, param, value, seed = job
    params = dict(BASELINE)
    params[param] = value
    params["ants"] = int(params["ants"])
    np.random.seed(seed)
    p = PROBLEMS[name]()
    aco = RecordingACO(p, **params)
    with contextlib.redirect_stdout(io.StringIO()):
        path, _, cost = aco.run()
    ph = aco.pheromones.max(axis=2)
    return {
        "problem": name, "param": param, "value": value, "seed": seed,
        "cost": None if cost == float("inf") else int(cost),
        "path": [list(c) for c in path] if path else [],
        "pher": [[float(f"{v:.4g}") for v in row] for row in ph],
        "curve": [None if h[1] == float("inf") else int(h[1]) for h in aco.iter_stats],
        "success": [h[0] for h in aco.iter_stats],
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    probs = {}
    for name, make in PROBLEMS.items():
        p = make()
        probs[name] = {"rows": p.row, "cols": p.column, "start": list(p.start), "dest": list(p.dest),
                       "walls": [[int(r), int(c)] for r, c in zip(*np.nonzero(p.grid))],
                       "optimum": bfs_shortest(p)}
    json.dump(probs, open(os.path.join(OUT, "problems.json"), "w"))
    jobs = [(n, k, v, 0) for n in PROBLEMS for k, vs in VALUES.items() for v in vs]
    with Pool() as pool:
        res = pool.map(run, jobs)
    json.dump(res, open(os.path.join(OUT, "snapshots.json"), "w"))
    for r in res:
        print(r["problem"], r["param"], r["value"], r["cost"])


if __name__ == "__main__":
    main()
