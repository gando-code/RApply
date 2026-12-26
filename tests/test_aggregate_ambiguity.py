"""Independent tuple-world oracle and adversarial synthetic transcript tests."""

import unittest
from itertools import product

from rapply.aggregate_ambiguity import (
    MAX_OBSERVATIONS,
    MAX_SLOTS,
    AggregateAmbiguity,
    aggregate_ambiguity,
)


class AggregateAmbiguityTests(unittest.TestCase):
    def test_exhaustive_small_transcripts(self):
        checked = 0
        for n in range(1, 4):
            subsets = [
                (sum(2**i for i in indices), indices)
                for flags in product((False, True), repeat=n)
                if (indices := tuple(i for i, flag in enumerate(flags) if flag))
            ]
            queries = [
                ((mask, count), indices)
                for mask, indices in subsets
                for count in range(len(indices) + 1)
            ]
            worlds = list(product((0, 1), repeat=n))
            # The oracle sums tuples, not masked integer popcounts.
            for length in range(3):
                for transcript in product(queries, repeat=length):
                    compatible = [
                        bits
                        for bits in worlds
                        if all(sum(bits[i] for i in ids) == q[1] for q, ids in transcript)
                    ]
                    forced = (
                        sum(len({row[i] for row in compatible}) == 1 for i in range(n))
                        if compatible
                        else None
                    )
                    with self.subTest(n=n, transcript=transcript):
                        self.assertEqual(
                            aggregate_ambiguity(n, tuple(q for q, _ in transcript)),
                            AggregateAmbiguity(len(compatible), forced),
                        )
                    checked += 1
        self.assertEqual(checked, 445)

    def test_overlap_changes_ambiguity(self):
        a = (0b0111, 1)
        b = (0b0110, 1)
        self.assertEqual(aggregate_ambiguity(4, (a,)), AggregateAmbiguity(6, 0))
        self.assertEqual(aggregate_ambiguity(4, (b,)), AggregateAmbiguity(8, 0))
        self.assertEqual(aggregate_ambiguity(4, (a, b)), AggregateAmbiguity(4, 1))
        self.assertEqual(aggregate_ambiguity(4, (b, a, a)), AggregateAmbiguity(4, 1))

    def test_impossible_transcripts_are_not_privacy(self):
        self.assertEqual(aggregate_ambiguity(3, ((3, 0), (3, 1))), AggregateAmbiguity(0, None))
        self.assertEqual(
            aggregate_ambiguity(3, ((3, 1), (5, 1), (6, 1))), AggregateAmbiguity(0, None)
        )

    def test_boundaries_and_symmetry(self):
        self.assertEqual(aggregate_ambiguity(MAX_SLOTS, ()), AggregateAmbiguity(1024, 0))
        self.assertEqual(aggregate_ambiguity(3, ((7, 0),)), AggregateAmbiguity(1, 3))
        self.assertEqual(aggregate_ambiguity(3, ((7, 3),)), AggregateAmbiguity(1, 3))
        original = aggregate_ambiguity(4, ((7, 1), (6, 1)))
        self.assertEqual(original, aggregate_ambiguity(4, ((14, 1), (6, 1))))
        self.assertEqual(original, aggregate_ambiguity(4, ((7, 2), (6, 1))))
        self.assertEqual(
            aggregate_ambiguity(4, ((7, 1),) * MAX_OBSERVATIONS), AggregateAmbiguity(6, 0)
        )

    def test_malformed_inputs(self):
        for slots, observations in (
            (True, ()),
            (3.0, ()),
            (3, []),
            (3, ((True, 0),)),
            (3, ((3, False),)),
            (3, ((3, 1.0),)),
            (3, ([3, 1],)),
            (3, ((3,),)),
        ):
            with self.subTest(slots=slots, observations=observations), self.assertRaises(TypeError):
                aggregate_ambiguity(slots, observations)
        for slots, observations in (
            (0, ()),
            (MAX_SLOTS + 1, ()),
            (3, ((0, 0),)),
            (3, ((8, 0),)),
            (3, ((-1, 0),)),
            (3, ((3, -1),)),
            (3, ((3, 3),)),
            (3, ((3, 1),) * (MAX_OBSERVATIONS + 1)),
        ):
            with (
                self.subTest(slots=slots, observations=observations),
                self.assertRaises(ValueError),
            ):
                aggregate_ambiguity(slots, observations)
