"""Tests for the ACO path finder.

Tests marked xfail reproduce known weaknesses of the current code
(BUG-1 bounds check, BUG-2 pheromone underflow, BUG-3 no backtracking,
BUG-4 history memory). They are expected to fail until those parts change.
BUG-2, BUG-5 and BUG-6 are fixed in this copy (branch fix/pheromone-floor), so their tests are plain tests.
"""

import contextlib
import io
from collections import deque

import numpy as np
import pytest

import ACO
import Ant
import Problem


# ---------------------------------------------------------------- helpers
def make_problem(rows, cols, start, dest, blocks=()):
    p = Problem.Problem(rows, cols, start, dest)
    p.set_blocks(list(blocks))
    return p


def bfs_shortest(problem):
    """Exact shortest path length (4-neighbour, unit cost) or None."""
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


def run_quiet(aco):
    with contextlib.redirect_stdout(io.StringIO()):
        return aco.run()


def is_valid_path(problem, path, moves, cost):
    if path[0] != problem.start or path[-1] != problem.dest:
        return False
    if len(path) != len(moves) + 1 or cost != len(moves):
        return False
    for a, b, m in zip(path, path[1:], moves):
        if (b[0] - a[0], b[1] - a[1]) != m or m not in Problem.VALID_MOVES:
            return False
        if problem.grid[b[0]][b[1]] != 0:
            return False
    return True


# ---------------------------------------------------------------- Problem
class TestProblem:
    def test_rejects_non_positive_dimensions(self):
        with pytest.raises(ValueError):
            Problem.Problem(0, 5, (0, 0), (0, 1))
        with pytest.raises(ValueError):
            Problem.Problem(5, -1, (0, 0), (0, 1))

    def test_rejects_start_fully_outside(self):
        with pytest.raises(ValueError):
            Problem.Problem(5, 5, (9, 9), (0, 0))

    @pytest.mark.xfail(strict=True, reason="BUG-1: 'and' instead of 'or' in the bounds check")
    @pytest.mark.parametrize("start", [(9, 0), (0, 9), (-1, 0), (0, -1)])
    def test_rejects_start_with_one_coordinate_outside(self, start):
        with pytest.raises(ValueError):
            Problem.Problem(5, 5, start, (4, 4))

    @pytest.mark.xfail(strict=True, reason="BUG-1: 'and' instead of 'or' in the bounds check")
    def test_rejects_dest_with_one_coordinate_outside(self):
        with pytest.raises(ValueError):
            Problem.Problem(5, 5, (0, 0), (4, 7))

    def test_blocks_never_cover_start_or_dest(self):
        p = make_problem(3, 3, (0, 0), (2, 2), [(0, 0), (2, 2), (1, 1)])
        assert p.grid[0][0] == 0 and p.grid[2][2] == 0 and p.grid[1][1] == 1

    def test_blocks_outside_grid_are_ignored(self):
        p = make_problem(3, 3, (0, 0), (2, 2), [(5, 5), (-1, 0)])
        assert p.grid.sum() == 0

    def test_valid_neighbors_corner_and_walls(self):
        p = make_problem(3, 3, (0, 0), (2, 2), [(0, 1)])
        assert sorted(p.valid_neighbors((0, 0))) == [(1, 0)]
        assert sorted(p.valid_neighbors((1, 1))) == [(1, 0), (1, 2), (2, 1)]

    def test_valid_neighbors_outside_is_empty(self):
        p = make_problem(3, 3, (0, 0), (2, 2))
        assert p.valid_neighbors((7, 7)) == []

    def test_manhattan_distance(self):
        p = make_problem(5, 5, (0, 0), (4, 3))
        assert p.manhattan_distance((0, 0)) == 7
        assert p.manhattan_distance((4, 3)) == 0


# ---------------------------------------------------------------- Ant
class TestAnt:
    def test_initial_state(self):
        p = make_problem(3, 3, (0, 0), (2, 2))
        a = Ant.Ant(p)
        assert a.position == (0, 0) and a.visited == [(0, 0)] and a.move_cost == 0

    def test_legal_move_updates_everything(self):
        p = make_problem(3, 3, (0, 0), (2, 2))
        a = Ant.Ant(p)
        assert a.move((1, 0)) is True
        assert a.position == (1, 0) and a.path == [(1, 0)] and a.move_cost == 1
        assert a.visited == [(0, 0), (1, 0)]

    def test_moves_into_wall_edge_or_diagonal_are_rejected(self):
        p = make_problem(3, 3, (0, 0), (2, 2), [(1, 0)])
        a = Ant.Ant(p)
        assert a.move((1, 0)) is False  # wall
        assert a.move((-1, 0)) is False  # off grid
        assert a.move((1, 1)) is False  # diagonal
        assert a.position == (0, 0) and a.move_cost == 0

    def test_reached_dest(self):
        p = make_problem(1, 2, (0, 0), (0, 1))
        a = Ant.Ant(p)
        assert not a.reached_dest()
        a.move((0, 1))
        assert a.reached_dest()


