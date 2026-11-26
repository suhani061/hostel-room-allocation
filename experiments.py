import os
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colormaps
from matplotlib.ticker import MaxNLocator

from data import generate_data
from scoring import WEIGHTS, room_score, room_violations
from search import plain_steepest_ascent, random_restart

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
RESTARTS = 10
COMPARISON_SEEDS = list(range(42, 52))
SLEEP_WEIGHT_VALUES = [1, 2, 3, 4, 5]


def output_path(name):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    return os.path.join(OUTPUT_DIR, name)


def sleep_mismatch_count(alloc, students, rooms):
    students_by_id = {s.id: s for s in students}
    count = 0
    for room in rooms:
        members = alloc.get(room.id, [])
        sleeps = {students_by_id[sid].sleep for sid in members}
        if len(members) > 1 and len(sleeps) > 1:
            count += 1
    return count


def convergence_experiment(seed=42):
    students, rooms = generate_data(seed)
    _, best_score, histories = random_restart(RESTARTS, students, rooms, base_seed=100)
    figure, axis = plt.subplots(figsize=(9, 5.5))
    palette = colormaps["tab10"]
    for index, history in enumerate(histories):
        axis.plot(
            range(len(history)),
            history,
            marker="o",
            markersize=3,
            linewidth=1.5,
            color=palette(index % 10),
            label="Restart %d" % (index + 1),
        )
    axis.set_title("Steepest-ascent convergence across %d random restarts" % RESTARTS)
    axis.set_xlabel("Iteration step")
    axis.set_ylabel("Allocation score")
    axis.grid(alpha=0.3)
    axis.legend(fontsize=7, ncol=2)
    figure.tight_layout()
    figure.savefig(output_path("convergence.png"), dpi=150)
    plt.close(figure)
    return best_score, histories


def plain_vs_restart_experiment():
    plain_scores = []
    restart_scores = []
    plain_steps = []
    restart_steps = []
    for seed in COMPARISON_SEEDS:
        students, rooms = generate_data(seed)
        _, plain_score, plain_history = plain_steepest_ascent(students, rooms, base_seed=100)
        _, best_score, histories = random_restart(RESTARTS, students, rooms, base_seed=100)
        plain_scores.append(plain_score)
        restart_scores.append(best_score)
        plain_steps.append(len(plain_history) - 1)
        restart_steps.append(statistics.mean(len(h) - 1 for h in histories))

    average_plain = statistics.mean(plain_scores)
    average_restart = statistics.mean(restart_scores)
    if average_plain:
        improvement = (average_restart - average_plain) / abs(average_plain) * 100
    else:
        improvement = 0.0
    average_plain_steps = statistics.mean(plain_steps)
    average_restart_steps = statistics.mean(restart_steps)

    figure, (score_axis, step_axis) = plt.subplots(1, 2, figsize=(10, 5))
    labels = ["Plain hill climbing", "Random restart (%d)" % RESTARTS]
    colours = ["slategray", "seagreen"]

    score_bars = score_axis.bar(labels, [average_plain, average_restart], color=colours)
    score_axis.set_title("Average final score (10 seeds)")
    score_axis.set_ylabel("Allocation score")
    score_axis.bar_label(score_bars, fmt="%.1f")
    score_axis.grid(axis="y", alpha=0.3)

    step_bars = step_axis.bar(labels, [average_plain_steps, average_restart_steps], color=colours)
    step_axis.set_title("Average steps per run")
    step_axis.set_ylabel("Iterations")
    step_axis.bar_label(step_bars, fmt="%.1f")
    step_axis.grid(axis="y", alpha=0.3)

    figure.suptitle("Improvement from random restarts: %.2f%%" % improvement)
    figure.tight_layout()
    figure.savefig(output_path("plain_vs_restart.png"), dpi=150)
    plt.close(figure)
    return {
        "average_plain": average_plain,
        "average_restart": average_restart,
        "improvement": improvement,
        "average_plain_steps": average_plain_steps,
        "average_restart_steps": average_restart_steps,
    }


