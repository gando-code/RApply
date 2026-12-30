"""Nonanticipating cardinality diagnostics for explicitly fictional observations."""

from dataclasses import dataclass

from rapply.capacity_worlds import MAX_WORLDS, capacity_worlds


@dataclass(frozen=True, slots=True)
class ObservationPartition:
    """Aggregate optimal cardinalities; no class identifiers or assigned slots."""

    no_observation_maximum: int
    guaranteed_class_maximum: int
    best_class_maximum: int
    full_information_guarantee: int
    full_information_best: int
    attainable_class_maxima: tuple[int, ...]


def observation_partition(
    worlds: tuple[tuple[int, ...], ...],
    capacities: tuple[int, ...],
    classes: tuple[int, ...],
) -> ObservationPartition:
    """Compare capacity bounds with a supplied observation partition.

    A class label specifies which fictional worlds are indistinguishable at
    the hypothetical choice point. One assignment per class must be feasible
    in every world of that class; there are no shared constraints across
    mutually exclusive classes. Labels are opaque integers, not identities
    or assessed attributes. All worlds, capacities and labels are explicit.

    Class maxima are the maxima of common assignments in each class, not
    estimates of expected outcomes or all feasible sizes. The guarantee is
    the minimum of these maxima, not the minimum with full world knowledge.
    No observations are obtained, traits inferred, assignments returned,
    data requested, decisions made, or external actions authorized.
    """
    if type(classes) is not tuple:
        raise TypeError("classes must be a tuple")
    if type(worlds) is not tuple:
        raise TypeError("worlds must be a tuple")
    if not 1 <= len(worlds) <= MAX_WORLDS or len(classes) != len(worlds):
        raise ValueError("one label per world in a nonempty bounded family")
    for label in classes:
        if type(label) is not int:
            raise TypeError("class labels must be plain integers")
        if not 0 <= label < MAX_WORLDS:
            raise ValueError("class label outside fixture bound")

    # Validate the whole family, including shapes, before considering classes.
    overall = capacity_worlds(worlds, capacities)
    grouped: dict[int, list[tuple[int, ...]]] = {}
    for label, graph in zip(classes, worlds, strict=True):
        grouped.setdefault(label, []).append(graph)
    counts = {
        capacity_worlds(tuple(graphs), capacities).common_maximum for graphs in grouped.values()
    }
    return ObservationPartition(
        overall.common_maximum,
        min(counts),
        max(counts),
        overall.worst_world_maximum,
        overall.best_world_maximum,
        tuple(sorted(counts)),
    )
