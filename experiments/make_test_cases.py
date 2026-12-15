"""Hard test cases for Main.py, with the exact optimum (BFS) and what the project code does.

    python experiments/make_test_cases.py

Writes test_cases/case_XX.txt (input for Main.py, one value per line) and
test_cases/test_cases.txt (all cases with optimum, optimal path and measured results).
Results are measured with FastACO, which gives the same runs as ACO.py (check_fast_aco.py),
using the Main.py parameters: 50 iterations, 10 ants, alpha=1, beta=2, rho=0.5, Q=100.
"""
import contextlib
import io
import os
import sys
import time
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import ACO  # noqa: E402
import Problem  # noqa: E402
from fast_aco import FastACO  # noqa: E402
from problems import PROBLEMS  # noqa: E402

OUT = os.path.join(ROOT, "test_cases")
MAIN = dict(iterations=50, ants=10, alpha=1, beta=2, evaporation_rate=0.5, Q=100)


def bfs(rows, cols, start, dest, walls):
    walls = set(walls)
    prev = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur == dest:
            path = []
            while cur is not None:
                path.append(cur)
                cur = prev[cur]
            return path[::-1]
        for dr, dc in Problem.VALID_MOVES:
            n = (cur[0] + dr, cur[1] + dc)
            if 0 <= n[0] < rows and 0 <= n[1] < cols and n not in walls and n not in prev:
                prev[n] = cur
                q.append(n)
    return None


def from_problem(name):
    p = PROBLEMS[name]()
    walls = [(int(r), int(c)) for r, c in zip(*np.nonzero(p.grid))]
    return p.row, p.column, p.start, p.dest, walls


def small_u():
    # 8x8: a small U open towards the start; the destination is right behind it
    walls = [(5, c) for c in range(1, 7)] + [(r, 1) for r in range(2, 5)] + [(r, 6) for r in range(2, 5)]
    return 8, 8, (1, 3), (7, 3), walls


def comb():
    # 9x11: corridor along row 0, long dead-end teeth going down; start at the bottom left
    rows, cols = 9, 11
    walls = [(r, c) for c in range(cols) if c % 2 == 1 for r in range(1, rows)]
    walls = [w for w in walls if w != (rows - 1, cols - 1)]
    return rows, cols, (rows - 1, 0), (0, cols - 1), walls


def spiral():
    # 15x15: three square rings, each with one gap on alternating sides; destination in the centre
    n = 15
    walls = set()
    for i, o in enumerate((1, 3, 5)):
        a, b = o, n - 1 - o
        ring = ({(a, c) for c in range(a, b + 1)} | {(b, c) for c in range(a, b + 1)}
                | {(r, a) for r in range(a, b + 1)} | {(r, b) for r in range(a, b + 1)})
        ring.discard((a, a + 1) if i % 2 == 0 else (b, b - 1))
        walls |= ring
    return n, n, (0, 0), (7, 7), sorted(walls)


def decoy():
    # 12x20: the destination sits in a box whose only opening faces away from the start
    walls = [(r, 15) for r in range(3, 10)] + [(3, c) for c in range(16, 19)] + [(9, c) for c in range(16, 19)]
    walls += [(r, 8) for r in range(0, 9)]
    return 12, 20, (6, 2), (6, 17), walls


def unreachable():
    # 6x6: the destination is fully enclosed
    walls = [(2, 2), (2, 3), (2, 4), (3, 2), (3, 4), (4, 2), (4, 3), (4, 4)]
    return 6, 6, (0, 0), (3, 3), walls


CASES = [
    ("small_u_8x8", "Small U trap around the start; small enough to check by hand", small_u),
    ("wall_gap_15x15", "Horizontal wall whose only gap is on the far side", lambda: from_problem("wall_gap_15x15")),
    ("u_trap_20x20", "U-shaped cup open towards the start; the Manhattan heuristic pulls ants into it", lambda: from_problem("u_trap_20x20")),
    ("comb_9x11", "Comb with long dead-end teeth; most ants get stuck and are dropped", comb),
    ("spiral_15x15", "Nested rings with gaps on alternating sides; destination in the centre", spiral),
    ("decoy_12x20", "Destination inside a box whose opening faces away from the start", decoy),
    ("maze_15x15", "Perfect maze: exactly one simple path", lambda: from_problem("maze_15x15")),
    ("random_20x20", "25% random obstacles", lambda: from_problem("random_20x20")),
    ("random_30x30", "20% random obstacles; the hardest case", lambda: from_problem("random_30x30")),
    ("unreachable_6x6", "Destination fully enclosed; correct answer: no path", unreachable),
]


def case_text(rows, cols, start, dest, walls):
    walls = [w for w in walls if w != start and w != dest]
    lines = [str(rows), str(cols), f"{start[0]} {start[1]}", f"{dest[0]} {dest[1]}", str(len(walls))]
    lines += [f"{r} {c}" for r, c in walls]
    return "\n".join(lines) + "\n", walls


