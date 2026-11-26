import unittest

from data import Room, Student, generate_data
from scoring import WEIGHTS, count_violations, is_valid, room_score, score
from search import (
    neighbors,
    plain_steepest_ascent,
    random_allocation,
    random_restart,
    steepest_ascent,
)

TEST_SEEDS = [1, 2, 3, 42]


def make_student(student_id, **overrides):
    values = dict(
        id=student_id,
        sleep="early",
        study="quiet",
        cleanliness=3,
        floor_pref=None,
        medical_need=False,
        department="CSE",
        wants_attached_bath=False,
        wants_ac=False,
    )
    values.update(overrides)
    return Student(**values)


class DataTests(unittest.TestCase):

    def test_student_and_room_counts(self):
        students, rooms = generate_data(42)
        self.assertEqual(len(students), 20)
        self.assertEqual(len(rooms), 10)
        self.assertGreaterEqual(sum(room.capacity for room in rooms), 20)

    def test_medical_need_count_in_range(self):
        for seed in TEST_SEEDS:
            students, _ = generate_data(seed)
            medical = sum(1 for s in students if s.medical_need)
            self.assertGreaterEqual(medical, 2)
            self.assertLessEqual(medical, 3)

    def test_same_seed_gives_identical_students(self):
        first_students, first_rooms = generate_data(7)
        second_students, second_rooms = generate_data(7)
        self.assertEqual(first_students, second_students)
        self.assertEqual(first_rooms, second_rooms)


class HardConstraintTests(unittest.TestCase):

    def test_random_allocation_is_always_valid(self):
        for seed in TEST_SEEDS:
            students, rooms = generate_data(seed)
            alloc = random_allocation(students, rooms, seed=seed)
            self.assertTrue(is_valid(alloc, students, rooms))
            self.assertEqual(count_violations(alloc, students, rooms), 0)

    def test_steepest_ascent_never_violates_constraints(self):
        for seed in TEST_SEEDS:
            students, rooms = generate_data(seed)
            start = random_allocation(students, rooms, seed=seed)
            alloc, _, _ = steepest_ascent(start, students, rooms)
            self.assertTrue(is_valid(alloc, students, rooms))

    def test_random_restart_never_violates_constraints(self):
        for seed in TEST_SEEDS:
            students, rooms = generate_data(seed)
            alloc, _, _ = random_restart(3, students, rooms, base_seed=seed)
            self.assertTrue(is_valid(alloc, students, rooms))

    def test_every_neighbor_is_valid(self):
        students, rooms = generate_data(42)
        alloc = random_allocation(students, rooms, seed=3)
        for candidate in neighbors(alloc, students, rooms):
            self.assertTrue(is_valid(candidate, students, rooms))

    def test_medical_student_on_upper_floor_is_rejected(self):
        students, rooms = generate_data(42)
        alloc = random_allocation(students, rooms, seed=5)
        medical_id = next(s.id for s in students if s.medical_need)
        upper_room = next(room for room in rooms if room.floor != 0)
        for room_id, members in alloc.items():
            if medical_id in members:
                members.remove(medical_id)
        alloc[upper_room.id].append(medical_id)
        self.assertFalse(is_valid(alloc, students, rooms))

    def test_duplicate_and_missing_students_are_rejected(self):
        students, rooms = generate_data(42)
        alloc = random_allocation(students, rooms, seed=5)
        duplicated = {k: list(v) for k, v in alloc.items()}
        first_room = next(k for k, v in duplicated.items() if v)
        duplicated[first_room].append(duplicated[first_room][0])
        self.assertFalse(is_valid(duplicated, students, rooms))
        missing = {k: list(v) for k, v in alloc.items()}
        first_room = next(k for k, v in missing.items() if v)
        missing[first_room].pop()
        self.assertFalse(is_valid(missing, students, rooms))


class SteepestAscentTests(unittest.TestCase):

    def test_score_strictly_increases_each_step(self):
        for seed in TEST_SEEDS:
            students, rooms = generate_data(seed)
            start = random_allocation(students, rooms, seed=seed)
            _, final_score, history = steepest_ascent(start, students, rooms)
            for before, after in zip(history, history[1:]):
                self.assertGreater(after, before)
            self.assertEqual(history[-1], final_score)

    def test_result_is_local_maximum(self):
        students, rooms = generate_data(42)
        start = random_allocation(students, rooms, seed=9)
        alloc, final_score, _ = steepest_ascent(start, students, rooms)
        for candidate in neighbors(alloc, students, rooms):
            self.assertLessEqual(score(candidate, students, rooms), final_score)


class HandCalculatedScoreTests(unittest.TestCase):

    def setUp(self):
        self.room = Room(id=0, capacity=2, floor=1, attached_bath=True, ac=False)
        self.student_a = make_student(
            0,
            sleep="early",
            study="quiet",
            cleanliness=2,
            floor_pref=1,
            department="CSE",
            wants_attached_bath=True,
        )
        self.student_b = make_student(
            1,
            sleep="early",
            study="social",
            cleanliness=5,
            floor_pref=None,
            department="CSE",
        )
        self.students = [self.student_a, self.student_b]

    def test_two_student_room_score_is_four(self):
        students_by_id = {s.id: s for s in self.students}
        self.assertEqual(room_score([0, 1], self.room, students_by_id, WEIGHTS), 4)

    def test_full_score_matches_single_room(self):
        alloc = {0: [0, 1]}
        self.assertEqual(score(alloc, self.students, [self.room], WEIGHTS), 4)

    def test_capacity_overflow_penalty(self):
        tight_room = Room(id=0, capacity=1, floor=1, attached_bath=True, ac=False)
        students_by_id = {s.id: s for s in self.students}
        self.assertEqual(room_score([0, 1], tight_room, students_by_id, WEIGHTS), -96)

    def test_medical_penalty_on_upper_floor(self):
        medical_student = make_student(2, medical_need=True, floor_pref=None)
        students_by_id = {2: medical_student}
        self.assertEqual(room_score([2], self.room, students_by_id, WEIGHTS), -100)


class ReproducibilityTests(unittest.TestCase):

    def test_same_seed_gives_identical_restart_result(self):
        students, rooms = generate_data(42)
        first_alloc, first_score, first_histories = random_restart(4, students, rooms)
        second_alloc, second_score, second_histories = random_restart(4, students, rooms)
        self.assertEqual(first_score, second_score)
        self.assertEqual(first_alloc, second_alloc)
        self.assertEqual(first_histories, second_histories)

    def test_same_seed_gives_identical_random_allocation(self):
        students, rooms = generate_data(42)
        self.assertEqual(
            random_allocation(students, rooms, seed=11),
            random_allocation(students, rooms, seed=11),
        )


class RestartComparisonTests(unittest.TestCase):

    def test_restart_best_is_at_least_plain_hill_climbing(self):
        for seed in TEST_SEEDS:
            students, rooms = generate_data(seed)
            _, plain_score, _ = plain_steepest_ascent(students, rooms, base_seed=100)
            _, restart_score, _ = random_restart(10, students, rooms, base_seed=100)
            self.assertGreaterEqual(restart_score, plain_score)


if __name__ == "__main__":
    unittest.main()
