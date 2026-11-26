from itertools import combinations

WEIGHTS = {
    "sleep_match": 3,
    "study_match": 2,
    "cleanliness_diff": -1,
    "floor_pref": 2,
    "same_dept": 1,
    "amenity_match": 1,
    "medical_violation": -100,
    "capacity_violation": -100,
}


def pair_score(s1, s2, weights=WEIGHTS):
    total = 0
    if s1.sleep == s2.sleep:
        total += weights["sleep_match"]
    if s1.study == s2.study:
        total += weights["study_match"]
    total += weights["cleanliness_diff"] * abs(s1.cleanliness - s2.cleanliness)
    if s1.department == s2.department:
        total += weights["same_dept"]
    return total


def individual_score(student, room, weights=WEIGHTS):
    total = 0
    if student.floor_pref is not None and room.floor == student.floor_pref:
        total += weights["floor_pref"]
    if student.wants_attached_bath and room.attached_bath:
        total += weights["amenity_match"]
    if student.wants_ac and room.ac:
        total += weights["amenity_match"]
    if student.medical_need and room.floor != 0:
        total += weights["medical_violation"]
    return total


def room_score(room_students, room, students_by_id, weights=WEIGHTS):
    members = [students_by_id[sid] for sid in room_students]
    total = 0
    for s1, s2 in combinations(members, 2):
        total += pair_score(s1, s2, weights)
    for student in members:
        total += individual_score(student, room, weights)
    overflow = len(members) - room.capacity
    if overflow > 0:
        total += weights["capacity_violation"] * overflow
    return total


def score(alloc, students, rooms, weights=WEIGHTS):
    students_by_id = {s.id: s for s in students}
    total = 0
    for room in rooms:
        total += room_score(alloc.get(room.id, []), room, students_by_id, weights)
    return total


def room_violations(members, room, students_by_id):
    overflow = max(0, len(members) - room.capacity)
    misplaced = sum(
        1
        for sid in members
        if students_by_id[sid].medical_need and room.floor != 0
    )
    return overflow + misplaced


def count_violations(alloc, students, rooms):
    student_count = len(students)
    students_by_id = {s.id: s for s in students}
    placed = [sid for members in alloc.values() for sid in members]
    unknown = sum(1 for sid in placed if sid not in students_by_id)
    known = [sid for sid in placed if sid in students_by_id]
    duplicates = len(known) - len(set(known))
    missing = student_count - len(set(known))
    total = unknown + duplicates + missing
    for room in rooms:
        members = alloc.get(room.id, [])
        valid_members = [sid for sid in members if sid in students_by_id]
        total += room_violations(valid_members, room, students_by_id)
    return total


def is_valid(alloc, students, rooms):
    return count_violations(alloc, students, rooms) == 0
