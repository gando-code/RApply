"""Independent finite feasible-choice checks of correlated graph-world counts."""

import unittest
from itertools import combinations, product

from rapply.capacity_worlds import CapacityWorlds, capacity_worlds


def feasible_choices(graph, capacities):
    """Enumerate assignment vectors, including the all-unmatched vector."""
    choices = set()
    for assignment in product(range(-1, len(capacities)), repeat=len(graph)):
        if any(j >= 0 and not graph[i] & (1 << j) for i, j in enumerate(assignment)):
            continue
        if any(assignment.count(j) > cap for j, cap in enumerate(capacities)):
            continue
        choices.add(assignment)
    return choices


def size(assignment):
    return sum(j >= 0 for j in assignment)


def oracle(family, universe):
    """Use intersections of feasible assignment sets and their singleton choices."""
    common = set.intersection(*family)
    world_counts = sorted({max(map(size, choices)) for choices in family})
    singleton_choices = {a for choices in family for a in choices if size(a) == 1}
    # An assignment can be assembled from singleton edges appearing somewhere,
    # subject to the independent, capacity-constrained universe.
    union = {
        a
        for a in universe
        if all(
            tuple(j if k == i else -1 for k in range(len(a))) in singleton_choices
            for i, j in enumerate(a)
            if j >= 0
        )
    }
    return CapacityWorlds(
        max(map(size, common)),
        world_counts[0],
        world_counts[-1],
        max(map(size, union)),
        tuple(world_counts),
    )


class CapacityWorldsTests(unittest.TestCase):
    def test_joint_constraints(self):
        self.assertEqual(
            capacity_worlds(((1, 0), (0, 2)), (1, 1)),
            CapacityWorlds(0, 1, 1, 2, (1,)),
        )
        self.assertEqual(
            capacity_worlds(((0, 0), (1, 2)), (1, 1)),
            CapacityWorlds(0, 0, 2, 2, (0, 2)),
        )
        self.assertEqual(
            capacity_worlds(((1, 2), (2, 1)), (1, 1)),
            CapacityWorlds(0, 2, 2, 2, (2,)),
        )

    def test_every_nonempty_unit_capacity_two_by_two_family(self):
        graphs = tuple(product(range(4), repeat=2))
        capacities = (1, 1)
        choices = [feasible_choices(g, capacities) for g in graphs]
        universe = feasible_choices((3, 3), capacities)
        for n in range(1, len(graphs) + 1):
            for indices in combinations(range(len(graphs)), n):
                worlds = tuple(graphs[i] for i in indices)
                expected = oracle([choices[i] for i in indices], universe)
                self.assertEqual(capacity_worlds(worlds, capacities), expected, worlds)

    def test_rectangular_and_nonunit_capacity_pairs(self):
        for left, right in ((2, 2), (2, 3), (3, 2)):
            graphs = tuple(product(range(1 << right), repeat=left))
            for capacities in product(range(3), repeat=right):
                choices = [feasible_choices(g, capacities) for g in graphs]
                universe = feasible_choices(((1 << right) - 1,) * left, capacities)
                for i, j in combinations(range(len(graphs)), 2):
                    worlds = (graphs[i], graphs[j])
                    expected = oracle([choices[i], choices[j]], universe)
                    self.assertEqual(
                        capacity_worlds(worlds, capacities), expected, (worlds, capacities)
                    )

    def test_family_invariance_and_growth(self):
        capacities = (1, 2)
        graphs = tuple(product(range(4), repeat=2))
        for a, b, c in product(graphs, repeat=3):
            before = capacity_worlds((a, b), capacities)
            after = capacity_worlds((a, b, c), capacities)
            self.assertEqual(after, capacity_worlds((c, b, a, a), capacities))
            self.assertEqual(
                after,
                capacity_worlds(tuple(tuple(reversed(g)) for g in (a, b, c)), capacities),
            )
            renamed = tuple(tuple(((m & 1) << 1) | ((m & 2) >> 1) for m in g) for g in (a, b, c))
            self.assertEqual(after, capacity_worlds(renamed, tuple(reversed(capacities))))
            self.assertLessEqual(after.common_maximum, before.common_maximum)
            self.assertLessEqual(after.worst_world_maximum, before.worst_world_maximum)
            self.assertGreaterEqual(after.best_world_maximum, before.best_world_maximum)
            self.assertGreaterEqual(after.union_maximum, before.union_maximum)

    def test_empty_and_boundary_fixtures(self):
        for worlds, capacities in ((((),), ()), (((0,),), ()), (((), ()), (1,))):
            self.assertEqual(capacity_worlds(worlds, capacities), CapacityWorlds(0, 0, 0, 0, (0,)))
        self.assertEqual(
            capacity_worlds(((63,) * 6,) * 64, (12,) * 6),
            CapacityWorlds(6, 6, 6, 6, (6,)),
        )
        self.assertEqual(capacity_worlds(((1, 1),), (2,)), CapacityWorlds(2, 2, 2, 2, (2,)))

    def test_fail_closed_on_malformed_inputs_even_late_worlds(self):
        for worlds, caps in (
            ([], (1,)),
            (((1,),), [1]),
            (([1],), (1,)),
            (((1,), [1]), (1,)),
            (((1,), (True,)), (1,)),
            (((1,), (1.0,)), (1,)),
            (((1,),), (True,)),
            (((1,),), (1.0,)),
        ):
            with self.subTest(worlds=worlds, caps=caps), self.assertRaises(TypeError):
                capacity_worlds(worlds, caps)
        for worlds, caps in (
            ((), ()),
            (((1,),) * 65, (1,)),
            (((0,) * 7,), (1,)),
            (((0,),), (1,) * 7),
            (((1,), (1, 1)), (1,)),
            (((1,), (-1,)), (1,)),
            (((1,), (2,)), (1,)),
            (((1,),), (-1,)),
            (((1,),), (13,)),
        ):
            with self.subTest(worlds=worlds, caps=caps), self.assertRaises(ValueError):
                capacity_worlds(worlds, caps)


if __name__ == "__main__":
    unittest.main()
