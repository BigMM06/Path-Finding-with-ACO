import Problem


class Ant:
    def __init__(self, problem: Problem.Problem):
        self.problem = problem
        self.position = self.problem.start
        self.move_cost = 0
        self.visited = [self.problem.start]  # current path, start first
        self.path = []  # moves along the current path
        self.on_path = {self.problem.start}  # same cells as `visited`, O(1) lookup
        self.dead = set()  # dead ends this ant has backed out of

    def can_enter(self, coordinate: tuple) -> bool:
        return coordinate not in self.on_path and coordinate not in self.dead

    def move(self, move: tuple) -> bool:
        if move not in Problem.VALID_MOVES:
            return False
        coordinate = (self.position[0] + move[0], self.position[1] + move[1])
        if coordinate in self.problem.valid_neighbors(self.position):
            self.position = coordinate
            self.path.append(move)
            self.move_cost += 1
            self.visited.append(self.position)
            self.on_path.add(self.position)
            return True
        else:
            return False

    def step_back(self) -> bool:
        """Leave a dead end: mark the current cell dead and return to the previous one.

        Returns False when the ant is back at the start with nowhere to go,
        i.e. the destination is unreachable.
        """
        if len(self.visited) <= 1:
            return False
        self.dead.add(self.position)
        self.on_path.discard(self.position)
        self.visited.pop()
        self.path.pop()
        self.move_cost -= 1
        self.position = self.visited[-1]
        return True

    def get_current_position(self) -> tuple:
        return self.position

    def reached_dest(self) -> bool:
        return self.position == self.problem.dest
