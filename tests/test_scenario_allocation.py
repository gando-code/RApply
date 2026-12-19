"""Synthetic independent oracle for common scenario optima."""

import unittest
from collections import Counter
from dataclasses import replace
from itertools import combinations, product

from rapply.allocation import allocation_envelope
from rapply.scenario_allocation import CommonOptimumEnvelope, common_optimum_envelope


def subset_oracle(scenarios, capacity):
    """Enumerate feasible edge subsets, compute each optimum, intersect allocation sets."""
    pairs = [(c, j) for c, j, _ in scenarios[0]]
    feasible = []
    for n in range(len(pairs) + 1):
        for subset in combinations(pairs, n):
            if len({c for c, _ in subset}) != n:
                continue
            if any(k > capacity[j] for j, k in Counter(j for _, j in subset).items()):
                continue
            feasible.append(frozenset(subset))
    count = max(map(len, feasible))
    feasible = [chosen for chosen in feasible if len(chosen) == count]
    common = set(feasible)
    scores = []
    for edges in scenarios:
        utility = {(c, j): u for c, j, u in edges}
        totals = {chosen: sum(utility[pair] for pair in chosen) for chosen in feasible}
        best = max(totals.values())
        scores.append(best)
        common.intersection_update(chosen for chosen, value in totals.items() if value == best)
    if not common:
        return CommonOptimumEnvelope(count, tuple(scores), 0, (), (), (), ())
    pair_sets = [set(chosen) for chosen in common]
    candidate_sets = [{c for c, _ in chosen} for chosen in common]
    return CommonOptimumEnvelope(
        count,
        tuple(scores),
        len(common),
        tuple(sorted(set.union(*pair_sets))),
        tuple(sorted(set.intersection(*pair_sets))),
        tuple(sorted(set.union(*candidate_sets))),
        tuple(sorted(set.intersection(*candidate_sets))),
    )


