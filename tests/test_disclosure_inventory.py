import itertools
import unittest

from rapply.core import minimal_disclosure
from rapply.disclosure_inventory import ClaimSlot, DisclosureInventory, audit_disclosure


class DisclosureInventoryTests(unittest.TestCase):
    def test_nested_sibling_counterexample(self):
        payload = {"skill": {"label": "fictional", "extra": "synthetic-private"}}
        old = minimal_disclosure(payload, {"skill"})
        self.assertIn("extra", old["skill"])
        policy = (ClaimSlot(("skill", "label"), "string"),)
        result = audit_disclosure(old, required=policy)
        self.assertEqual(result, DisclosureInventory(2, 1, 0, 0, 0))
        self.assertFalse(result.within_fixture_policy)
        self.assertNotIn("synthetic-private", repr(result))
        self.assertNotIn("extra", repr(result))
        self.assertEqual(payload, {"skill": {"label": "fictional", "extra": "synthetic-private"}})

    def test_fixed_metadata_is_not_implicitly_approved(self):
        seal = ClaimSlot(("proof", "type"), "string")
        skill = ClaimSlot(("skill",), "string")
        payload = {"skill": "fictional", "proof": {"type": "fixture"}}
        result = audit_disclosure(payload, required=(skill,))
        self.assertEqual(result.unexpected, 1)
        self.assertTrue(
            audit_disclosure(
                payload, required=(skill,), approved_fixed=(seal,)
            ).within_fixture_policy
        )
        self.assertEqual(audit_disclosure({"skill": "x"}, approved_fixed=(seal,)).missing_fixed, 1)
        self.assertTrue(audit_disclosure({}, optional=(skill,)).within_fixture_policy)

    def test_typed_literal_paths_and_empty_containers(self):
        payload = {"0": ["text"], "*": {}, "a/b": [], "": True}
        policy = (
            ClaimSlot(("0", 0), "string"),
            ClaimSlot(("*",), "empty_object"),
            ClaimSlot(("a/b",), "empty_array"),
            ClaimSlot(("",), "boolean"),
        )
        self.assertTrue(audit_disclosure(payload, required=policy).within_fixture_policy)
        mismatch = audit_disclosure({"0": {"0": "text"}}, required=(policy[0],))
        self.assertEqual(mismatch, DisclosureInventory(1, 1, 1, 0, 0))
        self.assertEqual(audit_disclosure({"x": {}}, optional=(policy[1],)).unexpected, 1)
        self.assertEqual(
            audit_disclosure({"0": ["text", "more"]}, required=(policy[0],)).unexpected, 1
        )

    def test_exact_kinds_and_root(self):
        self.assertTrue(audit_disclosure({}).within_fixture_policy)
        for value, kind in [(True, "boolean"), (1, "integer"), (1.0, "number"), (None, "null")]:
            with self.subTest(kind=kind):
                self.assertTrue(
                    audit_disclosure(
                        {"v": value}, required=(ClaimSlot(("v",), kind),)
                    ).within_fixture_policy
                )
        actual = audit_disclosure({"v": True}, required=(ClaimSlot(("v",), "integer"),))
        self.assertEqual(actual, DisclosureInventory(1, 0, 0, 0, 1))
        self.assertFalse(actual.within_fixture_policy)

    def test_reject_ambiguous_policy(self):
        a = ClaimSlot(("a",), "string")
        b = ClaimSlot(("a", 0), "integer")
        c = ClaimSlot(("a", "0"), "integer")
        for slots in [
            (a, a),
            (a, b),
            (b, c),
            (ClaimSlot(("a", True), "string"),),
            (ClaimSlot((0,), "string"),),
            (ClaimSlot(("a",), "any"),),
            (ClaimSlot((), "null"),),
            (ClaimSlot(("a", -1), "string"),),
            (ClaimSlot(("a",) * 9, "string"),),
        ]:
            with self.subTest(slots=slots), self.assertRaises(ValueError):
                audit_disclosure({}, required=slots)
        with self.assertRaises(ValueError):
            audit_disclosure({}, required=(a,), approved_fixed=(a,))
        with self.assertRaises(ValueError):
            audit_disclosure({}, required=tuple(ClaimSlot((str(i),), "string") for i in range(65)))

    def test_invalid_types_and_bounds(self):
        cyclic = {}
        cyclic["loop"] = cyclic
        for payload in [
            [],
            {"v": (1,)},
            {1: "x"},
            {"v": float("nan")},
            {"v": float("inf")},
            {"v": 1 << 256},
            {"v": "x" * 1025},
            {"x" * 1025: None},
            {"v": [0] * 63},
            cyclic,
        ]:
            with self.subTest(kind=type(payload)), self.assertRaises(ValueError):
                audit_disclosure(payload)
        self.assertEqual(audit_disclosure({str(i): None for i in range(63)}).observed, 63)
        self.assertEqual(audit_disclosure({"x" * 1024: "y" * 1024}).observed, 1)
        self.assertEqual(audit_disclosure({"v": (1 << 256) - 1}).observed, 1)
        nested = None
        for _ in range(8):
            nested = {"a": nested}
        self.assertEqual(audit_disclosure(nested).observed, 1)
        with self.assertRaises(ValueError):
            audit_disclosure({"a": nested})

    def test_finite_independent_oracle(self):
        # Four paths, four policy classes, three observed states. The oracle
        # uses only scenario integers, never the production path traversal.
        slots = tuple(
            ClaimSlot(path, "string")
            for path in (("skill", "label"), ("skill", "extra"), ("proof", "type"), ("meta",))
        )
        checked = 0
        for classes in itertools.product(range(4), repeat=4):
            required = tuple(s for s, c in zip(slots, classes, strict=True) if c == 1)
            optional = tuple(s for s, c in zip(slots, classes, strict=True) if c == 2)
            fixed = tuple(s for s, c in zip(slots, classes, strict=True) if c == 3)
            for states in itertools.product(range(3), repeat=4):
                payload = {}
                for slot, state in zip(slots, states, strict=True):
                    if state:
                        value = "synthetic" if state == 1 else False
                        if len(slot.path) == 2:
                            payload.setdefault(slot.path[0], {})[slot.path[1]] = value
                        else:
                            payload[slot.path[0]] = value
                pairs = list(zip(classes, states, strict=True))
                expected = DisclosureInventory(
                    sum(s != 0 for s in states),
                    sum(c == 0 and s != 0 for c, s in pairs),
                    sum(c == 1 and s == 0 for c, s in pairs),
                    sum(c == 3 and s == 0 for c, s in pairs),
                    sum(c != 0 and s == 2 for c, s in pairs),
                )
                actual = audit_disclosure(
                    payload, required=required, optional=optional, approved_fixed=fixed
                )
                self.assertEqual(actual, expected)
                self.assertEqual(
                    actual.within_fixture_policy,
                    not any(
                        (
                            expected.unexpected,
                            expected.wrong_kind,
                            expected.missing_fixed,
                            expected.missing_required,
                        )
                    ),
                )
                checked += 1
        self.assertEqual(checked, 20736)

    def test_order_independence(self):
        slots = (ClaimSlot(("a",), "string"), ClaimSlot(("b",), "integer"))
        baseline = audit_disclosure({"a": "x", "b": 1, "extra": None}, required=slots)
        self.assertEqual(
            baseline, audit_disclosure({"extra": None, "b": 1, "a": "x"}, required=slots[::-1])
        )
