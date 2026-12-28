"""Independent assignment and completion checks for fictional nested graphs."""

import unittest
from itertools import product

from rapply.capacity_uncertainty import CapacityUncertainty, capacity_uncertainty


def direct_oracle(confirmed, possible, capacities):
    """Recursively enumerate feasible choices; count unresolved paths in each."""
    lower = 0
    best = (0, 0)  # coverage, negative unresolved paths used

    def visit(i, remaining, count, uncertain):
        nonlocal lower, best
        if i == len(confirmed):
            if uncertain == 0:
                lower = max(lower, count)
            best = max(best, (count, -uncertain))
            return
        visit(i + 1, remaining, count, uncertain)
        for j, available in enumerate(remaining):
            if available > 0 and possible[i] & (1 << j):
                next_remaining = remaining[:j] + (available - 1,) + remaining[j + 1 :]
                visit(
                    i + 1,
                    next_remaining,
                    count + 1,
                    uncertain + int(not (confirmed[i] & (1 << j))),
                )

    visit(0, capacities, 0, 0)
    return CapacityUncertainty(lower, best[0], -best[1])


def nested_graphs(left, right):
    """States 0 absent, 1 possible-only, 2 confirmed (and possible)."""
    for states in product(range(3), repeat=left * right):
        confirmed = tuple(
            sum(1 << j for j in range(right) if states[i * right + j] == 2) for i in range(left)
        )
        possible = tuple(
            sum(1 << j for j in range(right) if states[i * right + j] > 0) for i in range(left)
        )
        yield confirmed, possible


class CapacityUncertaintyTests(unittest.TestCase):
    def test_exhaustive_rectangles(self):
        for left, right in ((2, 3), (3, 2)):
            for confirmed, possible in nested_graphs(left, right):
                for capacities in product(range(3), repeat=right):
                    self.assertEqual(
                        capacity_uncertainty(confirmed, possible, capacities),
                        direct_oracle(confirmed, possible, capacities),
                        (confirmed, possible, capacities),
                    )

    def test_every_completion_two_by_two(self):
        for confirmed, possible in nested_graphs(2, 2):
            for capacities in product(range(3), repeat=2):
                observed = []
                for a, b in product(range(4), repeat=2):
                    graph = (a, b)
                    if any(
                        c & ~g or g & ~p for c, g, p in zip(confirmed, graph, possible, strict=True)
                    ):
                        continue
                    count = direct_oracle(graph, graph, capacities).confirmed_maximum
                    resolved = sum(
                        (g ^ c).bit_count() for g, c in zip(graph, confirmed, strict=True)
                    )
                    observed.append((count, resolved))
                result = capacity_uncertainty(confirmed, possible, capacities)
                lo, hi = min(c for c, _ in observed), max(c for c, _ in observed)
                self.assertEqual({c for c, _ in observed}, set(range(lo, hi + 1)))
                self.assertEqual(
                    result,
                    CapacityUncertainty(lo, hi, min(n for c, n in observed if c == hi)),
                )

    def test_reallocation_counterexample(self):
        # One extra covered slot can require two favorable path resolutions.
        self.assertEqual(capacity_uncertainty((1, 0), (3, 1), (1, 1)), CapacityUncertainty(1, 2, 2))
        # Extra possible paths do not imply extra coverage.
        self.assertEqual(capacity_uncertainty((1, 1), (3, 3), (1, 0)), CapacityUncertainty(1, 1, 0))

    def test_permutation_and_expanded_confirmed(self):
        for confirmed, possible in nested_graphs(3, 2):
            capacities = (1, 2)
            actual = capacity_uncertainty(confirmed, possible, capacities)
            self.assertEqual(
                actual, capacity_uncertainty(confirmed[::-1], possible[::-1], capacities)
            )

            def swapped(masks):
                return tuple(((m & 1) << 1) | ((m & 2) >> 1) for m in masks)

            self.assertEqual(
                actual,
                capacity_uncertainty(swapped(confirmed), swapped(possible), capacities[::-1]),
            )
            increased = (possible[0], *confirmed[1:])
            updated = capacity_uncertainty(increased, possible, capacities)
            self.assertGreaterEqual(updated.confirmed_maximum, actual.confirmed_maximum)
            self.assertEqual(updated.optimistic_maximum, actual.optimistic_maximum)
            self.assertLessEqual(
                updated.minimum_favorable_resolutions, actual.minimum_favorable_resolutions
            )

    def test_empty_and_boundary(self):
        self.assertEqual(capacity_uncertainty((), (), ()), CapacityUncertainty(0, 0, 0))
        self.assertEqual(capacity_uncertainty((0, 0), (0, 0), ()), CapacityUncertainty(0, 0, 0))
        self.assertEqual(
            capacity_uncertainty((0,) * 6, (1, 2, 4, 8, 16, 32), (12,) * 6),
            CapacityUncertainty(0, 6, 6),
        )
        # Maximum unresolved bound: one path per slot plus four redundant paths.
        self.assertEqual(
            capacity_uncertainty((0,) * 6, (3, 6, 12, 24, 16, 32), (1,) * 6),
            CapacityUncertainty(0, 6, 6),
        )

    def test_reject_invalid(self):
        for args in (
            ((1,), (0,), (1,)),
            ((1,), (2,), (1, 1)),
            ((True,), (1,), (1,)),
            ((0,), (True,), (1,)),
            ((0,), (1,), (True,)),
            ((0,), (1,), (13,)),
            ((0,), (-1,), (1,)),
            ((0,), (2,), (1,)),
            ((0,), (), (1,)),
            ([0], (1,), (1,)),
            ((0,), [1], (1,)),
            ((0,), (1,), [1]),
            ((0,) * 7, (0,) * 7, ()),
            ((), (), (0,) * 7),
            ((0, 0), (63, 63), (1,) * 6),
            ((0, 0), (63, 63), (0,) * 6),
        ):
            with self.subTest(args=args), self.assertRaises((TypeError, ValueError)):
                capacity_uncertainty(*args)