class ScenarioAllocationTest(unittest.TestCase):
    def test_common_edge_does_not_imply_common_allocation(self):
        first = [("a", "x", 1), ("b", "y", 2), ("c", "y", 0)]
        second = [("a", "x", 1), ("b", "y", 0), ("c", "y", 2)]
        capacity = {"x": 1, "y": 1}
        # Naively intersecting the per-scenario possible edges leaves a pair,
        # even though no complete allocation is optimal in both worlds.
        overlap = set(allocation_envelope(first, capacity).possible_pairs) & set(
            allocation_envelope(second, capacity).possible_pairs
        )
        self.assertEqual(overlap, {("a", "x")})
        self.assertEqual(
            common_optimum_envelope([first, second], capacity),
            CommonOptimumEnvelope(2, (3, 3), 0, (), (), (), ()),
        )

    def test_three_worlds_pairwise_common_but_not_joint(self):
        worlds = [
            [("a", "j", 1), ("b", "j", 1), ("c", "j", 0)],
            [("a", "j", 0), ("b", "j", 1), ("c", "j", 1)],
            [("a", "j", 1), ("b", "j", 0), ("c", "j", 1)],
        ]
        for a, b in combinations(worlds, 2):
            self.assertEqual(
                common_optimum_envelope([a, b], {"j": 1}).common_optimal_allocations, 1
            )
        self.assertEqual(common_optimum_envelope(worlds, {"j": 1}).common_optimal_allocations, 0)

    def test_all_small_graphs_against_subset_oracle(self):
        pairs = list(product(("a", "b"), ("x", "y")))
        cases = 0
        states = (None, (-1, -1), (-1, 1), (1, -1), (1, 1))
        for weights in product(states, repeat=4):
            scenarios = [
                [(c, j, w[i]) for (c, j), w in zip(pairs, weights, strict=True) if w is not None]
                for i in range(2)
            ]
            for x, y in product(range(3), repeat=2):
                capacity = {"x": x, "y": y}
                actual = common_optimum_envelope(scenarios, capacity)
                self.assertEqual(actual, subset_oracle(scenarios, capacity))
                self.assertEqual(
                    common_optimum_envelope([e[::-1] for e in scenarios[::-1]], capacity),
                    replace(actual, scenario_best_scores=actual.scenario_best_scores[::-1]),
                )
                cases += 1
        self.assertEqual(cases, 5625)

    def test_single_and_repeated_worlds_preserve_ties(self):
        edges = [(c, j, -1) for c, j in product(("a", "b"), ("x", "y"))]
        capacity = {"x": 1, "y": 1}
        for n in (1, 4):
            self.assertEqual(
                common_optimum_envelope([edges] * n, capacity),
                CommonOptimumEnvelope(
                    2, (-2,) * n, 2, tuple((c, j) for c, j, _ in edges), (), ("a", "b"), ("a", "b")
                ),
            )

    def test_relabeling_and_constant_shift(self):
        worlds = [
            [("a", "x", 1), ("b", "x", 1), ("c", "y", 0)],
            [("a", "x", 2), ("b", "x", 0), ("c", "y", -1)],
        ]
        original = common_optimum_envelope(worlds, {"x": 1, "y": 1})
        self.assertEqual(original.common_optimal_allocations, 1)
        self.assertEqual(original.mandatory_pairs, (("a", "x"), ("c", "y")))
        candidates = {"a": "zzz", "b": "yyy", "c": "aaa"}
        jobs = {"x": "second", "y": "first"}
        changed = [
            [(candidates[c], jobs[j], 3 * score + 7) for c, j, score in edges] for edges in worlds
        ]
        relabeled = common_optimum_envelope(changed, {"second": 1, "first": 1})
        self.assertEqual(relabeled.count, original.count)
        self.assertEqual(relabeled.common_optimal_allocations, 1)
        self.assertEqual(
            relabeled.scenario_best_scores, tuple(3 * s + 14 for s in original.scenario_best_scores)
        )
        self.assertEqual(
            set(relabeled.mandatory_pairs),
            {(candidates[c], jobs[j]) for c, j in original.mandatory_pairs},
        )
        self.assertEqual(
            set(relabeled.possible_pairs),
            {(candidates[c], jobs[j]) for c, j in original.possible_pairs},
        )
        self.assertEqual(
            set(relabeled.mandatory_candidates),
            {candidates[c] for c in original.mandatory_candidates},
        )
        self.assertEqual(
            set(relabeled.possible_candidates),
            {candidates[c] for c in original.possible_candidates},
        )

    def test_empty_allocation_is_a_joint_optimum(self):
        self.assertEqual(
            common_optimum_envelope([[], []], {}),
            CommonOptimumEnvelope(0, (0, 0), 1, (), (), (), ()),
        )
        worlds = [[("a", "x", -1)], [("a", "x", 2)]]
        self.assertEqual(
            common_optimum_envelope(worlds, {"x": 0}),
            CommonOptimumEnvelope(0, (0, 0), 1, (), (), (), ()),
        )

    def test_bound_and_rejection(self):
        edges = [(f"c{i:02}", "j", 1) for i in range(12)]
        result = common_optimum_envelope([edges] * 4, {"j": 1})
        self.assertEqual(result.common_optimal_allocations, 12)
        invalid = [
            ([], {}),
            ([[]] * 5, {}),
            ([edges + [("extra", "j", 1)]], {"j": 1}),
            ([[("a", "x", 1)], []], {"x": 1}),
            ([[("a", "x", 1)], [("a", "y", 1)]], {"x": 1, "y": 1}),
            ([[("a", "x", 1), ("a", "x", 2)]], {"x": 1}),
            ([[("a", "x", True)]], {"x": 1}),
            ([[("a", "x", 1)]], {"x": True}),
            ([[("a", "x", 1)]], {}),
        ]
        for worlds, capacity in invalid:
            with self.subTest(worlds=worlds, capacity=capacity), self.assertRaises(ValueError):
                common_optimum_envelope(worlds, capacity)


if __name__ == "__main__":
    unittest.main()
