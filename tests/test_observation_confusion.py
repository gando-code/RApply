"""Independent assignment and contingent-policy enumeration for finite relations."""

import unittest
from itertools import product

from rapply.observation_confusion import ObservationConfusion, observation_confusion
from rapply.observation_partition import observation_partition


def assignments(graph, capacities):
    feasible = set()
    for choice in product(range(-1, len(capacities)), repeat=len(graph)):
        if any(j >= 0 and not graph[i] & (1 << j) for i, j in enumerate(choice)):
            continue
        if any(choice.count(j) > cap for j, cap in enumerate(capacities)):
            continue
        feasible.add(choice)
    return feasible


def count(choice):
    return sum(j >= 0 for j in choice)


def oracle(feasible, masks, labels=3):
    possible = [
        tuple(i for i, mask in enumerate(masks) if mask & (1 << label)) for label in range(labels)
    ]
    # Explicit possible assignments per label. Enumerate Cartesian product
    # and test every world/label incidence, rather than intersecting graphs.
    all_choices = set.union(*feasible)
    supported = [
        tuple(a for a in all_choices if all(a in feasible[i] for i in indices))
        for indices in possible
        if indices
    ]
    class_maxima = {max(map(count, choices)) for choices in supported}
    policies = [tuple(map(count, p)) for p in product(*supported)]
    full = [max(map(count, choices)) for choices in feasible]
    return ObservationConfusion(
        max(count(a) for a in all_choices if all(a in f for f in feasible)),
        max(map(min, policies)),
        max(map(max, policies)),
        min(full),
        max(full),
        tuple(sorted(class_maxima)),
    )


