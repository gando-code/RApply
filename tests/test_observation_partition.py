"""Independent finite contingent-policy oracle for observation classes."""

import unittest
from itertools import product

from rapply.observation_partition import ObservationPartition, observation_partition


def choices(graph, capacities):
    result = set()
    for assignment in product(range(-1, len(capacities)), repeat=len(graph)):
        if any(j >= 0 and not graph[i] & (1 << j) for i, j in enumerate(assignment)):
            continue
        if any(assignment.count(j) > cap for j, cap in enumerate(capacities)):
            continue
        result.add(assignment)
    return result


def size(assignment):
    return sum(j >= 0 for j in assignment)


def oracle(world_choices, labels):
    """Enumerate every eligible contingent policy, with choices per class."""
    common = set.intersection(*world_choices)
    blocks = [
        set.intersection(
            *(ws for ws, label in zip(world_choices, labels, strict=True) if label == c)
        )
        for c in sorted(set(labels))
    ]
    achievable = {max(map(size, block)) for block in blocks}
    policies = [tuple(map(size, p)) for p in product(*blocks)]
    full = [max(map(size, ws)) for ws in world_choices]
    return ObservationPartition(
        max(map(size, common)),
        max(min(p) for p in policies),
        max(max(p) for p in policies),
        min(full),
        max(full),
        tuple(sorted(achievable)),
    )


class ObservationPartitionTests(unittest.TestCase):
    def test_information_counterexamples(self):
        worlds = ((1, 2), (2, 1), (3, 3))
        caps = (1, 1)
        self.assertEqual(
            observation_partition(worlds, caps, (0, 0, 1)),
            ObservationPartition(0, 0, 2, 2, 2, (0, 2)),
        )
        self.assertEqual(
            observation_partition(worlds, caps, (0, 1, 1)),
            ObservationPartition(0, 2, 2, 2, 2, (2,)),
        )
        self.assertEqual(
            observation_partition(worlds, caps, (0, 0, 0)),
            ObservationPartition(0, 0, 0, 2, 2, (0,)),
        )
        self.assertEqual(
            observation_partition(worlds, caps, (0, 1, 2)),
            ObservationPartition(0, 2, 2, 2, 2, (2,)),
        )
        # Best-class count can exceed the full-information worst-world bound.
        self.assertEqual(
            observation_partition(((0, 0), (1, 2)), caps, (0, 1)),
            ObservationPartition(0, 0, 2, 0, 2, (0, 2)),
        )

    def test_all_three_world_partitions_with_two_by_two_capacity_vectors(self):
        graphs = tuple(product(range(4), repeat=2))
        partitions = ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2))
        for capacities in ((1, 1), (1, 2), (0, 1)):
            by_graph = {g: choices(g, capacities) for g in graphs}
            for worlds in product(graphs, repeat=3):
                actuals = []
                for labels in partitions:
                    result = observation_partition(worlds, capacities, labels)
                    self.assertEqual(result, oracle([by_graph[g] for g in worlds], labels))
                    self.assertLessEqual(
                        result.no_observation_maximum, result.guaranteed_class_maximum
                    )
                    self.assertLessEqual(
                        result.guaranteed_class_maximum, result.full_information_guarantee
                    )
                    self.assertLessEqual(result.guaranteed_class_maximum, result.best_class_maximum)
                    self.assertLessEqual(result.best_class_maximum, result.full_information_best)
                    actuals.append(result)
                for mid in actuals[1:-1]:
                    self.assertLessEqual(
                        actuals[0].guaranteed_class_maximum, mid.guaranteed_class_maximum
                    )
                    self.assertLessEqual(
                        mid.guaranteed_class_maximum, actuals[-1].guaranteed_class_maximum
                    )
                    self.assertLessEqual(actuals[0].best_class_maximum, mid.best_class_maximum)
                    self.assertLessEqual(mid.best_class_maximum, actuals[-1].best_class_maximum)

    def test_label_order_and_duplicate_invariance(self):
        for worlds in product(tuple(product(range(4), repeat=2)), repeat=3):
            expected = observation_partition(worlds, (1, 2), (0, 0, 1))
            self.assertEqual(
                expected,
                observation_partition(
                    (worlds[2], worlds[0], worlds[1], worlds[1]), (1, 2), (63, 12, 12, 12)
                ),
            )
            self.assertEqual(
                expected,
                observation_partition(tuple(tuple(reversed(g)) for g in worlds), (1, 2), (0, 0, 1)),
            )

    def test_empty_graphs_max_bounds_and_zero_capacities(self):
        for worlds, capacities in ((((),), ()), (((0,),), ()), (((1,),), (0,))):
            self.assertEqual(
                observation_partition(worlds, capacities, (0,)),
                ObservationPartition(0, 0, 0, 0, 0, (0,)),
            )
        self.assertEqual(
            observation_partition(((63,) * 6,) * 64, (12,) * 6, tuple(range(64))),
            ObservationPartition(6, 6, 6, 6, 6, (6,)),
        )

    def test_invalid_metadata_and_late_worlds(self):
        for worlds, caps, labels in (
            ([], (1,), (0,)),
            (((1,),), (1,), [0]),
            (((1,),), (1,), (True,)),
            (((1,),), (1,), (0.0,)),
            (((1,), (False,)), (1,), (0, 1)),
            (((1,),), (True,), (0,)),
        ):
            with (
                self.subTest(worlds=worlds, caps=caps, labels=labels),
                self.assertRaises(TypeError),
            ):
                observation_partition(worlds, caps, labels)
        for worlds, caps, labels in (
            ((), (), ()),
            (((1,),), (1,), ()),
            (((1,),), (1,), (0, 1)),
            (((1,),), (1,), (-1,)),
            (((1,),), (1,), (64,)),
            (((1,),) * 65, (1,), (0,) * 65),
            (((1,), (1, 1)), (1,), (0, 1)),
            (((1,), (2,)), (1,), (0, 1)),
            (((1,), (-1,)), (1,), (0, 1)),
            (((1,),), (13,), (0,)),
            (((0,) * 7,), (1,), (0,)),
        ):
            with (
                self.subTest(worlds=worlds, caps=caps, labels=labels),
                self.assertRaises(ValueError),
            ):
                observation_partition(worlds, caps, labels)


if __name__ == "__main__":
    unittest.main()
