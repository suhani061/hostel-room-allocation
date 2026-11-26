# Research Notes

These notes cover three papers published between 2024 and 2026. They shaped the design of the scoring function, the constraints and the search strategy. We did not reproduce their experiments. Each paper influenced a specific design decision, and the notes say which one.

## 1. Patient-to-Room Assignment under Consideration of Roommate Compatibility

Brandt, T., Büsing, C., & Engelhardt, F. (2025). Combinatorial and Computational Insights about Patient-to-Room Assignment under Consideration of Roommate Compatibility. arXiv:2503.01021 [math.OC]. Submitted 2 March 2025.

**Problem addressed.** Hospitals must assign patients to rooms so that roommates are compatible. The assignment must also respect other conditions, such as gender-separated rooms and avoiding unnecessary transfers.

**Method.** The authors compare several integer programming formulations and study how different compatibility scoring functions affect the runtime of the optimisation. They also present a fast IP-based approach for the dynamic version of the problem, evaluated on real-world data.

**Key findings.** The choice of compatibility scoring function has a measurable effect on solver runtime. Roommate compatibility is treated as a pairwise quantity that feeds into a room-level assignment.

**How it informed our design.** This paper is the main reason our scoring is built from pairwise roommate terms (sleep, study habit, cleanliness, department) that are summed within each room. Room-level constraints such as capacity and floor requirements are kept separate as hard constraints, which matches the paper's split between compatibility and feasibility.

## 2. Strategyproof Matching of Roommates and Rooms

Hosseini, H., Narang, S., & Roy, S. (2025). Strategyproof Matching of Roommates and Rooms. Proceedings of the AAAI Conference on Artificial Intelligence, 39(13), 13926–13934. https://doi.org/10.1609/aaai.v39i13.33523

**Problem addressed.** 2n agents must be paired into roommate pairs and assigned to n rooms at the same time. Each agent has preferences over other agents and over rooms. Utilities are Leontief, so an agent's utility for a matching is the minimum of its roommate value and its room value.

**Method.** The paper is theoretical. It establishes possibility and impossibility results for strategyproof mechanisms and gives upper and lower bounds on welfare.

**Key findings.** Jointly matching roommates and rooms is harder than matching the two separately. Some desirable properties cannot be achieved at the same time, and this imposes welfare limits.

**How it informed our design.** The paper motivated scoring roommate compatibility and room suitability in the same objective, so that a student's satisfaction depends on both their roommate and their room. Our model uses an additive score rather than the paper's Leontief minimum, so it is an inspiration rather than an implementation of the paper's model. We also did not attempt strategyproofness, because the project does not involve agents who report preferences strategically.

## 3. A Simple and Efficient Local Search Algorithm for the Machine Reassignment Problem

Canales, D., Riff, M.-C., & Montero, E. (2025). A Simple and Efficient Local Search Algorithm for the Machine Reassignment Problem. Applied Sciences, 15(13), 7474. https://doi.org/10.3390/app15137474

**Problem addressed.** Processes must be reassigned to machines to optimise an objective while satisfying capacity and resource constraints. The problem is a constrained assignment problem of the same kind as hostel allocation.

**Method.** The authors use a local search built on hill climbing and simulated annealing. Their related-work discussion notes that restart mechanisms and random seed handling improve earlier local search approaches.

**Key findings.** A simple local search with a specialised neighbourhood can reach high-quality solutions on most instances. The authors argue that heavier exact or hybrid methods are not always needed.

**How it informed our design.** This paper supported our choice of a lightweight local search over an exact integer programming model. It also supports the design of a neighbourhood that only produces feasible moves, which is why `neighbors` filters every candidate through `is_valid`. Random restarts were added because a single hill climb can stall at a local maximum. Our project uses steepest ascent with restarts rather than simulated annealing.

## Summary of Design Influence

| Design decision | Source |
|---|---|
| Pairwise roommate compatibility, summed per room | Brandt et al. (2025) |
| Hard constraints kept separate from soft compatibility | Brandt et al. (2025) |
| Room and roommate quality scored together | Hosseini et al. (2025) |
| Lightweight local search instead of exact optimisation | Canales et al. (2025) |
| Feasibility-filtered neighbourhood | Canales et al. (2025) |
| Random restarts to escape local maxima | Canales et al. (2025) and standard local search practice |
