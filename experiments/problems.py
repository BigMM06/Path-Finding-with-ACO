"""Benchmark grids for the ACO experiments.

Every problem is fixed (deterministic) so results are comparable, and comes
with its exact optimum computed by BFS.
"""

import os
import sys
from collections import deque

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import Problem  # noqa: E402


def bfs_shortest(problem):
    q = deque([(problem.start, 0)])
    seen = {problem.start}
    while q:
        pos, d = q.popleft()
        if pos == problem.dest:
            return d
        for n in problem.valid_neighbors(pos):
            if n not in seen:
                seen.add(n)
                q.append((n, d + 1))
    return None


def _make(rows, cols, start, dest, blocks):
    p = Problem.Problem(rows, cols, start, dest)
    p.set_blocks(blocks)
    return p


def open_grid():
    return _make(10, 10, (0, 0), (9, 9), [])


def wall_gap():
    # Horizontal wall with one gap on the far side: the greedy direction is wrong.
    return _make(15, 15, (0, 0), (14, 0), [(7, c) for c in range(15) if c != 13])


def u_trap():
    # A U-shaped cup opening towards the start: the Manhattan heuristic pulls
    # ants straight into it.
    blocks = [(10, c) for c in range(4, 16)]  # bottom of the U (between start and dest)
    blocks += [(r, 4) for r in range(3, 11)] + [(r, 15) for r in range(3, 11)]
    return _make(20, 20, (2, 9), (18, 9), blocks)


def random_obstacles(size=20, density=0.25, seed=7):
    rng = np.random.default_rng(seed)
    while True:
        blocks = [(r, c) for r in range(size) for c in range(size) if rng.random() < density]
        p = _make(size, size, (0, 0), (size - 1, size - 1), blocks)
        if bfs_shortest(p) is not None:
            return p


def maze(size=15, seed=3):
    # Perfect maze carved by randomized DFS on odd cells; many dead ends.
    rng = np.random.default_rng(seed)
    grid = np.ones((size, size), int)
    stack = [(0, 0)]
    grid[0][0] = 0
    while stack:
        r, c = stack[-1]
        nbrs = [(r + dr, c + dc, r + dr // 2, c + dc // 2)
                for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
                if 0 <= r + dr < size and 0 <= c + dc < size and grid[r + dr][c + dc] == 1]
        if not nbrs:
            stack.pop()
            continue
        nr, nc, wr, wc = nbrs[rng.integers(len(nbrs))]
        grid[wr][wc] = grid[nr][nc] = 0
        stack.append((nr, nc))
    blocks = [(r, c) for r in range(size) for c in range(size) if grid[r][c] == 1]
    return _make(size, size, (0, 0), (size - 1, size - 1), blocks)


def large_random():
    return random_obstacles(size=30, density=0.2, seed=11)


PROBLEMS = {
    "open_10x10": open_grid,
    "wall_gap_15x15": wall_gap,
    "u_trap_20x20": u_trap,
    "random_20x20": random_obstacles,
    "maze_15x15": maze,
    "random_30x30": large_random,
}


if __name__ == "__main__":
    for name, fn in PROBLEMS.items():
        p = fn()
        print(f"{name:16s} free={int((p.grid == 0).sum()):4d} optimum={bfs_shortest(p)}")
