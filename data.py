import random
from dataclasses import dataclass
from typing import Optional

SLEEP_OPTIONS = ("early", "late")
STUDY_OPTIONS = ("quiet", "social")
DEPARTMENTS = ("CSE", "ECE", "ME", "CE")
FLOOR_PREFERENCES = (0, 1, 2, None)
NUM_STUDENTS = 20
ROOM_CAPACITIES = (2, 3, 2, 2, 3, 2, 2, 3, 2, 3)


@dataclass
class Student:
    id: int
    sleep: str
    study: str
    cleanliness: int
    floor_pref: Optional[int]
    medical_need: bool
    department: str
    wants_attached_bath: bool
    wants_ac: bool


@dataclass
class Room:
    id: int
    capacity: int
    floor: int
    attached_bath: bool
    ac: bool


def build_rooms():
    rooms = []
    for room_id, capacity in enumerate(ROOM_CAPACITIES):
        rooms.append(
            Room(
                id=room_id,
                capacity=capacity,
                floor=room_id % 3,
                attached_bath=room_id % 2 == 0,
                ac=room_id >= 4,
            )
        )
    return rooms


def generate_students(rng):
    medical_count = rng.randint(2, 3)
    medical_ids = set(rng.sample(range(NUM_STUDENTS), medical_count))
    students = []
    for student_id in range(NUM_STUDENTS):
        students.append(
            Student(
                id=student_id,
                sleep=rng.choice(SLEEP_OPTIONS),
                study=rng.choice(STUDY_OPTIONS),
                cleanliness=rng.randint(1, 5),
                floor_pref=rng.choice(FLOOR_PREFERENCES),
                medical_need=student_id in medical_ids,
                department=rng.choice(DEPARTMENTS),
                wants_attached_bath=rng.random() < 0.5,
                wants_ac=rng.random() < 0.5,
            )
        )
    return students


def generate_data(seed=42):
    rng = random.Random(seed)
    students = generate_students(rng)
    rooms = build_rooms()
    return students, rooms
