"""Synthetic stability counterexamples and independent finite oracles."""

import unittest
from itertools import combinations, permutations, product

from rapply.core import allocate
from rapply.ordinal_stability import BlockingPairAudit, audit_blocking_pairs


def feasible_subsets(ranks, capacity):
    for n in range(len(ranks) + 1):
        for subset in combinations(ranks, n):
            if len({c for c, _ in subset}) != n:
                continue
            if all(sum(j == target for _, j in subset) <= cap for target, cap in capacity.items()):
                yield subset


def displacement_oracle(ranks, capacity, matching):
    """Check each concrete replacement or vacancy, not the worst-tier shortcut."""
    witnesses = [set(), set(), set()]
    for pair in set(ranks) - set(matching):
        c, j = pair
        old = next((edge for edge in matching if edge[0] == c), None)
        occupants = [edge for edge in matching if edge[1] == j]
        removals = [None] if len(occupants) < capacity[j] else occupants
        for victim in removals:
            left = 1 if old is None else ranks[old][0] - ranks[pair][0]
            right = 1 if victim is None else ranks[victim][1] - ranks[pair][1]
            for k, condition in enumerate(
                (
                    left > 0 and right > 0,
                    min(left, right) >= 0 and max(left, right) > 0,
                    min(left, right) >= 0,
                )
            ):
                if condition:
                    witnesses[k].add(pair)
    return BlockingPairAudit(*(tuple(sorted(group)) for group in witnesses))


def strict_refinements(ranks):
    """Enumerate strict tie refinements for complete 2x2 unit-capacity markets."""
    parties = [(side, label) for side, labels in enumerate(("ab", "xy")) for label in labels]
    options = []
    for side, label in parties:
        edges = [pair for pair in ranks if pair[side] == label]
        options.append(
            [
                order
                for order in permutations(edges)
                if [ranks[p][side] for p in order] == sorted(ranks[p][side] for p in edges)
            ]
        )
    for orders in product(*options):
        tiers = {pair: [0, 0] for pair in ranks}
        for (side, _), order in zip(parties, orders, strict=True):
            for i, pair in enumerate(order):
                tiers[pair][side] = i
        yield {pair: tuple(tier) for pair, tier in tiers.items()}


