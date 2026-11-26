import random
from scoring import WEIGHTS, score, is_valid


def copy_allocation(alloc):
    return {room_id: list(members) for room_id, members in alloc.items()}


def canonical_key(alloc):
    return tuple(
        (room_id, tuple(sorted(members))) for room_id, members in sorted(alloc.items())
    )


def _seat(alloc, free_beds, student_id, candidate_rooms):
    for room_id in candidate_rooms:
        if free_beds[room_id] > 0:
            alloc[room_id].append(student_id)
            free_beds[room_id] -= 1
            return
    raise ValueError("no free bed available for student %d" % student_id)


def random_allocation(students, rooms, seed=None):
    rng = random.Random(seed)
    alloc = {room.id: [] for room in rooms}
    free_beds = {room.id: room.capacity for room in rooms}
    floor_by_room = {room.id: room.floor for room in rooms}
    room_ids = [room.id for room in rooms]
    medical_ids = [s.id for s in students if s.medical_need]
    other_ids = [s.id for s in students if not s.medical_need]
    rng.shuffle(medical_ids)
    rng.shuffle(other_ids)
    for student_id in medical_ids:
        rng.shuffle(room_ids)
        ground_floor = [rid for rid in room_ids if floor_by_room[rid] == 0]
        _seat(alloc, free_beds, student_id, ground_floor)
    for student_id in other_ids:
        rng.shuffle(room_ids)
        _seat(alloc, free_beds, student_id, room_ids)
    return alloc


def neighbors(alloc, students, rooms):
    capacity_of = {room.id: room.capacity for room in rooms}
    room_ids = sorted(alloc.keys())
    seen = {canonical_key(alloc)}
    result = []

    def consider(candidate):
        key = canonical_key(candidate)
        if key in seen or not is_valid(candidate, students, rooms):
            return
        seen.add(key)
        result.append(candidate)

    for index, first_room in enumerate(room_ids):
        for second_room in room_ids[index + 1:]:
            for first_student in alloc[first_room]:
                for second_student in alloc[second_room]:
                    candidate = copy_allocation(alloc)
                    candidate[first_room].remove(first_student)
                    candidate[first_room].append(second_student)
                    candidate[second_room].remove(second_student)
                    candidate[second_room].append(first_student)
                    consider(candidate)

    for source_room in room_ids:
        for student_id in alloc[source_room]:
            for target_room in room_ids:
                if target_room == source_room:
                    continue
                if len(alloc[target_room]) >= capacity_of[target_room]:
                    continue
                candidate = copy_allocation(alloc)
                candidate[source_room].remove(student_id)
                candidate[target_room].append(student_id)
                consider(candidate)

    return result


def steepest_ascent(initial_alloc, students, rooms, weights=WEIGHTS, max_steps=500):
    current_alloc = copy_allocation(initial_alloc)
    current_score = score(current_alloc, students, rooms, weights)
    history = [current_score]
    for _ in range(max_steps):
        best_neighbor = None
        best_neighbor_score = None
        for candidate in neighbors(current_alloc, students, rooms):
            candidate_score = score(candidate, students, rooms, weights)
            if best_neighbor_score is None or candidate_score > best_neighbor_score:
                best_neighbor = candidate
                best_neighbor_score = candidate_score
        if best_neighbor is None or best_neighbor_score <= current_score:
            break
        current_alloc = best_neighbor
        current_score = best_neighbor_score
        history.append(current_score)
    return current_alloc, current_score, history


def plain_steepest_ascent(students, rooms, weights=WEIGHTS, base_seed=100, max_steps=500):
    start = random_allocation(students, rooms, seed=base_seed)
    return steepest_ascent(start, students, rooms, weights, max_steps)


def random_restart(n_restarts, students, rooms, weights=WEIGHTS, base_seed=100, max_steps=500):
    best_alloc = None
    best_score = None
    all_histories = []
    for i in range(n_restarts):
        start = random_allocation(students, rooms, seed=base_seed + i)
        alloc, final_score, history = steepest_ascent(
            start, students, rooms, weights, max_steps
        )
        all_histories.append(history)
        if best_score is None or final_score > best_score:
            best_alloc = alloc
            best_score = final_score
    return best_alloc, best_score, all_histories
