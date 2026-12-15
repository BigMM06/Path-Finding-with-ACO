"""Experiment helper: the project's ACO with the same update_pheromone, computed faster.

ACO.update_pheromone (main, b17b581) re-checks the whole grid after EVERY deposit step:

    for each successful path, for each step:
        deposit Q / L
        for every cell and move: if grid[v + dr][v + dc] == 0 and tau <= 0: tau = 0.01
        (v = grid[row][column], i.e. 0 or 1 - the cell VALUE, as in the project code)

The floor condition only looks at values <= 0, and deposits only add, so after the
first check nothing new can qualify. The result is therefore identical to:
deposit the first step, apply the floor once (vectorised, same wrong-coordinate rule,
same Python negative indexing), then deposit the remaining steps. check_fast_aco.py
compares both versions run for run.

The per-step history (a full pheromone copy after every move) is also skipped:
it is only used by visualization.py.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import ACO  # noqa: E402
import Problem  # noqa: E402


class FastACO(ACO.ACO):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        g = self.problem.grid
        mask = np.zeros(self.pheromones.shape, bool)
        for r in range(self.problem.row):
            for c in range(self.problem.column):
                v = g[r][c]
                for m, (dr, dc) in enumerate(Problem.VALID_MOVES):
                    mask[r, c, m] = g[v + dr][v + dc] == 0  # same (wrong) neighbour as ACO.py
        self.floor_mask = mask
        self.iter_stats = []  # (successful ants, best cost so far) per iteration

    def save_step(self, *a, **kw):
        pass

    def update_pheromone(self, paths, moves, distances):
        self.iter_stats.append((len(paths), self.best_cost))
        self.pheromones *= 1 - self.evaporation
        first = True
        for path, moveset, distance in zip(paths, moves, distances):
            for i in range(len(path) - 1):
                index = Problem.VALID_MOVES.index(moveset[i])
                self.pheromones[path[i][0]][path[i][1]][index] += self.Q / distance
                if first:
                    sel = self.floor_mask & (self.pheromones <= 0)
                    self.pheromones[sel] = 0.01
                    first = False