def sleep_sensitivity_experiment(seed=42):
    students, rooms = generate_data(seed)
    original_weight = WEIGHTS["sleep_match"]
    results = []
    try:
        for weight in SLEEP_WEIGHT_VALUES:
            WEIGHTS["sleep_match"] = weight
            alloc, final_score, _ = random_restart(RESTARTS, students, rooms, weights=WEIGHTS)
            mismatches = sleep_mismatch_count(alloc, students, rooms)
            results.append((weight, final_score, mismatches))
    finally:
        WEIGHTS["sleep_match"] = original_weight

    weights_values = [r[0] for r in results]
    scores = [r[1] for r in results]
    mismatches = [r[2] for r in results]

    figure, score_axis = plt.subplots(figsize=(8, 5))
    score_axis.plot(weights_values, scores, marker="o", color="tab:blue", linewidth=2)
    score_axis.set_xlabel("Sleep match weight")
    score_axis.set_ylabel("Final allocation score", color="tab:blue")
    score_axis.set_xticks(weights_values)
    score_axis.grid(alpha=0.3)

    mismatch_axis = score_axis.twinx()
    mismatch_axis.bar(weights_values, mismatches, width=0.4, alpha=0.3, color="tab:red")
    mismatch_axis.set_ylabel("Rooms with mixed sleep schedules", color="tab:red")
    mismatch_axis.set_ylim(0, max(max(mismatches) + 1, 1))
    mismatch_axis.yaxis.set_major_locator(MaxNLocator(integer=True))

    figure.suptitle("Sensitivity of allocation to the sleep match weight")
    figure.tight_layout()
    figure.savefig(output_path("sleep_sensitivity.png"), dpi=150)
    plt.close(figure)
    return results


def sleep_study_mix(members, students_by_id):
    valid = [students_by_id[sid] for sid in members if sid in students_by_id]
    early = sum(1 for s in valid if s.sleep == "early")
    quiet = sum(1 for s in valid if s.study == "quiet")
    if not valid:
        return "-"
    return "Sleep E%d L%d, Study Q%d S%d" % (
        early,
        len(valid) - early,
        quiet,
        len(valid) - quiet,
    )


def allocation_table_experiment(students, rooms, alloc, weights=WEIGHTS):
    students_by_id = {s.id: s for s in students}
    headers = ["Room", "Floor", "Capacity", "Students", "Sleep / study mix", "Room score", "Status"]
    records = []
    for room in rooms:
        members = alloc.get(room.id, [])
        valid_members = [sid for sid in members if sid in students_by_id]
        records.append(
            (
                room,
                members,
                room_score(members, room, students_by_id, weights),
                room_violations(valid_members, room, students_by_id),
            )
        )

    scores = [record[2] for record in records]
    low = min(scores)
    span = (max(scores) - low) or 1
    palette = colormaps["RdYlGn"]

    rows = []
    colours = []
    for room, members, room_sc, violations in records:
        status = "OK" if violations == 0 else "VIOLATION (%d)" % violations
        rows.append(
            [
                str(room.id),
                str(room.floor),
                str(room.capacity),
                ", ".join(str(sid) for sid in members) or "empty",
                sleep_study_mix(members, students_by_id),
                str(room_sc),
                status,
            ]
        )
        if violations:
            colour = (0.98, 0.6, 0.6, 1.0)
        else:
            base = palette((room_sc - low) / span)
            colour = tuple(0.45 * channel + 0.55 for channel in base[:3]) + (1.0,)
        colours.append([colour] * len(headers))

    figure, axis = plt.subplots(figsize=(13, 0.4 * (len(rows) + 2) + 0.8))
    axis.axis("off")
    table = axis.table(
        cellText=rows,
        colLabels=headers,
        cellColours=colours,
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.4)
    axis.set_title("Final room allocation (green = higher room score, red = penalized room)", pad=12)
    figure.tight_layout()
    figure.savefig(output_path("final_allocation_table.png"), dpi=150, bbox_inches="tight")
    plt.close(figure)
    return rows


def run_all_experiments(students, rooms, alloc):
    print("Running convergence experiment...")
    _, histories = convergence_experiment()
    print("  saved outputs/convergence.png (%d restart curves)" % len(histories))

    print("Running plain vs random-restart comparison over %d seeds..." % len(COMPARISON_SEEDS))
    comparison = plain_vs_restart_experiment()
    print("  average plain score:   %.2f" % comparison["average_plain"])
    print("  average restart score: %.2f" % comparison["average_restart"])
    print("  improvement:           %.2f%%" % comparison["improvement"])
    print("  saved outputs/plain_vs_restart.png")

    print("Running sleep weight sensitivity sweep...")
    sweep = sleep_sensitivity_experiment()
    for weight, final_score, mismatches in sweep:
        print("  sleep_match=%d  score=%d  mixed-sleep rooms=%d" % (weight, final_score, mismatches))
    print("  saved outputs/sleep_sensitivity.png")

    print("Rendering final allocation table...")
    allocation_table_experiment(students, rooms, alloc)
    print("  saved outputs/final_allocation_table.png")

    return {"comparison": comparison, "sweep": sweep, "histories": histories}
