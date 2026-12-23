import itertools
import json
import unittest
from unittest.mock import patch

from rapply.disclosure_inventory import ClaimSlot, DisclosureInventory, audit_disclosure
from rapply.raw_disclosure_fixture import (
    MAX_EXACT_INTEGER,
    MAX_RAW_BYTES,
    audit_raw_disclosure_fixture,
)


class RawDisclosureFixtureTests(unittest.TestCase):
    def test_lossy_default_parser_witness(self):
        raw = b'{"skill":{"label":"first","l\\u0061bel":"second"}}'
        policy = (ClaimSlot(("skill", "label"), "string"),)
        normalized = json.loads(raw)
        self.assertTrue(audit_disclosure(normalized, required=policy).within_fixture_policy)
        with self.assertRaisesRegex(ValueError, "^duplicate fixture member$"):
            audit_raw_disclosure_fixture(raw, required=policy)

    def test_independent_decoded_name_oracle(self):
        # Explicit semantic equivalence classes, not decoder-derived keys.
        names = (
            (b'"a"', 0),
            (b'"\\u0061"', 0),
            (b'"A"', 1),
            ('"é"'.encode(), 2),
            (b'"\\u00E9"', 2),
            (b'"e\\u0301"', 3),
            ('"🌱"'.encode(), 4),
            (b'"\\ud83c\\udf31"', 4),
            (b'"/"', 5),
            (b'"\\/"', 5),
        )
        wrappers = ((b"", b""), (b'{"outer":', b"}"), (b'{"outer":[', b"]}"))
        checked = 0
        for (left, a), (right, b), (prefix, suffix), (v, w) in itertools.product(
            names, names, wrappers, ((b"1", b"1"), (b"true", b"null"))
        ):
            raw = prefix + b"{" + left + b":" + v + b"," + right + b":" + w + b"}" + suffix
            if a == b:
                with self.assertRaisesRegex(ValueError, "^duplicate fixture member$"):
                    audit_raw_disclosure_fixture(raw)
            else:
                self.assertEqual(
                    audit_raw_disclosure_fixture(raw), DisclosureInventory(2, 2, 0, 0, 0)
                )
            checked += 1
        self.assertEqual(checked, 600)

    def test_distinct_scopes_and_exact_paths(self):
        raw = b'{"a":{"name":1},"b":[{"name":true}],"0":{"0":null},"empty":[]}'
        policy = (
            ClaimSlot(("a", "name"), "integer"),
            ClaimSlot(("b", 0, "name"), "boolean"),
            ClaimSlot(("0", "0"), "null"),
            ClaimSlot(("empty",), "empty_array"),
        )
        self.assertEqual(
            audit_raw_disclosure_fixture(raw, required=policy), DisclosureInventory(4, 0, 0, 0, 0)
        )
        self.assertEqual(
            audit_raw_disclosure_fixture(raw, required=policy[:-1]),
            DisclosureInventory(4, 1, 0, 0, 0),
        )

    def test_encoding_characters_and_syntax(self):
        invalid = (
            b"\xef\xbb\xbf{}",
            b"\xff",
            "{}".encode("utf-16"),
            b'{"a":"\xed\xa0\x80"}',
            b'{"\\ud800":0}',
            b'{"a":"\\udfff"}',
            b'{"a":"\\ufdd0"}',
            b'{"\\uffff":null}',
            b'{"a":"\\udbff\\udfff"}',
            b'{"a":1,}',
            b'{"a":01}',
            b'{"a":"\x01"}',
            b'{"a":"unterminated}',
            b"{}{}",
            b"[]",
            b"null",
            b"",
            b"{]",
            b"}{",
            "{}",
            bytearray(b"{}"),
        )
        for raw in invalid:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                audit_raw_disclosure_fixture(raw)
        self.assertEqual(audit_raw_disclosure_fixture(b'{"a":"\\ud83c\\udf31"}').observed, 1)
        # Braces, escaped quotes and slash sequences in string content must
        # not become structural nesting.
        value = "[{" * 25 + '\\"' + "}]" * 25
        encoded = json.dumps({"a": value}).encode()
        self.assertEqual(audit_raw_disclosure_fixture(encoded).observed, 1)

    def test_exact_number_subset(self):
        slot = (ClaimSlot(("v",), "integer"),)
        for v in (0, 1, -1, MAX_EXACT_INTEGER, -MAX_EXACT_INTEGER):
            raw = json.dumps({"v": v}).encode()
            self.assertTrue(audit_raw_disclosure_fixture(raw, required=slot).within_fixture_policy)
        self.assertTrue(
            audit_raw_disclosure_fixture(b'{"v":-0}', required=slot).within_fixture_policy
        )
        for token in (
            b"9007199254740992",
            b"-9007199254740992",
            b"1" * 1000,
            b"1.0",
            b"1e0",
            b"1e400",
            b"NaN",
            b"Infinity",
            b"-Infinity",
        ):
            with self.subTest(token=token[:32]), self.assertRaises(ValueError):
                audit_raw_disclosure_fixture(b'{"v":' + token + b"}")

    def test_resource_bounds(self):
        self.assertTrue(
            audit_raw_disclosure_fixture(b"{}" + b" " * (MAX_RAW_BYTES - 2)).within_fixture_policy
        )
        with self.assertRaises(ValueError):
            audit_raw_disclosure_fixture(b"{}" + b" " * (MAX_RAW_BYTES - 1))
        valid = b'{"a":' * 8 + b"{}" + b"}" * 8
        self.assertEqual(audit_raw_disclosure_fixture(valid).observed, 1)
        for raw in (
            b'{"a":' + valid + b"}",
            b'{"a":' * 9 + b"0" + b"}" * 9,
            b'{"a":' + b"[" * 200 + b"0" + b"]" * 200 + b"}",
            json.dumps({str(i): None for i in range(64)}).encode(),
            json.dumps({"x": "y" * 1025}).encode(),
            json.dumps({"x" * 1025: None}).encode(),
        ):
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                audit_raw_disclosure_fixture(raw)
        self.assertEqual(
            audit_raw_disclosure_fixture(
                json.dumps({str(i): None for i in range(63)}).encode()
            ).observed,
            63,
        )
        self.assertEqual(
            audit_raw_disclosure_fixture(json.dumps({"x" * 1024: "y" * 1024}).encode()).observed,
            1,
        )

    def test_preparse_bounds(self):
        # Invalid nesting or raw size must fail before the JSON decoder runs.
        for raw in (
            b'{"a":' + b"[" * 20 + b"0" + b"]" * 20 + b"}",
            b"{}" + b" " * MAX_RAW_BYTES,
        ):
            with patch("rapply.raw_disclosure_fixture.json.loads") as decoder:
                with self.assertRaises(ValueError):
                    audit_raw_disclosure_fixture(raw)
                decoder.assert_not_called()

    def test_valid_round_trip_and_discrepancies(self):
        payload = {"a": [1, False, None, {}, []], "b": "fictional"}
        policy = (
            ClaimSlot(("a", 0), "integer"),
            ClaimSlot(("a", 1), "integer"),
            ClaimSlot(("a", 2), "null"),
            ClaimSlot(("a", 3), "empty_object"),
            ClaimSlot(("a", 4), "empty_array"),
            ClaimSlot(("absent",), "string"),
        )
        fixed = (ClaimSlot(("b",), "string"), ClaimSlot(("missing",), "string"))
        expected = DisclosureInventory(6, 0, 1, 1, 1)
        for ordered in (payload, dict(reversed(list(payload.items())))):
            for ascii_only in (True, False):
                raw = json.dumps(ordered, ensure_ascii=ascii_only).encode()
                self.assertEqual(
                    audit_raw_disclosure_fixture(raw, required=policy, approved_fixed=fixed),
                    expected,
                )
        self.assertEqual(audit_disclosure(payload, required=policy, approved_fixed=fixed), expected)
        self.assertNotIn("fictional", repr(expected))
        # No returned error string repeats fixture names/values.
        with self.assertRaisesRegex(ValueError, "^duplicate fixture member$"):
            audit_raw_disclosure_fixture(b'{"synthetic-private":0,"synthetic-private":1}')
