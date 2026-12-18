"""Bounded, synthetic-only analysis of allocation ambiguity; not an action API."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class AllocationEnvelope:
    """Facts about the stated objective, not fairness or permission to introduce."""

    count: int
    score: int
    optimal_allocations: int
    possible_pairs: tuple[tuple[str, str], ...]
    mandatory_pairs: tuple[tuple[str, str], ...]
    possible_candidates: tuple[str, ...]
    mandatory_candidates: tuple[str, ...]


def allocation_envelope(
    edges: list[tuple[str, str, int]], capacity: dict[str, int]
) -> AllocationEnvelope:
    """Describe *all* optima without selecting a winner.

    The caller supplies fictional, already mutually opted-in edges and integer
    preference utilities, never people, inferred consent or hiring scores.
    Maximize feasible introduction count, then sum of the provided utilities.
    A missing pair is outside this snapshot, not a rejected candidate.
    A mandatory pair appears in every optimum of this objective only; it is
    not an instruction to make an introduction. Zero capacity is valid.
    """
    if len(edges) > 18:
        raise ValueError("small research fixture bound")
    if any(
        not isinstance(job, str) or not job or type(slots) is not int or slots < 0
        for job, slots in capacity.items()
    ):
        raise ValueError("invalid capacity")
    by_candidate: dict[str, list[tuple[str, str, int] | None]] = defaultdict(lambda: [None])
    pairs: set[tuple[str, str]] = set()
    for candidate, job, utility in edges:
        if (
            not isinstance(candidate, str)
            or not candidate
            or not isinstance(job, str)
            or not job
            or job not in capacity
            or type(utility) is not int
        ):
            raise ValueError("invalid edge or missing capacity")
        pair = (candidate, job)
        if pair in pairs:
            raise ValueError("duplicate candidate-job edge")
        pairs.add(pair)
        by_candidate[candidate].append((candidate, job, utility))

    best: tuple[int, int] = (-1, 0)
    optima = 0
    possible: set[tuple[str, str]] = set()
    mandatory: set[tuple[str, str]] = set()
    possible_candidates: set[str] = set()
    mandatory_candidates: set[str] = set()
    # Each candidate chooses at most one pair (or none). The number of
    # assignments is at most 2**len(edges), including the empty assignment.
    for assignment in product(*by_candidate.values()):
        selected = [edge for edge in assignment if edge is not None]
        used = Counter(edge[1] for edge in selected)
        if any(count > capacity[job] for job, count in used.items()):
            continue
        objective = (len(selected), sum(edge[2] for edge in selected))
        if objective < best:
            continue
        current = {(edge[0], edge[1]) for edge in selected}
        candidates = {edge[0] for edge in selected}
        if objective > best:
            best = objective
            optima = 1
            possible = current.copy()
            mandatory = current
            possible_candidates = candidates.copy()
            mandatory_candidates = candidates
        else:
            optima += 1
            possible.update(current)
            mandatory.intersection_update(current)
            possible_candidates.update(candidates)
            mandatory_candidates.intersection_update(candidates)
    return AllocationEnvelope(
        *best,
        optima,
        tuple(sorted(possible)),
        tuple(sorted(mandatory)),
        tuple(sorted(possible_candidates)),
        tuple(sorted(mandatory_candidates)),
    )
