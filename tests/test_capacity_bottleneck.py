"""Independent slot-assignment checks of the finite structural diagnostic."""

import unittest
from itertools import combinations, product

from rapply.allocation import allocation_envelope
from rapply.capacity_bottleneck import CapacityBottleneck, capacity_bottleneck


def oracle(neighborhoods: tuple[int, ...], capacities: tuple[int, ...]) -> CapacityBottleneck:
    """Enumerate injective assignments to distinct replicated right slots."""
    slots = tuple(j for j, count in enumerate(capacities) for _ in range(count))

    def max_covered(left: tuple[int, ...], used: frozenset[int] = frozenset()) -> int:
        if not left:
            return 0
        best = max_covered(left[1:], used)
        for index, right in enumerate(slots):
            if index not in used and left[0] & (1 << right):
                best = max(best, 1 + max_covered(left[1:], used | {index}))
        return best

    size = len(neighborhoods)
    covered = max_covered(neighborhoods)
    deficit = size - covered
    # A subset's own unmatched count can establish maximal obstruction.
    # Independent of the implementation's neighborhood-union arithmetic.
    smallest = (
        next(
            (
                k
                for k in range(1, size + 1)
                if any(
                    k - max_covered(subset) == deficit for subset in combinations(neighborhoods, k)
                )
            ),
            None,
        )
        if deficit
        else None
    )
    return CapacityBottleneck(deficit, covered, smallest)


class CapacityBottleneckTests(unittest.TestCase):
    def test_exhaustive_three_by_three(self):
        for neighborhoods in product(range(8), repeat=3):
            for capacities in product(range(3), repeat=3):
                with self.subTest(neighborhoods=neighborhoods, capacities=capacities):
                    self.assertEqual(
                        capacity_bottleneck(neighborhoods, capacities),
                        oracle(neighborhoods, capacities),
                    )

    def test_every_small_dimension(self):
        for left in range(3):
            for right in range(3):
                for neighborhoods in product(range(1 << right), repeat=left):
                    for capacities in product(range(3), repeat=right):
                        self.assertEqual(
                            capacity_bottleneck(neighborhoods, capacities),
                            oracle(neighborhoods, capacities),
                        )

    def test_existing_allocation_cardinality(self):
        for masks in product(range(4), repeat=2):
            for capacities in product(range(3), repeat=2):
                edges = [
                    (f"left-{i}", f"right-{j}", 0)
                    for i, mask in enumerate(masks)
                    for j in range(2)
                    if mask & (1 << j)
                ]
                envelope = allocation_envelope(
                    edges, {f"right-{j}": capacity for j, capacity in enumerate(capacities)}
                )
                self.assertEqual(
                    capacity_bottleneck(masks, capacities).maximum_feasible_count,
                    envelope.count,
                )

    def test_congestion_despite_total_capacity_and_no_isolates(self):
        self.assertEqual(capacity_bottleneck((1, 1, 6), (1, 1, 1)), CapacityBottleneck(1, 2, 2))
        # Both slots have a path; a shared multi-capacity destination counts twice.
        self.assertEqual(capacity_bottleneck((1, 1), (2,)), CapacityBottleneck(0, 2, None))
        # A zero-degree slot is explicit rather than dropped from the denominator.
        self.assertEqual(capacity_bottleneck((0, 1), (1,)), CapacityBottleneck(1, 1, 1))
        # Surplus capacity elsewhere does not remove an isolated-slot deficit.
        self.assertEqual(capacity_bottleneck((1, 1, 0), (2,)), CapacityBottleneck(1, 2, 1))

    def test_symmetry_and_monotonicity(self):
        for masks in product(range(4), repeat=3):
            for capacities in product(range(3), repeat=2):
                actual = capacity_bottleneck(masks, capacities)
                self.assertEqual(actual, capacity_bottleneck(masks[::-1], capacities))
                swapped = tuple(((m & 1) << 1) | ((m & 2) >> 1) for m in masks)
                self.assertEqual(actual, capacity_bottleneck(swapped, capacities[::-1]))
                for i in range(3):
                    expanded = masks[:i] + (masks[i] | 1,) + masks[i + 1 :]
                    self.assertLessEqual(
                        capacity_bottleneck(expanded, capacities).maximum_shortfall,
                        actual.maximum_shortfall,
                    )
                increased = (capacities[0] + 1, capacities[1])
                self.assertLessEqual(
                    capacity_bottleneck(masks, increased).maximum_shortfall,
                    actual.maximum_shortfall,
                )

    def test_empty_boundaries_and_maximum_fixture(self):
        self.assertEqual(capacity_bottleneck((), ()), CapacityBottleneck(0, 0, None))
        self.assertEqual(capacity_bottleneck((0, 0), ()), CapacityBottleneck(2, 0, 2))
        self.assertEqual(capacity_bottleneck((1, 1), (0,)), CapacityBottleneck(2, 0, 2))
        self.assertEqual(
            capacity_bottleneck((4095,) * 12, (12,) * 12), CapacityBottleneck(0, 12, None)
        )
        self.assertEqual(capacity_bottleneck((1,) * 12, (1,) * 12), CapacityBottleneck(11, 1, 12))

    def test_invalid_input(self):
        for masks, capacities in (
            ((True,), (1,)),
            ((1,), (True,)),
            ((1.0,), (1,)),
            ((1,), (1.0,)),
            ([1], (1,)),
            ((1,), [1]),
            ((-1,), (1,)),
            ((2,), (1,)),
            ((1,), ()),
            ((1,), (-1,)),
            ((1,), (13,)),
            ((0,) * 13, ()),
            ((), (0,) * 13),
        ):
            with (
                self.subTest(masks=masks, capacities=capacities),
                self.assertRaises((TypeError, ValueError)),
            ):
                capacity_bottleneck(masks, capacities)
