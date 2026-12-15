"""A proposed fix of the project's ACO, used only to measure what the fixes buy.

Changes compared with ACO.py (everything else - pheromone layout, the
probability rule tau^alpha * eta^beta, the Manhattan heuristic - is reused):

1. Backtracking (fixes BUG-3): a stuck ant marks the cell as dead and steps
   back instead of being discarded. The returned path is still simple.
2. MAX-MIN pheromone bounds (fixes BUG-2): after every update pheromones are
   clipped to [tau_min, tau_max], so nothing underflows to 0 and nothing
   dominates forever.
3. Only the iteration-best ant deposits pheromone (MAX-MIN Ant System), which
   stops long first-found paths from locking the colony in (stagnation).
4. Visited cells are kept in a set (O(1) membership instead of O(n)).
5. No per-step history copies (BUG-4).
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import ACO  # noqa: E402
import Problem  # noqa: E402


class ImprovedACO(ACO.ACO):
    def __init__(self, *args, min_ratio=0.01, backtrack=True, mmas=True, **kwargs):
        super().__init__(*args, **kwargs)
        self.backtrack = backtrack  # fix 1 on/off (for the ablation study)
        self.mmas = mmas  # fixes 2+3 on/off
        self.min_ratio = min_ratio
        self.wall_mask = self.pheromones == 0  # directions that hit a wall stay 0
        self.free_cells = int((self.problem.grid == 0).sum())
        self.iter_stats = []

    def save_step(self, *args, **kwargs):
        pass

    def on_iteration(self, walks):
        """Hook called after each pheromone update (used by the animations)."""

    def _walk(self):
        start, dest = self.problem.start, self.problem.dest
        stack, moves = [start], []
        on_path, dead = {start}, set()
        max_steps = 4 * self.free_cells
        for _ in range(max_steps):
            pos = stack[-1]
            if pos == dest:
                return stack, moves
            cand, weights = [], []
            for nb in self.problem.valid_neighbors(pos):
                if nb in on_path or nb in dead:
                    continue
                move = (nb[0] - pos[0], nb[1] - pos[1])
                idx = Problem.VALID_MOVES.index(move)
                tau = self.pheromones[pos[0]][pos[1]][idx] ** self.alpha
                eta = (1 / (self.problem.manhattan_distance(nb) + 1)) ** self.beta
                cand.append((nb, move))
                weights.append(tau * eta)
            if not cand:  # dead end: step back
                if not self.backtrack:
                    return None, None
                dead.add(pos)
                on_path.discard(pos)
                stack.pop()
                if not stack:
                    return None, None
                moves.pop()
                continue
            w = np.array(weights)
            k = np.random.choice(len(cand), p=w / w.sum())
            nb, move = cand[k]
            stack.append(nb)
            moves.append(move)
            on_path.add(nb)
        return None, None

    def run(self):
        if self.problem.start == self.problem.dest:
            return [self.problem.start], [], 0
        for _ in range(self.iterations):
            it_best = None
            successes = 0
            all_walks = []
            for _ in range(self.ants):
                path, moves = self._walk()
                if path is None:
                    continue
                successes += 1
                all_walks.append((path, moves))
                cost = len(moves)
                if it_best is None or cost < len(it_best[1]):
                    it_best = (path, moves)
                if cost < self.best_cost:
                    self.best_cost = cost
                    self.best_path = list(path)
                    self.best_moveset = list(moves)
            self.pheromones *= 1 - self.evaporation
            depositors = ([it_best] if it_best is not None else []) if self.mmas else all_walks
            for path, moves in depositors:
                for cell, m in zip(path, moves):
                    self.pheromones[cell[0]][cell[1]][Problem.VALID_MOVES.index(m)] += self.Q / len(moves)
            if self.mmas and self.best_cost < float("inf"):
                tau_max = self.Q / (self.evaporation * self.best_cost)
                np.clip(self.pheromones, tau_max * self.min_ratio, tau_max, out=self.pheromones)
                self.pheromones[self.wall_mask] = 0
            self.iter_stats.append((successes, self.best_cost))
            self.on_iteration(all_walks)
        return self.best_path, self.best_moveset, self.best_cost
