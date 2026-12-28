"""Exact sensitivity to unresolved paths in small fictional capacity graphs."""

from dataclasses import dataclass
from itertools import combinations

from rapply.capacity_bottleneck import capacity_bottleneck

MAX_SIDE = 6
MAX_UNRESOLVED = 10


@dataclass(frozen=True, slots=True)
class CapacityUncertainty:
    """Aggregate hypothetical counts, never an assignment or approval."""

    confirmed_maximum: int
    optimistic_maximum: int
    minimum_favorable_resolutions: int


def capacity_uncertainty(
    confirmed: tuple[int, ...], possible: tuple[int, ...], capacities: tuple[int, ...]
) -> CapacityUncertainty:
    """Bound maximum coverage over all completions of a nested fictional graph.

    Equal-size tuples of bitmasks describe definite and potentially feasible
    paths, respectively. Possible must include confirmed. An unresolved path
    is not consent, a verified claim, or authority to seek it. Capacities are
    held fixed. Each fictional left slot can occupy at most one right slot.

    The third count is the smallest number of unresolved paths whose inclusion
    could attain the optimistic maximum, not the number of inquiries required,
    expected outcomes, or a suggested subset. Completions here are independent
    set choices, not a model of joint constraints, probabilities or preferences.
    """
    if type(confirmed) is not tuple or type(possible) is not tuple or type(capacities) is not tuple:
        raise TypeError("fixture inputs must be tuples")
    if len(confirmed) != len(possible):
        raise ValueError("left dimensions differ")
    if max(len(confirmed), len(capacities)) > MAX_SIDE:
        raise ValueError("small uncertainty fixture bound")

    lower = capacity_bottleneck(confirmed, capacities).maximum_feasible_count
    upper = capacity_bottleneck(possible, capacities).maximum_feasible_count
    if any(c & ~p for c, p in zip(confirmed, possible, strict=True)):
        raise ValueError("possible graph must contain confirmed graph")

    unresolved = tuple(
        (i, 1 << j)
        for i, (c, p) in enumerate(zip(confirmed, possible, strict=True))
        for j in range(len(capacities))
        if (p ^ c) & (1 << j)
    )
    if len(unresolved) > MAX_UNRESOLVED:
        raise ValueError("too many unresolved paths")
    if lower == upper:
        return CapacityUncertainty(lower, upper, 0)

    # Adding one path can increase maximum cardinality by at most one;
    # start from that lower bound, but do not assume the gap is tight.
    for size in range(upper - lower, len(unresolved) + 1):
        for included in combinations(unresolved, size):
            graph = list(confirmed)
            for i, bit in included:
                graph[i] |= bit
            if capacity_bottleneck(tuple(graph), capacities).maximum_feasible_count == upper:
                return CapacityUncertainty(lower, upper, size)

    raise RuntimeError("full possible graph must attain its own maximum")