# ---------------------------------------------------------------- ACO
def default_aco(problem, **kw):
    params = dict(iterations=30, ants=10, alpha=1, beta=2, evaporation_rate=0.5, Q=100)
    params.update(kw)
    return ACO.ACO(problem, **params)


class TestACO:
    def test_start_equals_dest(self):
        p = make_problem(3, 3, (1, 1), (1, 1))
        assert run_quiet(default_aco(p)) == ([(1, 1)], [], 0)

    def test_pheromone_towards_walls_is_zero(self):
        p = make_problem(3, 3, (0, 0), (2, 2), [(1, 1)])
        aco = default_aco(p)
        # cell (0,1) has the wall below it: move (1,0) is index 1
        assert aco.pheromones[0][1][1] == 0
        assert aco.pheromones[0][1][3] == 1

    def test_update_pheromone_evaporates_and_deposits(self):
        p = make_problem(3, 3, (0, 0), (0, 2))
        aco = default_aco(p, evaporation_rate=0.5, Q=10)
        aco.update_pheromone([[(0, 0), (0, 1), (0, 2)]], [[(0, 1), (0, 1)]], [2])
        # right-move index is 3: 1*0.5 + 10/2
        assert aco.pheromones[0][0][3] == pytest.approx(5.5)
        assert aco.pheromones[0][1][3] == pytest.approx(5.5)
        assert aco.pheromones[0][1][2] == pytest.approx(0.5)  # left move: not on the path

    def test_single_row_grid_runs(self):
        p = make_problem(1, 3, (0, 0), (0, 2))
        path, moves, cost = run_quiet(default_aco(p, iterations=2, ants=2))
        assert path == [(0, 0), (0, 1), (0, 2)] and cost == 2

    def test_floor_restores_zero_pheromone_towards_free_cell(self):
        # wall at (1, 0); the move down from (0, 1) leads to the free cell (1, 1)
        p = make_problem(3, 3, (0, 0), (0, 2), [(1, 0)])
        aco = default_aco(p, evaporation_rate=0.5, Q=10)
        aco.pheromones[0][1][1] = 0.0
        aco.update_pheromone([[(0, 0), (0, 1), (0, 2)]], [[(0, 1), (0, 1)]], [2])
        assert aco.pheromones[0][1][1] > 0

    def test_unreachable_destination_returns_none(self):
        p = make_problem(3, 3, (0, 0), (2, 2), [(1, 0), (1, 1), (1, 2)])
        path, moves, cost = run_quiet(default_aco(p, iterations=3))
        assert path is None and moves is None and cost == float("inf")

    @pytest.mark.parametrize("seed", range(5))
    def test_open_grid_finds_optimal_path(self, seed):
        np.random.seed(seed)
        p = make_problem(8, 8, (0, 0), (7, 7))
        path, moves, cost = run_quiet(default_aco(p))
        assert is_valid_path(p, path, moves, cost)
        assert cost == bfs_shortest(p) == 14

    @pytest.mark.parametrize("seed", range(5))
    def test_wall_with_gap_returns_valid_path(self, seed):
        np.random.seed(seed)
        blocks = [(4, c) for c in range(10) if c != 8]
        p = make_problem(10, 10, (0, 0), (9, 0), blocks)
        path, moves, cost = run_quiet(default_aco(p, iterations=40))
        assert path is not None and is_valid_path(p, path, moves, cost)
        assert cost >= bfs_shortest(p)

    def test_path_never_revisits_a_cell(self):
        np.random.seed(1)
        p = make_problem(10, 10, (0, 0), (9, 9), [(5, c) for c in range(9)])
        path, _, _ = run_quiet(default_aco(p))
        assert len(path) == len(set(path))

    def test_same_seed_is_reproducible(self):
        p = make_problem(8, 8, (0, 0), (7, 7), [(3, c) for c in range(7)])
        np.random.seed(42)
        r1 = run_quiet(default_aco(p))
        np.random.seed(42)
        r2 = run_quiet(default_aco(p))
        assert r1 == r2

    def test_long_runs_keep_pheromone_positive(self):
        # Corridor that ants never use stays at 1*(1-rho)^n; with rho=0.9
        # it hits exactly 0.0 after ~325 iterations.
        p = make_problem(5, 5, (0, 0), (4, 4))
        aco = default_aco(p, evaporation_rate=0.9)
        for _ in range(400):
            aco.update_pheromone([], [], [])
        assert (aco.pheromones[p.grid == 0] > 0).any()

    def test_underflowed_colony_still_finds_path(self):
        np.random.seed(0)
        p = make_problem(5, 5, (0, 0), (4, 4))
        aco = default_aco(p, iterations=5, evaporation_rate=0.9)
        for _ in range(400):  # simulate a long run with no successful ants
            aco.update_pheromone([], [], [])
        path, _, _ = run_quiet(aco)
        assert path is not None

    @pytest.mark.xfail(strict=True, reason="BUG-3: ants are dropped at dead ends")
    def test_dead_end_maze_most_ants_succeed(self):
        # Comb maze: a corridor along row 0 with long dead-end teeth going down.
        rows, cols = 9, 11
        blocks = []
        for c in range(cols):
            for r in range(1, rows):
                if c % 2 == 1:
                    blocks.append((r, c))
        blocks = [b for b in blocks if b != (rows - 1, cols - 1)]
        p = make_problem(rows, cols, (rows - 1, 0), (0, cols - 1), blocks)
        np.random.seed(0)
        aco = default_aco(p, iterations=1, ants=200)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            aco.run()
        failed = out.getvalue().count("looped") + out.getvalue().count("not reached")
        assert failed < 100


