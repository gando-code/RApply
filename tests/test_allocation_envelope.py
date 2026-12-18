"""Independent subset oracle and synthetic metamorphic tests."""

import unittest
from collections import Counter
from itertools import combinations, permutations, product

from rapply.allocation import AllocationEnvelope, allocation_envelope
from rapply.core import allocate


def subset_oracle(edges, capacity):
    """Enumerate edge subsets (not candidate assignments)."""
    feasible = []
    for size in range(len(edges) + 1):
        for subset in combinations(edges, size):
            if len({e[0] for e in subset}) != size:
                continue
            if any(n > capacity[j] for j, n in Counter(e[1] for e in subset).items()):
                continue
            feasible.append(((size, sum(e[2] for e in subset)), {(e[0], e[1]) for e in subset}))
    best = max(score for score, _ in feasible)
    optima = [pairs for score, pairs in feasible if score == best]
    persons = [{c for c, _ in pairs} for pairs in optima]
    return AllocationEnvelope(
        *best,
        len(optima),
        tuple(sorted(set.union(*optima))),
        tuple(sorted(set.intersection(*optima))),
        tuple(sorted(set.union(*persons))),
        tuple(sorted(set.intersection(*persons))),
    )


class AllocationEnvelopeTest(unittest.TestCase):
    def test_baseline_permutation_counterexample(self):
        edges = [("a", "j", 1), ("b", "j", 1)]
        self.assertNotEqual(
            allocate(edges, {"j": 1})["introductions"],
            allocate(edges[::-1], {"j": 1})["introductions"],
        )
        expected = AllocationEnvelope(1, 1, 2, (("a", "j"), ("b", "j")), (), ("a", "b"), ())
        self.assertEqual(allocation_envelope(edges, {"j": 1}), expected)
        self.assertEqual(allocation_envelope(edges[::-1], {"j": 1}), expected)

    def test_every_permutation_in_tied_two_by_two(self):
        edges = [(c, j, 1) for c in ("a", "b") for j in ("x", "y")]
        expected = AllocationEnvelope(
            2,
            2,
            2,
            (("a", "x"), ("a", "y"), ("b", "x"), ("b", "y")),
            (),
            ("a", "b"),
            ("a", "b"),
        )
        for order in permutations(edges):
            self.assertEqual(allocation_envelope(list(order), {"x": 1, "y": 1}), expected)

    def test_exhaustive_small_graphs_against_independent_oracle(self):
        pairs = list(product(("a", "b"), ("x", "y")))
        cases = 0
        for utilities in product((None, -1, 0, 1), repeat=len(pairs)):
            edges = [(c, j, u) for (c, j), u in zip(pairs, utilities, strict=True) if u is not None]
            for x, y in product(range(3), repeat=2):
                capacity = {"x": x, "y": y}
                result = allocation_envelope(edges, capacity)
                self.assertEqual(result, subset_oracle(edges, capacity))
                baseline = allocate(edges, capacity)
                self.assertEqual(
                    (result.count, result.score), (baseline["count"], baseline["score"])
                )
                self.assertEqual(result, allocation_envelope(edges[::-1], capacity))
                cases += 1
        self.assertEqual(cases, 2304)

    def test_relabeling_does_not_break_ties(self):
        edges = [("a", "x", 4), ("b", "x", 4), ("c", "y", 2)]
        first = allocation_envelope(edges, {"x": 1, "y": 1})
        rename_c = {"a": "zzz", "b": "aaa", "c": "mmm"}
        rename_j = {"x": "second", "y": "first"}
        relabeled = [(rename_c[c], rename_j[j], u) for c, j, u in edges]
        second = allocation_envelope(relabeled[::-1], {"second": 1, "first": 1})
        self.assertEqual((first.count, first.score, first.optimal_allocations), (2, 6, 2))
        self.assertEqual(first.mandatory_pairs, (("c", "y"),))
        self.assertEqual((second.count, second.score, second.optimal_allocations), (2, 6, 2))
        self.assertEqual(
            set(second.possible_pairs),
            {(rename_c[c], rename_j[j]) for c, j in first.possible_pairs},
        )
        self.assertEqual(
            set(second.mandatory_pairs),
            {(rename_c[c], rename_j[j]) for c, j in first.mandatory_pairs},
        )
        self.assertEqual(
            set(second.possible_candidates), {rename_c[c] for c in first.possible_candidates}
        )
        self.assertEqual(
            set(second.mandatory_candidates), {rename_c[c] for c in first.mandatory_candidates}
        )

    def test_unique_and_empty_optimum(self):
        self.assertEqual(
            allocation_envelope([("a", "j", -3), ("b", "j", -4)], {"j": 1}),
            AllocationEnvelope(1, -3, 1, (("a", "j"),), (("a", "j"),), ("a",), ("a",)),
        )
        empty = AllocationEnvelope(0, 0, 1, (), (), (), ())
        self.assertEqual(allocation_envelope([], {}), empty)
        self.assertEqual(allocation_envelope([("a", "j", 5)], {"j": 0}), empty)

    def test_invalid_snapshot_fails_closed(self):
        cases = [
            ([("a", "j", 1), ("a", "j", 2)], {"j": 1}),
            ([("a", "j", 1)], {}),
            ([("", "j", 1)], {"j": 1}),
            ([("a", "", 1)], {"": 1}),
            ([("a", "j", 1)], {"j": -1}),
            ([("a", "j", 1)], {"j": True}),
            ([("a", "j", True)], {"j": 1}),
            ([("a", "j", 1.5)], {"j": 1}),
            ([(str(i), "j", 1) for i in range(19)], {"j": 1}),
        ]
        for edges, capacity in cases:
            with self.subTest(edges=edges, capacity=capacity), self.assertRaises(ValueError):
                allocation_envelope(edges, capacity)

    def test_bound_all_edges_cooptimal(self):
        edges = [(str(i), "j", 1) for i in range(18)]
        result = allocation_envelope(edges, {"j": 1})
        self.assertEqual((result.count, result.score, result.optimal_allocations), (1, 1, 18))
        self.assertEqual(len(result.possible_pairs), 18)
        self.assertEqual(result.mandatory_pairs, ())
        self.assertEqual(result.mandatory_candidates, ())


if __name__ == "__main__":
    unittest.main()
