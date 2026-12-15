import numpy as np

import Ant
import Problem


class ACO:
    """Ant Colony Optimization for shortest paths on a grid (MAX-MIN Ant System).

    Each iteration:
      1. every ant builds a path from start to destination; a stuck ant marks
         the cell as a dead end and steps back (backtracking);
      2. pheromone evaporates: tau <- (1 - rho) * tau;
      3. only the shortest path of the iteration deposits Q / L;
      4. pheromone is kept between tau_min and tau_max, so it never reaches 0
         and no single path can dominate forever.
    """

    def __init__(
        self,
        problem: Problem.Problem,
        iterations: int,
        ants: int,
        alpha: float,
        beta: float,
        evaporation_rate: float,
        Q: float,
        min_ratio: float = 0.01,
        record_history: bool = True,
        verbose: bool = True,
        seed=None,
    ):
        if not 0 < evaporation_rate < 1:
            raise ValueError("evaporation_rate must be between 0 and 1")
        if iterations <= 0 or ants <= 0:
            raise ValueError("iterations and ants must be positive")

        self.problem = problem
        self.iterations = iterations
        self.ants = ants
        self.alpha = alpha
        self.beta = beta
        self.evaporation = evaporation_rate
        self.Q = Q
        self.min_ratio = min_ratio  # tau_min = min_ratio * tau_max
        self.record_history = record_history
        self.verbose = verbose
        if seed is not None:
            np.random.seed(seed)

        self.best_path = None
        self.best_moveset = None
        self.best_cost = float("inf")

        self.pheromones = np.ones((self.problem.row, self.problem.column, 4), float)

        for row in range(self.problem.row):
            for column in range(self.problem.column):
                if self.problem.grid[row][column] == 0:
                    for move in Problem.VALID_MOVES:
                        coordinate = (row + move[0], column + move[1])
                        if (
                            not self.problem.is_inside(coordinate)
                            or self.problem.grid[coordinate[0]][coordinate[1]] == 1
                        ):
                            index = Problem.VALID_MOVES.index(move)
                            self.pheromones[row][column][index] = 0

        # Directions that hit a wall or the border stay at 0 forever.
        self.wall_mask = self.pheromones == 0

        # A safety limit for one ant's walk (backtracking visits each cell at
        # most twice, so this is never reached on a valid grid).
        self.max_steps = 4 * int((self.problem.grid == 0).sum())

        # Visualization history. Each step only references the pheromone
        # array of its iteration; the array is replaced (never changed in
        # place) when pheromone is updated, so no per-step copies are needed.
        self.history = []

    def _log(self, message):
        if self.verbose:
            print(message)

    def save_step(self, iteration, ant_number, ant, status):
        if not self.record_history:
            return
        self.history.append(
            {
                "iteration": iteration + 1,
                "ant": ant_number + 1,
                "path": ant.visited.copy(),
                "position": ant.position,
                "best_path": (
                    self.best_path.copy() if self.best_path is not None else []
                ),
                "status": status,
                "pheromones": self.pheromones,
            }
        )

    def pheromone_bounds(self, best_length):
        """MAX-MIN bounds. Before any path is known, tau_max is the initial value 1."""
        if best_length == float("inf"):
            tau_max = 1.0
        else:
            tau_max = self.Q / (self.evaporation * best_length)
        return self.min_ratio * tau_max, tau_max

    def update_pheromone(
        self, paths: list[list[tuple]], moves: list[list[tuple]], distances: list[int]
    ):
        # 1) evaporation (a new array: older history steps keep their values)
        pheromones = self.pheromones * (1 - self.evaporation)

        # 2) only the shortest path of this iteration deposits pheromone
        best_length = self.best_cost
        if distances:
            k = int(np.argmin(distances))
            path, move, distance = paths[k], moves[k], distances[k]
            for i in range(len(path) - 1):
                index = Problem.VALID_MOVES.index(move[i])
                pheromones[path[i][0]][path[i][1]][index] += self.Q / distance
            best_length = min(best_length, distance)

        # 3) keep pheromone inside [tau_min, tau_max]; walls stay 0
        tau_min, tau_max = self.pheromone_bounds(best_length)
        np.clip(pheromones, tau_min, tau_max, out=pheromones)
        pheromones[self.wall_mask] = 0
        self.pheromones = pheromones

    def calculate_probability_numerator(
        self, ant: Ant.Ant, coordinate: tuple, move_index: int
    ) -> float:
        tau = (
            self.pheromones[ant.position[0]][ant.position[1]][move_index] ** self.alpha
        )
        eta = (1 / (self.problem.manhattan_distance(coordinate) + 1)) ** self.beta
        return tau * eta

    def build_path(self, iteration, ant_number):
        ant = Ant.Ant(self.problem)
        self.save_step(iteration, ant_number, ant, "Started")

        for _ in range(self.max_steps):
            if ant.reached_dest():
                break

            candidates = [
                coordinate
                for coordinate in self.problem.valid_neighbors(ant.position)
                if ant.can_enter(coordinate)
            ]

            if not candidates:
                # Dead end: step back instead of giving up.
                if not ant.step_back():
                    self.save_step(iteration, ant_number, ant, "No path")
                    return None
                self.save_step(iteration, ant_number, ant, "Backtracked")
                continue

            weights = []
            for coordinate in candidates:
                move = (coordinate[0] - ant.position[0], coordinate[1] - ant.position[1])
                index = Problem.VALID_MOVES.index(move)
                weights.append(self.calculate_probability_numerator(ant, coordinate, index))

            probabilities = np.array(weights)
            probabilities /= probabilities.sum()
            choice = candidates[np.random.choice(len(candidates), p=probabilities)]
            ant.move((choice[0] - ant.position[0], choice[1] - ant.position[1]))
            self.save_step(iteration, ant_number, ant, "Moving")

        return ant if ant.reached_dest() else None

    def run(self):
        if self.problem.start == self.problem.dest:
            return [self.problem.start], [], 0

        for iteration in range(self.iterations):
            self._log(f"Iteration {iteration}")

            all_paths = []
            all_moves = []
            all_distances = []

            for ant_number in range(self.ants):
                ant = self.build_path(iteration, ant_number)
                if ant is None:
                    self._log(f"Ant {ant_number}: destination unreachable")
                    continue

                all_paths.append(ant.visited)
                all_moves.append(ant.path)
                all_distances.append(ant.move_cost)

                if ant.move_cost < self.best_cost:
                    self.best_cost = ant.move_cost
                    self.best_path = ant.visited.copy()
                    self.best_moveset = ant.path.copy()
                    self._log("A better path founded!")

                self.save_step(iteration, ant_number, ant, "Reached destination")

            self.update_pheromone(all_paths, all_moves, all_distances)

            if self.record_history:
                self.history.append(
                    {
                        "iteration": iteration + 1,
                        "ant": None,
                        "path": [],
                        "position": None,
                        "best_path": (
                            self.best_path.copy() if self.best_path is not None else []
                        ),
                        "status": "Pheromones updated",
                        "pheromones": self.pheromones,
                    }
                )

            if not all_distances and self.best_path is None and iteration == 0:
                # Backtracking explores every reachable cell, so if no ant
                # arrived in the first iteration the destination is unreachable.
                break

        return (self.best_path, self.best_moveset, self.best_cost)