# ---------------------------------------------------------------- BFS sanity
def test_bfs_helper():
    p = make_problem(3, 3, (0, 0), (2, 2), [(1, 0), (1, 1)])
    assert bfs_shortest(p) == 4


# ---------------------------------------------------------------- history / visualization
@pytest.mark.xfail(strict=True, reason="BUG-4: history copies the pheromone array every step")
def test_history_memory_stays_small():
    import tracemalloc
    blocks = [(10, c) for c in range(4, 16)] + [(r, 4) for r in range(3, 11)] + [(r, 15) for r in range(3, 11)]
    p = make_problem(20, 20, (2, 9), (18, 9), blocks)
    np.random.seed(0)
    aco = default_aco(p, iterations=5)
    tracemalloc.start()
    run_quiet(aco)
    current, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert current < 20e6  # 5 iterations on 20x20 should need far less than 20 MB


def test_history_records_every_iteration():
    np.random.seed(0)
    p = make_problem(5, 5, (0, 0), (4, 4))
    aco = default_aco(p, iterations=3, ants=2)
    run_quiet(aco)
    updates = [h for h in aco.history if h["status"] == "Pheromones updated"]
    assert [h["iteration"] for h in updates] == [1, 2, 3]
    assert all(h["position"] is None for h in updates)
    starts = [h for h in aco.history if h["status"] == "Started"]
    assert len(starts) == 3 * 2


def test_history_snapshot_is_a_copy():
    np.random.seed(0)
    p = make_problem(5, 5, (0, 0), (4, 4))
    aco = default_aco(p, iterations=2, ants=2)
    run_quiet(aco)
    first = aco.history[0]["pheromones"]
    assert first is not aco.pheromones and np.all(first[p.grid == 0] <= 1)


def test_visualization_renders_without_error(monkeypatch):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import visualization

    shown = []
    monkeypatch.setattr(plt, "show", lambda *a, **k: shown.append(plt.gcf()))
    np.random.seed(0)
    p = make_problem(5, 5, (0, 0), (4, 4), [(2, 2)])
    aco = default_aco(p, iterations=2, ants=2)
    run_quiet(aco)
    visualization.show_visualization(p, aco)
    assert shown, "plt.show was not reached"
    fig = shown[0]
    assert len(fig.axes) >= 3  # grid, pheromone panel and buttons
    plt.close("all")


def test_visualization_empty_history(capsys):
    import visualization
    p = make_problem(3, 3, (0, 0), (2, 2))
    visualization.show_visualization(p, default_aco(p, iterations=1))  # nothing run yet: empty history
    assert "no steps" in capsys.readouterr().out


# ---------------------------------------------------------------- the fixed algorithm