def grid_picture(rows, cols, start, dest, walls, path):
    w, p = set(walls), set(path or [])
    out = []
    for r in range(rows):
        row = ""
        for c in range(cols):
            ch = "#" if (r, c) in w else "S" if (r, c) == start else "D" if (r, c) == dest else "*" if (r, c) in p else "."
            row += ch
        out.append("    " + row)
    return "\n".join(out)


def stats(rows, cols, start, dest, walls, seeds=10):
    costs, succ = [], []
    for s in range(seeds):
        prob = Problem.Problem(rows, cols, start, dest)
        prob.set_blocks(walls)
        np.random.seed(s)
        a = FastACO(prob, **MAIN)
        with contextlib.redirect_stdout(io.StringIO()):
            _, _, c = a.run()
        costs.append(c)
        succ.append(sum(x for x, _ in a.iter_stats) / (MAIN["ants"] * MAIN["iterations"]) * 100)
    return costs, sum(succ) / len(succ)


def real_time(args):
    """Seconds for one run of the real ACO.py (with its slow pheromone floor)."""
    rows, cols, start, dest, walls = args
    prob = Problem.Problem(rows, cols, start, dest)
    prob.set_blocks(walls)
    np.random.seed(0)
    a = ACO.ACO(prob, **MAIN)
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        a.run()
    return time.perf_counter() - t0


def fmt_time(sec):
    return f"{sec:.0f} s" if sec < 90 else f"{sec / 60:.1f} min"


def main():
    os.makedirs(OUT, exist_ok=True)
    head = [
        "Test cases for Main.py (Path Finding with ACO)",
        "=" * 46,
        "Input format, one value per line (no parentheses):",
        "  row",
        "  column",
        "  start coordination: int1 int2",
        "  dest coordination: int1 int2",
        "  blocks count",
        "  blocks coordination: int1 int2   (one block per line)",
        "",
        "Run one case (each case is also in its own file case_XX.txt):",
        "  PowerShell:  Get-Content test_cases\\case_03.txt | python Main.py",
        "  cmd:         python Main.py < test_cases\\case_03.txt",
        "",
        "Note: the current ACO.py checks the whole grid after every step of every ant (pheromone floor),",
        "so big grids are slow. Each case below says how long one run takes.",
        "",
        "Optimal = exact shortest path length (BFS). ACO results below are from the project code",
        "with the Main.py parameters (50 iterations, 10 ants, alpha=1, beta=2, rho=0.5, Q=100),",
        "10 runs with seeds 0-9. Main.py uses no fixed seed, so each run of Main.py can differ.",
        "Grid picture: S start, D destination, # wall, * one optimal path.",
        "",
    ]
    from multiprocessing import Pool
    built = []
    for name, desc, make in CASES:
        rows, cols, start, dest, walls = make()
        text, walls = case_text(rows, cols, start, dest, walls)
        built.append((name, desc, rows, cols, start, dest, walls, text))
    with Pool() as pool:
        times = pool.map(real_time, [(b[2], b[3], b[4], b[5], b[6]) for b in built])
    body = []
    for i, ((name, desc, rows, cols, start, dest, walls, text), secs) in enumerate(zip(built, times), 1):
        fn = f"case_{i:02d}.txt"
        open(os.path.join(OUT, fn), "w", encoding="utf-8", newline="\n").write(text)
        path = bfs(rows, cols, start, dest, walls)
        opt = len(path) - 1 if path else None
        costs, succ = stats(rows, cols, start, dest, walls)
        found = [c for c in costs if c != float("inf")]
        if opt is None:
            result = f"no path in all {len(costs)} runs (correct)" if not found else "found a path?!"
        else:
            hit = sum(c == opt for c in found)
            rng = f"{min(found)}..{max(found)}" if found else "-"
            mean_gap = (sum(found) / len(found) - opt) / opt * 100 if found else None
            result = (f"path found in {len(found)}/10 runs, optimal in {hit}/10, best length {rng}"
                      + (f", mean {mean_gap:.0f}% longer than optimal" if mean_gap is not None else ""))
        body += [
            "-" * 78,
            f"CASE {i:02d}  {name}   ({fn})",
            f"  {desc}",
            f"  grid {rows} x {cols}, start {start[0]} {start[1]}, dest {dest[0]} {dest[1]}, {len(walls)} blocks",
            f"  OPTIMAL LENGTH: {opt if opt is not None else 'no path (destination unreachable)'}",
        ]
        if path:
            body.append("  OPTIMAL PATH: " + " -> ".join(f"{r} {c}" for r, c in path))
        body += [
            f"  ACO (Main.py settings): {result}; ants reaching the destination {succ:.0f}%",
            f"  one run of Main.py takes about {fmt_time(secs)} on our laptop"
            + ("  -> good for a live demo" if secs < 30 else "  -> too slow for a live demo; show the result from this file"),
            "",
            grid_picture(rows, cols, start, dest, walls, path),
            "",
            "  INPUT:",
        ] + ["    " + l for l in text.strip().split("\n")] + [""]
        print(f"{name:16s} opt={opt} {result}  {secs:.1f}s", flush=True)
    open(os.path.join(OUT, "test_cases.txt"), "w", encoding="utf-8").write("\n".join(head + body) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
