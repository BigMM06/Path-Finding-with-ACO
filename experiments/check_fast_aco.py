"""Check that FastACO gives exactly the same runs as the project's ACO.py (same seeds)."""
import contextlib
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
import ACO  # noqa: E402
from fast_aco import FastACO  # noqa: E402
from problems import PROBLEMS  # noqa: E402

cases = [("open_10x10", dict(evaporation_rate=0.5)), ("u_trap_20x20", dict(evaporation_rate=0.5)),
         ("wall_gap_15x15", dict(evaporation_rate=0.9)), ("random_20x20", dict(evaporation_rate=0.99, beta=5))]
same = 0
for name, over in cases:
    for seed in range(3):
        params = dict(iterations=15, ants=6, alpha=1, beta=2, evaporation_rate=0.5, Q=100)
        params.update(over)
        out = []
        for cls in (ACO.ACO, FastACO):
            np.random.seed(seed)
            a = cls(PROBLEMS[name](), **params)
            with contextlib.redirect_stdout(io.StringIO()):
                res = a.run()
            out.append((res, a.pheromones.copy()))
        ok = out[0][0] == out[1][0] and np.array_equal(out[0][1], out[1][1])
        same += ok
        print(f"{name:16s} seed {seed}: {'identical' if ok else 'DIFFERENT'}  cost={out[0][0][2]}")
print(f"{same}/{len(cases) * 3} identical")
