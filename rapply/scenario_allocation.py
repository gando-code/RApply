"""Synthetic sensitivity analysis of one feasible graph under multiple utility scenarios."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product

from rapply.allocation import allocation_envelope


@dataclass(frozen=True)
class CommonOptimumEnvelope:
    """Set diagnostics, not a recommendation or authority to make introductions."""

    count: int
    scenario_best_scores: tuple[int, ...]
    common_optimal_allocations: int
    possible_pairs: tuple[tuple[str, str], ...]
    mandatory_pairs: tuple[tuple[str, str], ...]
    possible_candidates: tuple[str, ...]
    mandatory_candidates: tuple[str, ...]


def common_optimum_envelope(
    scenarios: list[list[tuple[str, str, int]]], capacity: dict[str, int]
) -> CommonOptimumEnvelope:
    """Describe the intersection of all scenario-specific optimal allocation sets.

    Each scenario must use the same fictional, mutually opted-in edges and
    capacities; only supplied integer utilities may vary. One to four scenarios,
    up to twelve edges each. Maximize count, then utility, separately in each.
    The score tuple follows input scenario order. Zero common optima means
    there is no allocation optimal in every supplied scenario, not that there
    are no feasible opportunities. Its pair/candidate fields are then empty.

    This is finite sensitivity analysis, not stability, welfare estimation,
    consent verification, probability or a decision rule. Changes to real
    constraints or consent cannot be represented as changes in utility.
    """
    if not 1 <= len(scenarios) <= 4 or any(len(edges) > 12 for edges in scenarios):
        raise ValueError("small scenario research fixture bound")

    # Reuse the existing validated single-scenario objective, without choosing
    # any individual optimum. Duplicates and invalid scalar values are rejected.
    envelopes = [allocation_envelope(edges, capacity) for edges in scenarios]
    utilities = [{(c, j): score for c, j, score in edges} for edges in scenarios]
    pairs = set(utilities[0])
    if any(set(world) != pairs for world in utilities):
        raise ValueError("scenario edge sets differ")
    count = envelopes[0].count
    scores = tuple(envelope.score for envelope in envelopes)

    by_candidate: dict[str, list[tuple[str, str] | None]] = defaultdict(lambda: [None])
    for pair in sorted(pairs):
        by_candidate[pair[0]].append(pair)

    common = 0
    possible: set[tuple[str, str]] = set()
    mandatory: set[tuple[str, str]] = set()
    possible_candidates: set[str] = set()
    mandatory_candidates: set[str] = set()

    for assignment in product(*by_candidate.values()):
        selected = {pair for pair in assignment if pair is not None}
        if len(selected) != count:
            continue
        used = Counter(j for _, j in selected)
        if any(n > capacity[j] for j, n in used.items()):
            continue
        if any(
            sum(world[pair] for pair in selected) != target
            for world, target in zip(utilities, scores, strict=True)
        ):
            continue
        candidates = {c for c, _ in selected}
        if common == 0:
            mandatory = selected.copy()
            mandatory_candidates = candidates.copy()
        else:
            mandatory.intersection_update(selected)
            mandatory_candidates.intersection_update(candidates)
        possible.update(selected)
        possible_candidates.update(candidates)
        common += 1

    return CommonOptimumEnvelope(
        count,
        scores,
        common,
        tuple(sorted(possible)),
        tuple(sorted(mandatory)),
        tuple(sorted(possible_candidates)),
        tuple(sorted(mandatory_candidates)),
    )
