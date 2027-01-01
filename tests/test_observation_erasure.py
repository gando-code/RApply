"""Exact bounded tests of optional, shared erasure; entirely fictional slots."""

import unittest
from itertools import product

from rapply.observation_erasure import ObservationErasure, observation_erasure


def enumerate_choices(graph, capacities):
    result = set()
    for choice in product(range(-1, len(capacities)), repeat=len(graph)):
        if any(j >= 0 and not graph[i] & (1 << j) for i, j in enumerate(choice)):
            continue
        if any(choice.count(j) > cap for j, cap in enumerate(capacities)):
            continue
        result.add(choice)
    return result


def oracle(choices, masks, scope, labels):
    """Enumerate consistent assignments directly for each possible emitted symbol."""
    all_choices = set.union(*choices)
    emissions = []
    for mask in masks:
        outcomes = {j for j in range(labels) if mask & (1 << j)}
        if any(scope & (1 << label) for label in outcomes):
            outcomes.add(-1)  # separate symbol, not a bit in the original label space
        emissions.append(outcomes)

    def optimum(indices):
        return max(
            sum(j >= 0 for j in a) for a in all_choices if all(a in choices[i] for i in indices)
        )

    scores = {
        outcome: optimum([i for i, row in enumerate(emissions) if outcome in row])
        for outcome in set.union(*emissions)
    }
    original = min(v for k, v in scores.items() if k != -1)
    guarantee = min(scores.values())
    return ObservationErasure(
        optimum(range(len(choices))),
        original,
        scores.get(-1),
        guarantee,
        max(scores.values()),
        original - guarantee,
        tuple(sorted(set(scores.values()))),
    )


class ObservationErasureTests(unittest.TestCase):
    def test_strict_counterexamples(self):
        worlds = ((1, 2), (2, 1))
        caps = (1, 1)
        self.assertEqual(
            observation_erasure(worlds, caps, (1, 2), 0),
            ObservationErasure(0, 2, None, 2, 2, 0, (2,)),
        )
        self.assertEqual(
            observation_erasure(worlds, caps, (1, 2), 1),
            ObservationErasure(0, 2, 2, 2, 2, 0, (2,)),
        )
        self.assertEqual(
            observation_erasure(worlds, caps, (1, 2), 3),
            ObservationErasure(0, 2, 0, 0, 2, 2, (0, 2)),
        )
        # Each world has one erasable and one private nonerasable label.
        # The erasure symbol is shared even though the erased labels differ.
        self.assertEqual(
            observation_erasure(worlds, caps, (3, 12), 5),
            ObservationErasure(0, 2, 0, 0, 2, 2, (0, 2)),
        )
        self.assertEqual(
            observation_erasure(worlds, caps, (1, 2), 4),
            ObservationErasure(0, 2, None, 2, 2, 0, (2,)),
        )
        # A reachable erasure with zero feasible assignments is not absent.
        self.assertEqual(
            observation_erasure(((0,), (1,)), (1,), (1, 2), 1),
            ObservationErasure(0, 0, 0, 0, 1, 0, (0, 1)),
        )
        # A single label can be supported in different worlds.
        self.assertEqual(
            observation_erasure(((1,), (0,)), (1,), (3, 6), 2),
            ObservationErasure(0, 0, 0, 0, 1, 0, (0, 1)),
        )

    def test_exhaustive_two_world_two_label_relations(self):
        graphs = tuple(product(range(4), repeat=2))
        for caps in ((1, 1), (1, 2), (0, 1)):
            assignments = {g: enumerate_choices(g, caps) for g in graphs}
            for worlds in product(graphs, repeat=2):
                choices = [assignments[g] for g in worlds]
                for masks in product(range(1, 4), repeat=2):
                    results = []
                    for scope in range(4):
                        actual = observation_erasure(worlds, caps, masks, scope)
                        self.assertEqual(actual, oracle(choices, masks, scope, 2))
                        results.append(actual)
                    for narrow, broad in ((0, 1), (0, 2), (1, 3), (2, 3)):
                        self.assertGreaterEqual(
                            results[narrow].guarantee_with_erasure,
                            results[broad].guarantee_with_erasure,
                        )
                    for result in results:
                        self.assertEqual(result.best_with_erasure, results[0].best_with_erasure)
                        self.assertGreaterEqual(
                            result.guarantee_with_erasure, result.no_observation_maximum
                        )
                    self.assertEqual(
                        results[3].guarantee_with_erasure, results[0].no_observation_maximum
                    )

    def test_three_world_three_label_relations(self):
        for caps in ((0,), (1,), (2,)):
            for worlds in product(((0,), (1,)), repeat=3):
                choices = [enumerate_choices(g, caps) for g in worlds]
                for masks in product(range(1, 8), repeat=3):
                    # Two distinct labels may erase, plus the universal and no-op cases.
                    for scope in (0, 1, 5, 7):
                        self.assertEqual(
                            observation_erasure(worlds, caps, masks, scope),
                            oracle(choices, masks, scope, 3),
                        )

    def test_relabel_permute_duplicate_and_boundaries(self):
        for worlds in product(tuple(product(range(4), repeat=2)), repeat=2):
            expected = observation_erasure(worlds, (1, 2), (3, 6), 5)
            self.assertEqual(
                expected,
                observation_erasure((worlds[1], worlds[0], worlds[0]), (1, 2), (6, 3, 3), 5),
            )
            self.assertEqual(
                expected,
                observation_erasure(
                    worlds, (1, 2), ((1 << 63) | 1, 1 | (1 << 62)), (1 << 63) | (1 << 62)
                ),
            )
        full = (1 << 64) - 1
        self.assertEqual(
            observation_erasure(((63,) * 6,) * 64, (12,) * 6, (full,) * 64, full),
            ObservationErasure(6, 6, 6, 6, 6, 0, (6,)),
        )
        self.assertEqual(
            observation_erasure(((1,), (0,)), (1,), (1 << 63, 1), 1 << 63),
            ObservationErasure(0, 0, 1, 0, 1, 0, (0, 1)),
        )
        for worlds, caps in ((((),), ()), (((0,),), ()), (((1,),), (0,))):
            self.assertEqual(
                observation_erasure(worlds, caps, (1,), 1),
                ObservationErasure(0, 0, 0, 0, 0, 0, (0,)),
            )

    def test_invalid_and_late_records(self):
        for scope in (True, False, 1.0, "1", None):
            with self.assertRaises(TypeError):
                observation_erasure(((1,),), (1,), (1,), scope)
        for scope in (-1, 1 << 64):
            with self.assertRaises(ValueError):
                observation_erasure(((1,),), (1,), (1,), scope)
        for scope in (0, 1, 2):
            for worlds, caps, masks in (
                (((1,), (2,)), (1,), (1, 2)),
                (((1,), (1, 1)), (1,), (1, 2)),
                (((1,), (1,)), (1,), (1, 0)),
                (((1,), (1,)), (1,), (1, 1 << 64)),
                (((1,),) * 65, (1,), (1,) * 65),
                (((1,),), (13,), (1,)),
                ((), (), ()),
            ):
                with self.assertRaises(ValueError):
                    observation_erasure(worlds, caps, masks, scope)
            for worlds, caps, masks in (
                (((1,), (False,)), (1,), (1, 2)),
                (((1,),), (True,), (1,)),
                (((1,),), (1,), (True,)),
            ):
                with self.assertRaises(TypeError):
                    observation_erasure(worlds, caps, masks, scope)


if __name__ == "__main__":
    unittest.main()
