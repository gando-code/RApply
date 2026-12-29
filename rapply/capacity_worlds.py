"""Bounded cardinality diagnostics for jointly constrained fictional graph worlds."""

from dataclasses import dataclass

from rapply.capacity_bottleneck import capacity_bottleneck

MAX_SIDE = 6
MAX_WORLDS = 64


@dataclass(frozen=True, slots=True)
class CapacityWorlds:
    """Aggregate mathematical counts, not an assignment, approval or prediction."""

    common_maximum: int
    worst_world_maximum: int
    best_world_maximum: int
    union_maximum: int
    attainable_maximum_counts: tuple[int, ...]


def capacity_worlds(
    worlds: tuple[tuple[int, ...], ...], capacities: tuple[int, ...]
) -> CapacityWorlds:
    """Compare exact cardinality maxima over explicitly supplied fictional worlds.

    Each world has the same ordered fictional slots and fixed capacities.
    Each left slot can occupy at most one right slot or remain unmatched.
    The common maximum is achievable by a single assignment feasible in
    every listed world. The worst-world maximum instead permits a different
    assignment per world, as if the topology were known before choosing.
    The union maximum may be unattainable in every listed world.
    Attainable counts are distinct world-specific maxima, not probabilities
    or all feasible assignment sizes. Repetition adds no weight.

    No real consent, completeness of the supplied family, availability,
    preference, identity, allocation decision or permission is inferred.
    """
    if type(worlds) is not tuple or type(capacities) is not tuple:
        raise TypeError("worlds and capacities must be tuples")
    if not 1 <= len(worlds) <= MAX_WORLDS:
        raise ValueError("nonempty bounded world family required")
    if type(worlds[0]) is not tuple:
        raise TypeError("worlds must contain tuples")
    left = len(worlds[0])
    if max(left, len(capacities)) > MAX_SIDE:
        raise ValueError("small world fixture bound")

    counts = set()
    common = list(worlds[0])
    union = [0] * left
    for graph in worlds:
        if type(graph) is not tuple:
            raise TypeError("worlds must contain tuples")
        if len(graph) != left:
            raise ValueError("left dimensions differ")
        # Validate each world before combining masks. The helper rejects
        # non-plain integers, out-of-range masks and invalid capacities.
        counts.add(capacity_bottleneck(graph, capacities).maximum_feasible_count)
        for i, mask in enumerate(graph):
            common[i] &= mask
            union[i] |= mask

    return CapacityWorlds(
        capacity_bottleneck(tuple(common), capacities).maximum_feasible_count,
        min(counts),
        max(counts),
        capacity_bottleneck(tuple(union), capacities).maximum_feasible_count,
        tuple(sorted(counts)),
    )
