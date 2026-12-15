# Tests and experiments (original algorithm)

```bash
pip install numpy matplotlib pytest
python -m pytest -q                        # 41 tests: 32 pass, 9 xfail (known weaknesses)
python experiments/run_experiments.py      # one-parameter sweeps, 10 seeds -> results/runs.csv
python experiments/snapshots.py            # final pheromone maps + problems.json
python experiments/lab/build_lab.py        # interactive lab page -> lab/lab.html
node experiments/lab/check_port.js         # JS port vs Python results
node experiments/deck/pick_seeds.js        # representative seeds for the live slides
python experiments/deck/build_deck.py OUT  # all slide files -> OUT/project/
python experiments/deck/present.py OUT slides.html          # one offline HTML file
python experiments/deck/export_media.py slides.html DIR    # DIR/slides.pptx (live colonies as looping videos) + DIR/slides.mp4
```

- `problems.py` – the six benchmark grids, each with its exact BFS optimum
- `run_experiments.py` – varies one hyperparameter at a time around the `Main.py` values
  (`iterations=50, ants=10, alpha=1, beta=2, rho=0.5, Q=100`)
- `results/` – `runs.csv` (1680 runs), `tuned_vs_baseline.csv`, `tables.md`, figures, snapshots
- `REPORT.md` – report (Persian): tests, weaknesses found, effect of each parameter
- `lab/` – `aco_core.js` (JavaScript port of `ACO.py`, same rules) and the live lab page
- `deck/` – slide generator: live colony embeds, charts, code slides
- `fixed_version/` – an improved variant (backtracking + MAX-MIN) with its code, tests and results;
  not used by the project code

Added for the code on main (b17b581, pheromone floor):

```bash
python experiments/check_fast_aco.py     # FastACO == ACO.py, run for run (same seeds)
python experiments/run_wide.py           # wide ranges on u_trap_20x20 and random_30x30 -> results/wide.csv (~40 min on 8 cores)
python experiments/make_test_cases.py    # test_cases/: inputs for Main.py + optimum + measured results
```

- `fast_aco.py` – same results as `ACO.py`, without re-scanning the grid after every step
  (the floor in `update_pheromone` makes `ACO.py` 20-87x slower; results within 50 iterations are unchanged)
