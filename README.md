<div align="center">

# 🐜 Path Finding with Ant Colony Optimization

**Find the shortest path through an obstacle grid with a colony of virtual ants — then replay every step, every decision and every pheromone update.**

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-required-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-required-11557C)](https://matplotlib.org/)
![Algorithm](https://img.shields.io/badge/Algorithm-Ant%20Colony%20Optimization-E8590C)
![Arak University](https://img.shields.io/badge/Arak%20University-final%20project-2B8A3E)

**English** · [فارسی](README.fa.md)

<br>

<img src="docs/images/visualization.png" alt="The interactive viewer replaying an ACO run on a 15×15 spiral grid" width="860">

<sub>The interactive viewer replaying a run on the 15×15 spiral test case. Blue: the current ant's path · dashed green: best path so far · right panel: pheromone values at the ant's current cell.</sub>

</div>

---

## Table of contents

- [Overview](#overview)
- [Features](#features)
- [How it works](#how-it-works)
- [Getting started](#getting-started)
- [Using the viewer](#using-the-viewer)
- [Configuration](#configuration)
- [Use it as a library](#use-it-as-a-library)
- [Project structure](#project-structure)
- [Test cases](#test-cases)
- [Experiments and results](#experiments-and-results)
- [Known limitations](#known-limitations)
- [Presentation and documents](#presentation-and-documents)
- [Team](#team)
- [References](#references)

## Overview

Given a rectangular grid with blocked cells, a start cell and a destination cell, this program searches for the shortest four-directional path using **Ant Colony Optimization (ACO)** — the classic *Ant System* variant.

Virtual ants walk from the start towards the destination and pick every step at random, biased by two things: the **pheromone** left behind by earlier ants and how **close** the next cell is to the goal. Ants that reach the destination reinforce their route — shorter routes more strongly — while pheromone slowly evaporates, so over a number of iterations the colony settles on a good path.

Every ant step and every pheromone update is recorded, so a finished run can be replayed forward and backward in an interactive Matplotlib viewer. The repository also contains the final-project presentation, a browser-based live lab, ten ready-to-run test cases with exact optimal lengths, and the results of a 1,680-run parameter study.

> [!NOTE]
> On an unweighted grid, plain BFS is faster and always optimal. This project is a study of ACO itself: how its parameters shape the search, where it works well and where it struggles.

## Features

- **Flexible grid world** — any size, any start and destination, any number of blocked cells; four-directional moves with unit cost.
- **Complete Ant System** — probabilistic move rule (pheromone<sup>α</sup> × heuristic<sup>β</sup>), evaporation, `Q / L` reinforcement and a pheromone floor.
- **Disciplined ants** — an ant never re-enters a cell on its own path, and ants that run into a dead end are dropped cleanly.
- **Step-by-step replay viewer** — move through the run ant by ant, jump to just before the best path was found, and open a best-path report.
- **Live pheromone panel** — see the pheromone of all four directions at the ant's current cell.
- **Ten bundled test cases** — traps, comb, spiral, maze, random grids and an unreachable goal, each with a BFS-verified optimum.
- **Documented experiments** — a parameter study of α, β, ρ, Q, ants and iterations measured against the BFS optimum.
- **Presentation kit** — 33-slide deck, in-browser live lab, preparation guide and talk script (in Persian).

## How it works

### The problem

- The world is a `rows × columns` grid; every cell is either free or blocked.
- An ant (and the final path) moves **up, down, left or right**, one cell at a time, never into a blocked cell.
- Every move costs **1**, so the cost of a path is its number of moves.
- The goal is the cheapest path from the **start** cell to the **destination** cell.

Coordinates everywhere in the project are `(row, column)`, zero-based, with `(0, 0)` in the top-left corner.

### One iteration of the colony

```mermaid
flowchart TD
    A([Start]) --> B["Initialise pheromones<br/>τ = 1 (0 for moves into walls)"]
    B --> C{"More iterations?"}
    C -- yes --> D["Every ant builds a path<br/>from start towards destination<br/>(best path so far is tracked)"]
    D --> E["Evaporate: τ ← (1 − ρ) · τ"]
    E --> F["Reinforce: each successful ant<br/>adds Q / L to the moves it used"]
    F --> G["Apply pheromone floor (0.01)"]
    G --> C
    C -- no --> H([Return best path, moves and cost])
```

1. **Construct** — each of the `ants` ants starts at the start cell and repeatedly picks one of its free, unvisited neighbours until it reaches the destination. An ant that runs out of options is dropped.
2. **Evaporate** — all pheromone is multiplied by `1 − ρ`.
3. **Reinforce** — every ant that reached the destination adds `Q / L` to each move on its path (`L` is the length of that path), so shorter paths receive more.

After the last iteration, the shortest path seen during the whole run is returned.

### Formulas

**Choosing the next cell** — the probability that an ant moves to neighbour *j*:

$$
P(j)=\frac{\tau_j^{\,\alpha}\cdot\eta_j^{\,\beta}}{\sum_{k\in N}\tau_k^{\,\alpha}\cdot\eta_k^{\,\beta}},
\qquad
\eta_j=\frac{1}{\operatorname{manhattan}(j,\text{dest})+1}
$$

**Updating pheromone** — once per iteration, after all ants have finished:

$$
\tau \leftarrow (1-\rho)\,\tau+\sum_{k}\frac{Q}{L_k}
$$

| Symbol | Meaning |
| :-- | :-- |
| `N` | free neighbours the ant has **not** visited yet (visited cells get probability 0) |
| `τⱼ` | pheromone on the move from the current cell to neighbour `j` |
| `ηⱼ` | heuristic: closeness to the destination (the `+1` avoids dividing by zero when `j` *is* the destination) |
| `α`, `β` | weights of pheromone and heuristic |
| `ρ` | evaporation rate |
| `Q` | pheromone deposit constant |
| `Lₖ` | path length of ant `k` — the sum covers ants that reached the destination and used this move |

*Example:* with `α = 1`, `β = 2` and equal pheromone, a neighbour 5 steps from the goal and two neighbours 7 steps away get probabilities 0.47, 0.26 and 0.26.

### Implementation details

- **Pheromone lives on moves, not on cells.** It is stored in an array of shape `(rows, columns, 4)` indexed as `pheromones[row][column][direction]`, with directions ordered Up, Down, Left, Right (the order of `Problem.VALID_MOVES`). Every value starts at `1`; moves that lead into a wall are set to `0` and never change.
- **No revisits.** An ant gives probability `0` to every cell already on its path. If it has no free neighbour (`No valid moves`) or every free neighbour was already visited (`Loop detected`), it is abandoned and deposits nothing.
- **All successful ants deposit pheromone** (plain Ant System, no elitism).
- **Pheromone floor.** After each update, every open move below `0.01` is raised to `0.01`, so no route is ever forgotten completely.
- **Result.** `run()` returns `(best_path, best_moves, best_cost)`. If no ant ever reached the destination it returns `(None, None, inf)`.

## Getting started

### Requirements

- Python **3.9 or newer**
- [NumPy](https://numpy.org/) and [Matplotlib](https://matplotlib.org/)
- A desktop session for the viewer window (any Matplotlib GUI backend). On a headless machine set `MPLBACKEND=Agg` to run the algorithm without the window.

### Install

```bash
git clone https://github.com/BigMM06/Path-Finding-with-ACO.git
cd Path-Finding-with-ACO

python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# macOS / Linux:         source .venv/bin/activate

pip install numpy matplotlib
```

### Run

Start the program from the repository root (the modules import each other by file name):

```bash
python Main.py
```

You are asked for the grid, the start and destination cells, and the blocked cells. Coordinates are typed as `row column` separated by a space.

<details>
<summary><b>Example session</b> (5×5 grid, three blocked cells)</summary>

```text
Enter row count: 5
Enter column count: 5
Enter start coordination: 0 0
Enter destination coordination: 4 4
How many blocks you want to create? 3
Enter block 0 coordination: 1 1
Enter block 1 coordination: 2 2
Enter block 2 coordination: 3 3
Iteration 0
A better path founded!
Ant 99 looped!
...
Iteration 9
Best path: [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (3, 2), (4, 2), (4, 3), (4, 4)]
Best moves: [(1, 0), (1, 0), (0, 1), (1, 0), (0, 1), (1, 0), (0, 1), (0, 1)]
Best cost: 8
```

Several shortest paths exist here, so your path may differ. When the search finishes, the replay viewer opens.

</details>

### Run a bundled test case

Each case in `Presentation/6-تست‌کیس‌ها/` is a ready-made input file, so there is nothing to type:

```bash
# macOS / Linux / Git Bash
python Main.py < Presentation/6-*/case_04.txt

# Windows PowerShell
Get-Content Presentation\6-*\case_04.txt | python Main.py
```

The `6-*` wildcard matches the Persian folder name, so you do not have to type it. The input format is:

```text
8        rows
8        columns
1 3      start (row column)
7 3      destination (row column)
12       number of blocked cells
5 1      blocked cell (row column) — one per line
...
```

## Using the viewer

After the search, a Matplotlib window replays the whole run, one recorded step at a time.

| Element | Meaning |
| :-- | :-- |
| Lime circle | Start cell |
| Red circle | Destination cell |
| Black cells | Blocked cells |
| Blue line | Path of the ant currently being replayed |
| Dashed green line | Best path found so far |
| Ant drawing | The cell the ant is currently on |
| Right panel | Pheromone values (Up / Down / Left / Right) of the ant's current cell |
| Title bar | Iteration, ant number, step counter and status |

**Status values:** `Started`, `Moving`, `No valid moves` (boxed in by walls), `Loop detected` (every free neighbour already visited), `Reached destination`, `Pheromones updated` (end of an iteration).

**Buttons**

| Button | Action |
| :-- | :-- |
| **Previous** / **Next** | Step one recorded event backward / forward |
| **Reset** | Jump back to the first step |
| **Before Best Path** | Jump to 10 steps before the best path of the whole run was found |
| **Best Path Info** | Open a report: step at which it was found, cost, number of cells and the full path |

## Configuration

The hyperparameters are set where `Main.py` creates the colony:

```python
algorithm = ACO.ACO(
    problem,
    iterations=10,
    ants=250,
    alpha=2,
    beta=12,
    evaporation_rate=0.1,
    Q=100,
)
```

| Parameter | Symbol | Role | If you increase it | `Main.py` |
| :-- | :-: | :-- | :-- | :-: |
| `iterations` | I | Colony iterations per run | More time to refine; cost grows linearly | 10 |
| `ants` | m | Ants released per iteration | Better coverage of dead-end-heavy grids; time and memory grow roughly linearly | 250 |
| `alpha` | α | Weight of pheromone | Follows earlier experience more; too high → premature convergence; `0` ignores pheromone | 2 |
| `beta` | β | Weight of the distance heuristic | Greedier towards the goal; helps on random grids but can lure ants into U-shaped traps | 12 |
| `evaporation_rate` | ρ | Share of pheromone lost per iteration | Forgets alternative routes faster | 0.1 |
| `Q` | Q | Pheromone deposit constant (`Q / L` per move) | Scales the reinforcement | 100 |

**Presets**

| Preset | α | β | ρ | Q | ants | iterations |
| :-- | :-: | :-: | :-: | :-: | :-: | :-: |
| Current `Main.py` | 2 | 12 | 0.1 | 100 | 250 | 10 |
| Original defaults (used in the parameter study) | 1 | 2 | 0.5 | 100 | 10 | 50 |
| Tuned — best combination found in the study | 0.5 | 3 | 0.1 | 10 | 40 | 50\* |

<sub>\* Iterations were not part of the tuned combination and stay at the original value.</sub>

**Tips from the experiments**

- Low `α` and `ρ` keep the colony exploring; `α = 0.5` and `ρ = 0.1` worked best in the study.
- Large, obstacle-dense grids need a large `β` or hundreds of ants — the hardest 30×30 problem was solved reliably only with `β ≥ 10` or 500+ ants.
- Trap-shaped obstacles (U shapes) punish a large `β`: the best value there was `β = 2`.
- Runs are random. For a repeatable run call `numpy.random.seed(n)` before `run()`.

## Use it as a library

```python
import numpy as np

import ACO
import Problem
from visualization import show_visualization

np.random.seed(42)                         # optional: repeatable run

problem = Problem.Problem(10, 10, start=(0, 0), dest=(9, 9))
problem.set_blocks([(4, 1), (4, 2), (4, 3)])

aco = ACO.ACO(problem, iterations=20, ants=100,
              alpha=1, beta=3, evaporation_rate=0.1, Q=10)

best_path, best_moves, best_cost = aco.run()
print(best_cost)                           # number of moves; inf if no path was found

show_visualization(problem, aco)           # optional: open the replay viewer
```

`best_path` is a list of `(row, column)` cells, `best_moves` the `(Δrow, Δcolumn)` steps between them, and `best_cost` the number of moves.

## Project structure

```text
.
├── Main.py            # Command-line entry point: reads input, runs ACO, opens the viewer
├── ACO.py             # Ant Colony Optimization (Ant System) and the recorded run history
├── Ant.py             # One ant: position, visited cells, path and cost
├── Problem.py         # Grid world: blocked cells, neighbours, Manhattan distance
├── visualization.py   # Interactive Matplotlib replay viewer
├── Presentation/
│   ├── Slidshow.html          # 33-slide final presentation (Persian)
│   ├── lab.html               # Live ACO lab that runs in the browser
│   ├── راهنما.pdf              # Preparation guide (Persian)
│   ├── متن ارائه.pdf           # Talk script (Persian)
│   └── 6-تست‌کیس‌ها/           # 10 test cases + benchmark notes
└── README.md
```

## Test cases

Ten input files live in [`Presentation/6-تست‌کیس‌ها/`](Presentation/6-%D8%AA%D8%B3%D8%AA%E2%80%8C%DA%A9%DB%8C%D8%B3%E2%80%8C%D9%87%D8%A7/). The optimal lengths were computed with BFS and double-checked against the notes in [`test_cases.txt`](Presentation/6-%D8%AA%D8%B3%D8%AA%E2%80%8C%DA%A9%DB%8C%D8%B3%E2%80%8C%D9%87%D8%A7/test_cases.txt).

| # | File | Grid | Blocked | Optimal | What it tests |
| :-: | :-- | :-: | :-: | :-: | :-- |
| 1 | `case_01.txt` | 8×8 | 12 | 12 | Small U trap around the start — easy to check by hand |
| 2 | `case_02.txt` | 15×15 | 14 | 40 | Horizontal wall whose only gap is on the far side |
| 3 | `case_03.txt` | 20×20 | 26 | 28 | U-shaped cup open towards the start; the Manhattan heuristic pulls ants into it |
| 4 | `case_04.txt` | 9×11 | 40 | 18 | Comb with long dead-end teeth |
| 5 | `case_05.txt` | 15×15 | 93 | 38 | Nested rings with gaps on alternating sides; destination in the centre |
| 6 | `case_06.txt` | 12×20 | 22 | 27 | Destination inside a box whose opening faces away from the start |
| 7 | `case_07.txt` | 15×15 | 98 | 76 | Perfect maze: exactly one simple path |
| 8 | `case_08.txt` | 20×20 | 107 | 38 | 25% random obstacles |
| 9 | `case_09.txt` | 30×30 | 189 | 58 | 20% random obstacles — the hardest case |
| 10 | `case_10.txt` | 6×6 | 8 | none | Destination fully enclosed; the correct answer is "No path found!" |

`test_cases.txt` also holds an ASCII picture of every grid, one optimal path per case and benchmark notes. Those benchmark numbers were measured with the **original** parameter set, not with the current `Main.py` defaults.

## Experiments and results

The study asks: *how close does ACO get to the true shortest path, and how do its six parameters change that?*

- **Problems** — six grids of different size and difficulty (empty, wall with a gap, U-trap, two random grids, maze).
- **Reference** — the exact shortest path found with BFS.
- **Runs** — 28 parameter values on six problems × 10 random seeds = **1,680 runs**, plus a wide sweep (46 values) on the two hardest problems = 920 runs. One parameter was changed at a time; the others stayed at their original values.
- **Tested ranges** — α 0–10 · β 0–15 · ρ 0.01–0.99 · Q 0.01–10,000 · ants 5–1,000 · iterations 10–500 (the widest ranges only on the two hardest problems).
- **Metrics** — *gap to optimal* (extra length relative to the BFS path; `0%` is optimal), *path found* (share of runs in which at least one ant arrived) and *arrival rate* (share of ants that reached the destination; the rest were dropped in dead ends).

**Gap to optimal, averaged over 10 runs**

| Problem | Optimal | Original defaults¹ | Tuned² |
| :-- | :-: | :-: | :-: |
| Empty grid 10×10 | 18 | +1.1% | — |
| Wall with one gap 15×15 | 40 | +62% | **+3.5%** |
| U-shaped trap 20×20 | 28 | +42.1% | **+10%** |
| Random obstacles 20×20 | 38 | +61.8% (path found in 80% of runs) | **+4.7%** |
| Maze 15×15 | 76 | 0% (only one path exists) | — |
| Random obstacles 30×30 | 58 | no path found | **+33.2%** (path found in 80% of runs) |

<sub>¹ α = 1, β = 2, ρ = 0.5, Q = 100, 10 ants, 50 iterations. ² α = 0.5, β = 3, ρ = 0.1, Q = 10, 40 ants; other settings as in the original defaults. "—" means the problem was not part of the tuned comparison. The current `Main.py` uses yet another configuration (see [Configuration](#configuration)) that was not part of this study.</sub>

**What we learned**

1. **Balance exploration and exploitation.** Small `α` and `ρ` preserve the colony's ability to explore; larger values lock it onto the first route it finds.
2. **The distance heuristic helps, it does not solve.** A large `β` is useful on random grids but misleads ants into U-shaped traps.
3. **Tuning does not replace fixing the algorithm.** The 30×30 grid is only solved with a very large `β` or hundreds of ants; the root cause is that ants trapped in dead ends are discarded — and the brute-force remedy is expensive.

The [live lab](Presentation/lab.html) lets you repeat these experiments in the browser, including single-parameter sweeps over several values and seeds.

## Known limitations

- **Dead ends.** A trapped ant is discarded and deposits no pheromone, so on large obstacle-dense grids few ants — sometimes none — reach the goal. More ants or a larger `β` compensate at a high computational cost.
- **Premature convergence.** Every successful ant reinforces its path, so the first route found tends to dominate. Elitist or rank-based updates, MAX–MIN pheromone bounds, or ants that can backtrack are natural next steps.
- **Memory use of the replay.** A full pheromone snapshot is stored after every ant step, so memory grows quickly with grid size × ants × iterations. In a quick check with the current defaults, a 20×20 grid needed roughly 2 GB of RAM and a 30×30 grid ran out of memory under a 3 GB limit. Lower `ants` / `iterations` for big grids, or store fewer snapshots.
- **Stochastic results.** `Main.py` does not fix a random seed, so runs differ and an optimal path is not guaranteed.
- **Input checks.** The start/destination range check only rejects a cell when *both* of its coordinates are out of range, and typed input is not validated.
- **Interactive only.** Parameters and the grid are entered by hand or edited in `Main.py`; there are no command-line flags or config files yet.

## Presentation and documents

GitHub shows `.html` files as source code — clone or download the repository and open them in a browser (they work offline; only the web fonts are fetched online).

| File | Description |
| :-- | :-- |
| [`Slidshow.html`](Presentation/Slidshow.html) | 33-slide final presentation (Persian). `←` `→` or `Space` to navigate, `Home` / `End` to jump, `F` for full screen. |
| [`lab.html`](Presentation/lab.html) | **Live lab** — the same algorithm in the browser. Change α, β, ρ, Q, ants, iterations, speed and seed while it runs, click cells to add or remove walls, watch charts update, compare up to four runs and sweep one parameter over several values and seeds. |
| [`راهنما.pdf`](Presentation/%D8%B1%D8%A7%D9%87%D9%86%D9%85%D8%A7.pdf) | 16-page preparation guide (Persian): concepts, formulas with numeric examples, code walkthrough, results and their causes, limitations and likely questions. |
| [`متن ارائه.pdf`](Presentation/%D9%85%D8%AA%D9%86%20%D8%A7%D8%B1%D8%A7%D8%A6%D9%87.pdf) | 12-page script for the four-part, roughly 25-minute talk (Persian). |

## Team

Final project of the Artificial Intelligence course at **Arak University** (دانشگاه اراک).

| Member |
| :-- |
| Omid Noori |
| Mehrdad Miladi |
| Mahdi Moradi-Jokar |
| Arshia Esfahani Khaleghi |

**Supervisor:** Majid Sepahvand

## References

1. M. Dorigo, V. Maniezzo and A. Colorni, "Ant System: Optimization by a Colony of Cooperating Agents," *IEEE Transactions on Systems, Man, and Cybernetics — Part B*, vol. 26, no. 1, pp. 29–41, 1996.
2. M. Dorigo and T. Stützle, *Ant Colony Optimization*, MIT Press, 2004.
