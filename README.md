# Hostel Room Allocation with Steepest-Ascent Hill Climbing and Random Restarts

Team project by Member 1, Member 2, Member 3 and Member 4.

## Problem Statement

A hostel has 20 students and 10 rooms with 24 beds in total. Each student must be assigned to exactly one bed. Students with a medical need must be placed on the ground floor, and no room may exceed its capacity. Within those hard constraints, the goal is to choose an allocation that maximises roommate compatibility and respects individual floor and amenity preferences.

The problem is a constrained combinatorial optimisation problem. The search space is very large, so we use local search: a steepest-ascent hill climber that is restarted from several random allocations to escape local maxima.

## Data Model

Each `Student` has the following fields.

| Field | Values | Meaning |
|---|---|---|
| `id` | 0 to 19 | Unique student identifier |
| `sleep` | `early`, `late` | Sleep schedule |
| `study` | `quiet`, `social` | Study habit |
| `cleanliness` | 1 to 5 | Cleanliness rating |
| `floor_pref` | 0, 1, 2 or None | Preferred floor |
| `medical_need` | bool | Requires a ground-floor room |
| `department` | CSE, ECE, ME, CE | Academic department |
| `wants_attached_bath` | bool | Preference for an attached bathroom |
| `wants_ac` | bool | Preference for air conditioning |

The two amenity preference fields are derived deterministically from the seeded random generator so that amenity matching can be scored. Each `Room` has an `id` (0 to 9), a `capacity` (2 or 3), a `floor` (0, 1 or 2), an `attached_bath` flag and an `ac` flag.

`generate_data(seed=42)` returns the same students for the same seed. It produces 2 or 3 students with a medical need. The rooms are fixed: six rooms of capacity 2 and four rooms of capacity 3, giving 24 beds across three floors. Four beds stay empty in the final allocation, which gives the search room to make single-student moves.

## Scoring

All weights live in one dictionary, `WEIGHTS`, in `scoring.py`.

| Term | Weight | Applied when |
|---|---|---|
| `sleep_match` | +3 | Roommates share a sleep schedule |
| `study_match` | +2 | Roommates share a study habit |
| `cleanliness_diff` | -1 per point | Cleanliness gap between roommates |
| `same_dept` | +1 | Roommates share a department |
| `floor_pref` | +2 | Student's preferred floor matches the room |
| `amenity_match` | +1 each | Student wants the bath or AC and the room has it |
| `medical_violation` | -100 | Medical student placed above the ground floor |
| `capacity_violation` | -100 per extra student | Room holds more students than its capacity |

The pairwise terms are summed over all unordered pairs in a room. The individual terms are summed over every student in the room. A room's score is the sum of these terms. The allocation score is the sum over all rooms.

The hard constraints are checked separately by `count_violations`, which counts duplicate, missing or unknown student placements, capacity overflow, and medical misplacements. An allocation is valid when this count is zero.

## Search Approach

`search.py` contains the core algorithm.

1. `random_allocation` builds a valid starting allocation. Medical students are placed first, on ground-floor rooms only. Everyone else fills any remaining beds.
2. `neighbors` generates every valid neighbour of an allocation. The two move types are swapping two students between different rooms, and moving one student into a room with a free bed. Neighbours are filtered by `is_valid` and duplicate states are removed.
3. `steepest_ascent` evaluates every neighbour, moves to the strictly best one, and stops when no neighbour improves the score. Its history records the score at each step, and that history is strictly increasing.
4. `random_restart` runs steepest ascent from several random starts (seeds `base_seed` to `base_seed + n - 1`), then keeps the best result along with every run's history.

Plain steepest-ascent hill climbing is a single run from one start, and `plain_steepest_ascent` provides it for the comparison experiments.

## Project Structure

```
hostel_project/
    data.py              Student and Room models, seeded data generation
    scoring.py           WEIGHTS, pair and room scoring, constraint checks
    search.py            Random allocation, neighbourhood, steepest ascent, random restarts
    experiments.py       Four experiments and their plots and tables
    main.py              End-to-end run: search, verification, report, experiments
    tests.py             Unit and integration tests
    README.md            This file
    RESEARCH_NOTES.md    Literature that informed the design
    CONTRIBUTIONS.md     Team responsibilities and learnings
    outputs/             Generated figures and tables
```

## Generated Outputs

All files are written to `outputs/`.

- `convergence.png`: score against iteration step for each of the 10 random restarts on seed 42.
- `plain_vs_restart.png`: average final score and average steps for plain hill climbing and random restart, averaged over 10 data seeds.
- `sleep_sensitivity.png`: final score and the number of rooms with mixed sleep schedules as the `sleep_match` weight varies from 1 to 5.
- `final_allocation_table.png`: room-by-room table with students, traits, room score and constraint status. Rows are coloured by room score, and rooms with violations are highlighted in red.

## Verification

`main.py` prints the number of hard constraint violations for the final allocation and exits with an error if that number is non-zero. The tests cover:

- hard constraints holding for random allocations, steepest ascent results, random restart results and every neighbour
- strictly increasing score at every step of steepest ascent
- a hand-calculated room score, including capacity and medical penalties
- reproducibility for identical seeds
- random restart matching or beating plain hill climbing on the same starting seed
