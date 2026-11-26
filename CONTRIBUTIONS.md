# Contributions

## Team Responsibilities

**Member 1: Data model and generation (`data.py`)**
- Defined the `Student` and `Room` data structures.
- Implemented `generate_data(seed)`, which produces identical students for the same seed.
- Designed the room layout: 10 rooms, 24 beds, three floors, and mixed bathroom and AC flags.
- Ensured 2 to 3 students per dataset have a medical need.

**Member 2: Scoring and constraints (`scoring.py`)**
- Defined the `WEIGHTS` dictionary as the single source of scoring parameters.
- Implemented pair, individual and room scoring, and the allocation-level `score`.
- Implemented `count_violations` and `is_valid` to verify hard constraints.

**Member 3: Search algorithm (`search.py`)**
- Implemented `random_allocation`, which always returns a valid starting point.
- Implemented `neighbors` with swap and single-move operators, filtered for validity and duplicates.
- Implemented `steepest_ascent` and `random_restart`, the core of the project.
- Added `plain_steepest_ascent` as the baseline for comparison.

**Member 4: Experiments and visualisation (`experiments.py`)**
- Built the convergence plot across restarts.
- Built the plain-versus-restart comparison over 10 seeds.
- Built the sleep weight sensitivity sweep, which restores the original weight after each run.
- Built the colour-coded final allocation table.

**Shared: Integration and testing (`main.py`, `tests.py`) and documentation**
- All members contributed to the end-to-end run, the unit tests and the written documentation.

## Completed Components

- Data generation with seeded reproducibility
- Scoring with hard and soft constraints
- Steepest-ascent hill climbing with random restarts
- Four experiment outputs saved to `outputs/`
- 18 unit and integration tests, all passing
- End-to-end run with zero hard constraint violations in the final allocation

## Key Technical Learnings

**Local maxima and random restarts.** In the seed-42 run, the 10 restarts ended at different scores, from 87 to 105. Only one restart reached the best score. A single hill climb can settle on a plateau that looks good locally but is not globally strong. Across 10 data seeds, random restarts improved the average final score over plain hill climbing. The improvement is shown in `plain_vs_restart.png`.

**Fitness weight sensitivity.** The `sleep_match` weight changes both the final score and the structure of the allocation. At weight 1, the search left three rooms with mixed sleep schedules. From weight 2 upward, every room was homogeneous. This shows that the weights act as a real policy decision, not just a tuning detail, and that they should be chosen and documented deliberately.

**Constraint verification.** Hard constraints were enforced in two places: the neighbourhood only produces valid moves, and `count_violations` checks the final result. Keeping both layers meant that a bug in one would still be caught by the other. Several tests deliberately construct invalid allocations to confirm that the checker rejects them.
