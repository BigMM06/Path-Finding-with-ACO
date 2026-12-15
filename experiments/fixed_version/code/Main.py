import ACO
import Problem
from visualization import show_visualization

# Hyperparameters (chosen from experiments/REPORT.md)
ITERATIONS = 50
ANTS = 10
ALPHA = 1.0
BETA = 2.0
EVAPORATION_RATE = 0.1
Q = 1.0


def read_int(prompt, minimum=None):
    while True:
        try:
            value = int(input(prompt))
            if minimum is None or value >= minimum:
                return value
        except ValueError:
            pass
        print("Please enter a valid number.")


def read_point(prompt, rows, columns):
    while True:
        text = input(prompt).replace(",", " ").split()
        try:
            point = tuple(int(x) for x in text)
            if len(point) == 2 and 0 <= point[0] < rows and 0 <= point[1] < columns:
                return point
        except ValueError:
            pass
        print(f"Enter row and column, e.g. '2 3' (0..{rows - 1}, 0..{columns - 1}).")


row = read_int("Enter row count: ", 1)
column = read_int("Enter column count: ", 1)
start = read_point("Enter start coordination: ", row, column)
dest = read_point("Enter destination coordination: ", row, column)
problem = Problem.Problem(row, column, start, dest)

blocks_count = read_int("How many blocks you want to create? ", 0)
blocks_list = [
    read_point(f"Enter block {block} coordination: ", row, column)
    for block in range(blocks_count)
]
problem.set_blocks(blocks_list)

algorithm = ACO.ACO(problem, ITERATIONS, ANTS, ALPHA, BETA, EVAPORATION_RATE, Q)
best_path, best_moveset, best_cost = algorithm.run()

if best_path is None:
    print("No path found!")
else:
    print("Best path:", best_path)
    print("Best moves:", best_moveset)
    print("Best cost:", best_cost)

show_visualization(problem, algorithm.history)
