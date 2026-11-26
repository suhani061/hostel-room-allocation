# Hostel Room Allocation

A search-based solution to a room assignment problem: placing 20 students into 10 rooms so that roommates are compatible and hard rules are respected. It uses steepest-ascent hill climbing with random restarts.

## What it does

- Assigns every student to one bed, keeping medical-need students on the ground floor and never exceeding room capacity.
- Scores each allocation by roommate compatibility (sleep, study habit, cleanliness, department) and personal preferences (floor, bathroom, AC).
- Searches for a high-scoring allocation by repeatedly moving to the best neighbouring allocation, then restarts from several random starting points and keeps the best result.

## Results

Running the project produces the following:

- The best allocation found, with its score and the room-by-room assignment of students.
- A check that confirms the final allocation meets every hard constraint.
- A comparison of plain hill climbing with random restarts, averaged over several data seeds.
- The score history of each restart, showing how each search climbs.
- The effect of the sleep weight on how many rooms mix early and late sleepers.
- A colour-coded table of the final allocation, with each room's score and status.

These are saved as charts in [`outputs/`](outputs/):

- `convergence.png`: how each restart climbs
- `plain_vs_restart.png`: restarts compared with plain hill climbing
- `sleep_sensitivity.png`: effect of the sleep weight on mixed-sleep rooms
- `final_allocation_table.png`: final room-by-room allocation

## Project structure

| File | Purpose |
|---|---|
| `data.py` | Student and room models, seeded data generation |
| `scoring.py` | Scoring weights and constraint checks |
| `search.py` | Random starts, neighbourhood, hill climbing and restarts |
| `experiments.py` | Experiments that produce the charts and table |
| `main.py` | Command-line run |
| `app.py`, `web/` | Browser interface |
| `tests.py` | Automated tests |
