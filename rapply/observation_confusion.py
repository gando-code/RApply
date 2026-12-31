"""Single-step cardinality bounds for overlapping fictional observations."""

from dataclasses import dataclass

from rapply.capacity_bottleneck import capacity_bottleneck
from rapply.capacity_worlds import MAX_WORLDS, capacity_worlds

MAX_OBSERVATIONS = 64


@dataclass(frozen=True, slots=True)
class ObservationConfusion:
    """Aggregate conditional counts, without world or observation identifiers."""

    no_observation_maximum: int
    guaranteed_observation_maximum: int
    best_observation_maximum: int
    full_information_guarantee: int
    full_information_best: int
    attainable_observation_maxima: tuple[int, ...]


def observation_confusion(
    worlds: tuple[tuple[int, ...], ...],
    capacities: tuple[int, ...],
    possible_observations: tuple[int, ...],
) -> ObservationConfusion:
    """Audit a given finite, total world-to-observation relation.

    Each positive mask describes all possible observation labels for the
    corresponding world. Multiple worlds may share a label, and a world
    may emit multiple labels. Only the observed label, not the world, is
    available for one hypothetical choice, which must be feasible in every
    world supporting that label. There are no cross-label constraints.
    All reachable labels (including ambiguous ones) count toward the
    worst case; unused labels do not. No probability law is assumed.

    This accepts only bounded fictional fixtures and returns counts, not
    a policy, assignments, likelihoods, actual observations or identities.
    No information is acquired, no consent inferred and no action authorized.
    """
    if type(worlds) is not tuple or type(possible_observations) is not tuple:
        raise TypeError("worlds and observation masks must be tuples")
    if not 1 <= len(worlds) <= MAX_WORLDS or len(possible_observations) != len(worlds):
        raise ValueError("one nonempty observation mask per world in a bounded family")
    for mask in possible_observations:
        if type(mask) is not int:
            raise TypeError("observation masks must be plain integers")
        if not 0 < mask < (1 << MAX_OBSERVATIONS):
            raise ValueError("empty or out-of-range observation mask")

    # Full validation also guards against inconsistent slot dimensions.
    overall = capacity_worlds(worlds, capacities)

    # Each reachable label has its own intersection, not the transitive
    # closure of overlapping supports. An overlapping world contributes
    # to every supported label, with no shared resource across alternatives.
    intersections: dict[int, tuple[int, ...]] = {}
    for graph, mask in zip(worlds, possible_observations, strict=True):
        for label in range(MAX_OBSERVATIONS):
            if mask & (1 << label):
                if label in intersections:
                    intersections[label] = tuple(
                        a & b for a, b in zip(intersections[label], graph, strict=True)
                    )
                else:
                    intersections[label] = graph
    counts = {
        capacity_bottleneck(graph, capacities).maximum_feasible_count
        for graph in intersections.values()
    }
    return ObservationConfusion(
        overall.common_maximum,
        min(counts),
        max(counts),
        overall.worst_world_maximum,
        overall.best_world_maximum,
        tuple(sorted(counts)),
    )