class ObservationConfusionTests(unittest.TestCase):
    def test_strict_counterexamples(self):
        worlds = ((1, 2), (2, 1))
        caps = (1, 1)
        # Two private labels do not eliminate the third, ambiguous one.
        self.assertEqual(
            observation_confusion(worlds, caps, (3, 6)),
            ObservationConfusion(0, 0, 2, 2, 2, (0, 2)),
        )
        self.assertEqual(
            observation_confusion(worlds, caps, (1, 4)),
            ObservationConfusion(0, 2, 2, 2, 2, (2,)),
        )
        # A bridge world supports both labels; merging connected supports
        # would incorrectly include incompatible worlds in each label.
        self.assertEqual(
            observation_confusion(((1, 2), (3, 3), (2, 1)), caps, (1, 3, 2)),
            ObservationConfusion(0, 2, 2, 2, 2, (2,)),
        )
        # Unused labels do not contribute a zero.
        self.assertEqual(
            observation_confusion(((1, 2),), caps, (1 << 63,)),
            ObservationConfusion(2, 2, 2, 2, 2, (2,)),
        )
        # Widening the relation can add a new private label: the worst
        # cannot improve, but the best can (reachable labels changed).
        self.assertEqual(
            observation_confusion(((1,), (0,)), (1,), (1, 1)),
            ObservationConfusion(0, 0, 0, 0, 1, (0,)),
        )
        self.assertEqual(
            observation_confusion(((1,), (0,)), (1,), (3, 1)),
            ObservationConfusion(0, 0, 1, 0, 1, (0, 1)),
        )
        # Best observation may exceed the worst complete-world maximum.
        self.assertEqual(
            observation_confusion(((0, 0), (1, 2)), caps, (1, 3)),
            ObservationConfusion(0, 0, 2, 0, 2, (0, 2)),
        )

    def test_exhaustive_two_world_three_label_relations(self):
        graphs = tuple(product(range(4), repeat=2))
        for caps in ((1, 1), (1, 2), (0, 1)):
            choices = {g: assignments(g, caps) for g in graphs}
            for worlds in product(graphs, repeat=2):
                feasible = [choices[g] for g in worlds]
                for masks in product(range(1, 8), repeat=2):
                    actual = observation_confusion(worlds, caps, masks)
                    self.assertEqual(actual, oracle(feasible, masks))
                    self.assertLessEqual(
                        actual.no_observation_maximum, actual.guaranteed_observation_maximum
                    )
                    self.assertLessEqual(
                        actual.guaranteed_observation_maximum, actual.full_information_guarantee
                    )
                    self.assertLessEqual(
                        actual.guaranteed_observation_maximum, actual.best_observation_maximum
                    )
                    self.assertLessEqual(
                        actual.best_observation_maximum, actual.full_information_best
                    )
                    # Adding ambiguity while keeping reachable labels fixed
                    # cannot improve either extremum.
                    for i in range(2):
                        widened = (
                            (masks[0] | masks[1], masks[1])
                            if i == 0
                            else (masks[0], masks[0] | masks[1])
                        )
                        wider = observation_confusion(worlds, caps, widened)
                        self.assertLessEqual(
                            wider.guaranteed_observation_maximum,
                            actual.guaranteed_observation_maximum,
                        )
                        self.assertLessEqual(
                            wider.best_observation_maximum, actual.best_observation_maximum
                        )

    def test_three_world_small_relations_and_partition_recovery(self):
        for worlds in product(((0,), (1,)), repeat=3):
            for caps in ((0,), (1,), (2,)):
                feasible = [assignments(g, caps) for g in worlds]
                for masks in product(range(1, 8), repeat=3):
                    actual = observation_confusion(worlds, caps, masks)
                    self.assertEqual(actual, oracle(feasible, masks))
                    if all(m.bit_count() == 1 for m in masks):
                        old = observation_partition(
                            worlds, caps, tuple(m.bit_length() - 1 for m in masks)
                        )
                        self.assertEqual(
                            actual,
                            ObservationConfusion(
                                old.no_observation_maximum,
                                old.guaranteed_class_maximum,
                                old.best_class_maximum,
                                old.full_information_guarantee,
                                old.full_information_best,
                                old.attainable_class_maxima,
                            ),
                        )

    def test_relabel_permute_duplicate_and_boundaries(self):
        for worlds in product(tuple(product(range(4), repeat=2)), repeat=2):
            actual = observation_confusion(worlds, (1, 2), (3, 6))
            self.assertEqual(
                actual,
                observation_confusion((worlds[1], worlds[0], worlds[0]), (1, 2), (6, 3, 3)),
            )
            self.assertEqual(
                actual,
                observation_confusion(worlds, (1, 2), ((1 << 12) | 1, 1 | (1 << 63))),
            )
            self.assertEqual(
                actual,
                observation_confusion(tuple(tuple(reversed(g)) for g in worlds), (1, 2), (3, 6)),
            )
        for worlds, caps in ((((),), ()), (((0,),), ()), (((1,),), (0,))):
            self.assertEqual(
                observation_confusion(worlds, caps, (3,)),
                ObservationConfusion(0, 0, 0, 0, 0, (0,)),
            )
        self.assertEqual(
            observation_confusion(((63,) * 6,) * 64, (12,) * 6, ((1 << 64) - 1,) * 64),
            ObservationConfusion(6, 6, 6, 6, 6, (6,)),
        )

    def test_malformed_and_late_records(self):
        for worlds, caps, masks in (
            ([], (1,), (1,)),
            (((1,),), (1,), [1]),
            (((1,),), (1,), (True,)),
            (((1,),), (1,), (1.0,)),
            (((1,), (False,)), (1,), (1, 2)),
            (((1,),), (True,), (1,)),
        ):
            with self.subTest(worlds=worlds, caps=caps, masks=masks), self.assertRaises(TypeError):
                observation_confusion(worlds, caps, masks)
        for worlds, caps, masks in (
            ((), (), ()),
            (((1,),), (1,), ()),
            (((1,),), (1,), (1, 2)),
            (((1,),), (1,), (0,)),
            (((1,), (1,)), (1,), (1, 0)),
            (((1,),), (1,), (-1,)),
            (((1,),), (1,), (1 << 64,)),
            (((1,),) * 65, (1,), (1,) * 65),
            (((1,), (1, 1)), (1,), (1, 2)),
            (((1,), (2,)), (1,), (1, 2)),
            (((1,), (-1,)), (1,), (1, 2)),
            (((1,),), (13,), (1,)),
            (((0,) * 7,), (1,), (1,)),
        ):
            with self.subTest(worlds=worlds, caps=caps, masks=masks), self.assertRaises(ValueError):
                observation_confusion(worlds, caps, masks)


if __name__ == "__main__":
    unittest.main()
