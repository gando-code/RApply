"""Optional erasure sensitivity for bounded fictional observation relations."""

from dataclasses import dataclass

from rapply.capacity_worlds import capacity_worlds
from rapply.observation_confusion import MAX_OBSERVATIONS, observation_confusion


@dataclass(frozen=True, slots=True)
class ObservationErasure:
    """Aggregate feasibility counts, not a decision or inference about missing data."""

    no_observation_maximum: int
    original_guarantee: int
    erasure_maximum: int | None
    guarantee_with_erasure: int
    best_with_erasure: int
    guarantee_loss: int
    attainable_observation_maxima: tuple[int, ...]


def observation_erasure(
    worlds: tuple[tuple[int, ...], ...],
    capacities: tuple[int, ...],
    possible_observations: tuple[int, ...],
    erasable_labels: int,
) -> ObservationErasure:
    """Add one distinct unavailable outcome to the supplied relation.

    Each reachable label included in erasable_labels may emit either its
    original label or the same distinguished erasure symbol. The support
    of that symbol consists of every world with at least one erasable
    label. Original observations remain possible even in those worlds.
    Scope zero or a mask disjoint from all reachable labels means no
    erasure outcome. No probabilities, history, or cross-label capacity
    constraints are assumed.

    The symbol is separate from the 64 available original label bits.
    It is not an observed refusal, negative evidence, identity, or
    consent. No assignments, requests for information, or actions result.
    """
    if type(erasable_labels) is not int:
        raise TypeError("erasure scope must be a plain integer mask")
    if not 0 <= erasable_labels < (1 << MAX_OBSERVATIONS):
        raise ValueError("erasure scope outside fixture bound")

    original = observation_confusion(worlds, capacities, possible_observations)
    support = tuple(
        graph
        for graph, mask in zip(worlds, possible_observations, strict=True)
        if mask & erasable_labels
    )
    unavailable = capacity_worlds(support, capacities).common_maximum if support else None
    maxima = set(original.attainable_observation_maxima)
    if unavailable is not None:
        maxima.add(unavailable)
    guarantee = min(maxima)
    return ObservationErasure(
        original.no_observation_maximum,
        original.guaranteed_observation_maximum,
        unavailable,
        guarantee,
        max(maxima),
        original.guaranteed_observation_maximum - guarantee,
        tuple(sorted(maxima)),
    )
