"""Raw-byte boundary diagnostic for small, fictional disclosure objects.

This is deliberately narrower than JSON: integer-only exact-number fixtures.
Not a credential decoder, canonicalizer, protocol validator or authorization gate.
"""

import json

from rapply.disclosure_inventory import (
    MAX_DEPTH,
    MAX_TEXT,
    ClaimSlot,
    DisclosureInventory,
    audit_disclosure,
)

MAX_RAW_BYTES = 16_384
MAX_EXACT_INTEGER = (1 << 53) - 1


def _bounded_nesting(text: str) -> None:
    # The standard JSON parser checks grammar. This preliminary pass only
    # caps structural nesting before parsing, ignoring brackets inside strings.
    depth = 0
    quoted = False
    escaped = False
    for ch in text:
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch in "{[":
            depth += 1
            if depth > MAX_DEPTH + 1:
                raise ValueError("fixture nesting limit")
        elif ch in "}]":
            depth -= 1
            if depth < 0:
                raise ValueError("invalid fixture structure")


def _check_string(value: str) -> None:
    if len(value) > MAX_TEXT:
        raise ValueError("fixture text limit")
    for codepoint in map(ord, value):
        if (
            0xD800 <= codepoint <= 0xDFFF
            or 0xFDD0 <= codepoint <= 0xFDEF
            or codepoint & 0xFFFF in (0xFFFE, 0xFFFF)
        ):
            raise ValueError("invalid fixture character")


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        _check_string(key)
        if key in result:
            raise ValueError("duplicate fixture member")
        result[key] = value
    return result


def _exact_int(token: str) -> int:
    if len(token.lstrip("-")) > 16:
        raise ValueError("fixture integer limit")
    result = int(token)
    if abs(result) > MAX_EXACT_INTEGER:
        raise ValueError("fixture integer limit")
    return result


def _reject_other_number(_token: str) -> None:
    raise ValueError("unsupported fixture number")


def _check_strings(value: object) -> None:
    if type(value) is str:
        _check_string(value)
    elif type(value) is dict:
        for item in value.values():
            _check_strings(item)
    elif type(value) is list:
        for item in value:
            _check_strings(item)


def audit_raw_disclosure_fixture(
    raw: bytes,
    *,
    required: tuple[ClaimSlot, ...] = (),
    optional: tuple[ClaimSlot, ...] = (),
    approved_fixed: tuple[ClaimSlot, ...] = (),
) -> DisclosureInventory:
    """Reject ambiguous/oversized fixture bytes before normalized inventory.

    UTF-8 only, no BOM, unique decoded names per object, no Unicode
    normalization, no surrogate/noncharacter code points. Integer tokens
    only, with magnitude <= 2**53-1; decimal/exponent forms are deliberately
    unsupported. Signed zero is the same integer as zero. The existing
    inventory enforces object root, value kinds, exact paths and node bounds.
    Raises ValueError for invalid fixtures; never returns the normalized object.
    """
    if type(raw) is not bytes or len(raw) > MAX_RAW_BYTES:
        raise ValueError("invalid fixture bytes or size")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise ValueError("invalid fixture encoding") from None
    _bounded_nesting(text)
    try:
        payload = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_int=_exact_int,
            parse_float=_reject_other_number,
            parse_constant=_reject_other_number,
        )
    except (json.JSONDecodeError, RecursionError):
        raise ValueError("invalid fixture JSON") from None
    _check_strings(payload)
    return audit_disclosure(
        payload, required=required, optional=optional, approved_fixed=approved_fixed
    )
