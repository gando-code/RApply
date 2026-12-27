"""Finite structural capacity audit for fictional opportunity graphs only.

Counts only: no applicant data, selected assignments, proposal, or action API.
"""

from dataclasses import dataclass

MAX_LEFT = 12
MAX_RIGHT = 12
MAX_CAPACITY = 12


@dataclass(frozen=True, slots=True)
class CapacityBottleneck:
    """Aggregate structural bounds, not a recommendation or decision."""

    maximum_shortfall: int
    maximum_feasible_count: int
    smallest_bottleneck_size: int | None


def capacity_bottleneck(
    neighborhoods: tuple[int, ...], capacities: tuple[int, ...]
) -> CapacityBottleneck:
    """Calculate exact cardinality deficit for one complete fictional snapshot.

    Each left slot has a right-neighborhood bitmask (zero is allowed).
    Each right slot has an integer capacity. The graph is an explicit
    hypothesis of available, mutually acceptable paths; absence is not a
    judgment of anyone's qualifications or willingness to participate.
    Each left slot can occupy at most one right slot, or remain unmatched.
    A positive deficit means some subset has insufficient combined capacity;
    return only the size of its smallest maximally deficient subset, not IDs.
    """
    if type(neighborhoods) is not tuple or type(capacities) is not tuple:
        raise TypeError("neighborhoods and capacities must be tuples")
    if len(neighborhoods) > MAX_LEFT or len(capacities) > MAX_RIGHT:
        raise ValueError("small research fixture bounds")
    for capacity in capacities:
        if type(capacity) is not int:
            raise TypeError("capacity must be a plain integer")
        if not 0 <= capacity <= MAX_CAPACITY:
            raise ValueError("invalid capacity")
    limit = 1 << len(capacities)
    for mask in neighborhoods:
        if type(mask) is not int:
            raise TypeError("neighborhood must be a plain integer")
        if not 0 <= mask < limit:
            raise ValueError("neighborhood outside fixture")

    worst = 0
    smallest = None
    for group in range(1, 1 << len(neighborhoods)):
        reachable = 0
        for i, mask in enumerate(neighborhoods):
            if group & (1 << i):
                reachable |= mask
        available = sum(capacity for j, capacity in enumerate(capacities) if reachable & (1 << j))
        size = group.bit_count()
        deficit = size - available
        if deficit > worst:
            worst, smallest = deficit, size
        elif deficit == worst and deficit > 0 and smallest is not None:
            smallest = min(smallest, size)
    return CapacityBottleneck(worst, len(neighborhoods) - worst, smallest)
