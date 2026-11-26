import sys

from data import generate_data
from scoring import WEIGHTS, score, count_violations, room_score
from search import random_restart
from experiments import RESTARTS, run_all_experiments, sleep_mismatch_count

DATA_SEED = 42
BASE_SEED = 100


def print_banner(title):
    print("=" * 78)
    print(title)
    print("=" * 78)


def print_allocation(alloc, students, rooms):
    students_by_id = {s.id: s for s in students}
    print("%-6s %-6s %-4s %-22s %-12s" % ("Room", "Floor", "Cap", "Students", "Room score"))
    print("-" * 56)
    for room in rooms:
        members = alloc.get(room.id, [])
        room_sc = room_score(members, room, students_by_id, WEIGHTS)
        member_text = ", ".join(str(sid) for sid in members) or "empty"
        print("%-6d %-6d %-4d %-22s %-12d" % (room.id, room.floor, room.capacity, member_text, room_sc))


def main():
    students, rooms = generate_data(seed=DATA_SEED)
    medical_total = sum(1 for s in students if s.medical_need)
    total_beds = sum(room.capacity for room in rooms)

    print_banner("Hostel Room Allocation: Steepest-Ascent Hill Climbing with Random Restarts")
    print("Students: %d   Rooms: %d   Total beds: %d   Medical-need students: %d"
          % (len(students), len(rooms), total_beds, medical_total))
    print("Restarts: %d   Base seed: %d   Data seed: %d" % (RESTARTS, BASE_SEED, DATA_SEED))
    print()

    alloc, best_score, histories = random_restart(
        RESTARTS, students, rooms, weights=WEIGHTS, base_seed=BASE_SEED
    )

    per_restart_final = [history[-1] for history in histories]
    per_restart_steps = [len(history) - 1 for history in histories]
    print("Best allocation score:      %d" % best_score)
    print("Score range across restarts: %d to %d" % (min(per_restart_final), max(per_restart_final)))
    print("Average steps per restart:  %.2f" % (sum(per_restart_steps) / len(per_restart_steps)))
    print("Restarts reaching best:     %d of %d"
          % (sum(1 for s in per_restart_final if s == best_score), RESTARTS))
    print("Recomputed score check:     %d" % score(alloc, students, rooms, WEIGHTS))
    print("Mixed-sleep rooms:          %d" % sleep_mismatch_count(alloc, students, rooms))
    print()

    violations = count_violations(alloc, students, rooms)
    print("Hard constraint violations: %d" % violations)
    if violations != 0:
        print("Verification FAILED: final allocation breaks hard constraints.")
        sys.exit(1)
    print("Verification passed: all hard constraints satisfied.")
    print()

    print_banner("Final room-by-room allocation")
    print_allocation(alloc, students, rooms)
    print()

    print_banner("Experiments")
    run_all_experiments(students, rooms, alloc)
    print()
    print("All outputs written to the outputs/ folder.")


if __name__ == "__main__":
    main()