class OrdinalStabilityTest(unittest.TestCase):
    def test_maximum_cardinality_can_have_strict_block(self):
        ranks = {("a", "x"): (1, 0), ("a", "y"): (0, 0), ("b", "y"): (0, 1)}
        capacity = {"x": 1, "y": 1}
        baseline = allocate([(c, j, 1) for c, j in ranks], capacity)
        chosen = tuple((c, j) for c, j, _ in baseline["introductions"])
        self.assertEqual(baseline["count"], 2)
        result = audit_blocking_pairs(ranks, capacity, chosen)
        self.assertEqual(result.weak_blocks, (("a", "y"),))
        self.assertEqual(result.weak_blocks, result.super_blocks)
        self.assertFalse(audit_blocking_pairs(ranks, capacity, (("a", "y"),)).super_blocks)

    def test_explicit_ties_distinguish_three_notions(self):
        cap = {"x": 1, "y": 1}
        ranks = {("a", "x"): (0, 0), ("a", "y"): (0, 0), ("b", "y"): (0, 0)}
        chosen = (("a", "x"), ("b", "y"))
        self.assertEqual(
            audit_blocking_pairs(ranks, cap, chosen), BlockingPairAudit((), (), (("a", "y"),))
        )
        ranks[("b", "y")] = (0, 1)
        self.assertEqual(
            audit_blocking_pairs(ranks, cap, chosen),
            BlockingPairAudit((), (("a", "y"),), (("a", "y"),)),
        )

    def test_capacity_vacancy_and_worst_occupant(self):
        ranks = {("a", "x"): (0, 0), ("b", "x"): (0, 2), ("c", "x"): (0, 1)}
        chosen = (("a", "x"), ("b", "x"))
        self.assertEqual(audit_blocking_pairs(ranks, {"x": 2}, chosen).weak_blocks, (("c", "x"),))
        self.assertEqual(audit_blocking_pairs(ranks, {"x": 3}, chosen).weak_blocks, (("c", "x"),))
        self.assertEqual(audit_blocking_pairs(ranks, {"x": 0}, ()), BlockingPairAudit((), (), ()))

    def test_all_small_graphs_against_displacement_oracle(self):
        pairs = tuple(product("ab", "xy"))
        states = (None, *product(range(2), repeat=2))
        markets = cases = 0
        for values in product(states, repeat=4):
            ranks = {
                pair: tier for pair, tier in zip(pairs, values, strict=True) if tier is not None
            }
            for slots in product(range(3), repeat=2):
                capacity = dict(zip("xy", slots, strict=True))
                markets += 1
                for chosen in feasible_subsets(ranks, capacity):
                    expected = displacement_oracle(ranks, capacity, chosen)
                    actual = audit_blocking_pairs(ranks, capacity, chosen)
                    self.assertEqual(actual, expected, (ranks, capacity, chosen))
                    reversed_ranks = dict(reversed(tuple(ranks.items())))
                    self.assertEqual(
                        audit_blocking_pairs(reversed_ranks, capacity, chosen[::-1]), actual
                    )
                    self.assertLessEqual(set(actual.weak_blocks), set(actual.strong_blocks))
                    self.assertLessEqual(set(actual.strong_blocks), set(actual.super_blocks))
                    cases += 1
        self.assertEqual(markets, 5625)
        # Empty + one-edge + same-job two-edge + distinct-job two-edge allocations.
        self.assertEqual(cases, 5625 + 12000 + 2400 + 3200)

    def test_super_witnesses_equal_union_over_strict_refinements(self):
        pairs = tuple(product("ab", "xy"))
        capacity = {"x": 1, "y": 1}
        cases = 0
        for values in product(tuple(product(range(2), repeat=2)), repeat=4):
            ranks = dict(zip(pairs, values, strict=True))
            refinements = list(strict_refinements(ranks))
            for chosen in feasible_subsets(ranks, capacity):
                strict_union = {
                    edge
                    for refinement in refinements
                    for edge in displacement_oracle(refinement, capacity, chosen).weak_blocks
                }
                self.assertEqual(
                    set(audit_blocking_pairs(ranks, capacity, chosen).super_blocks), strict_union
                )
                cases += 1
        self.assertEqual(cases, 1792)

    def test_ordinal_relabeling_does_not_change_results(self):
        ranks = {("a", "x"): (1, 1), ("a", "y"): (1, 0), ("b", "y"): (0, 1)}
        cap = {"x": 1, "y": 1}
        chosen = (("a", "x"), ("b", "y"))
        transformed = {pair: (left * 5 + 7, right * 2 + 1) for pair, (left, right) in ranks.items()}
        self.assertEqual(
            audit_blocking_pairs(ranks, cap, chosen), audit_blocking_pairs(transformed, cap, chosen)
        )

    def test_invalid_snapshot_fails_closed(self):
        ranks = {("a", "x"): (0, 0), ("a", "y"): (0, 0), ("b", "x"): (0, 0)}
        cap = {"x": 1, "y": 1}
        for bad_tier in ((0, None), (True, 1), (-1, 0), (0,), (0, 1.5)):
            with self.subTest(bad_tier=bad_tier), self.assertRaises(ValueError):
                audit_blocking_pairs({("a", "x"): bad_tier}, cap, ())
        for bad_mask in (
            (("a", "x"), ("a", "y")),
            (("a", "x"), ("b", "x")),
            (("b", "y"),),
            (("a", "x"), ("a", "x")),
        ):
            with self.subTest(bad_mask=bad_mask), self.assertRaises(ValueError):
                audit_blocking_pairs(ranks, cap, bad_mask)
        for bad_cap in ({"x": True, "y": 1}, {"x": 1}, {"x": -1, "y": 1}):
            with self.subTest(bad_cap=bad_cap), self.assertRaises(ValueError):
                audit_blocking_pairs(ranks, bad_cap, ())
        with self.assertRaises(ValueError):
            audit_blocking_pairs({(str(i), "x"): (0, 0) for i in range(19)}, cap, ())
        self.assertEqual(audit_blocking_pairs({}, {}, ()), BlockingPairAudit((), (), ()))


if __name__ == "__main__":
    unittest.main()
