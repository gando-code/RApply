"""Bounded, read-only inventory of normalized fictional credential presentations.

Not a serializer, redactor, authorization decision, wallet, or cryptographic verifier.
No values or paths are returned. Counts can still be sensitive outside fixtures.
"""

from dataclasses import dataclass
from math import isfinite

Path = tuple[str | int, ...]
MAX_NODES = 64
MAX_DEPTH = 8
MAX_TEXT = 1024
MAX_INT_BITS = 256
_KINDS = frozenset(
    {"string", "integer", "number", "boolean", "null", "empty_object", "empty_array"}
)


@dataclass(frozen=True)
class ClaimSlot:
    path: Path
    kind: str


@dataclass(frozen=True)
class DisclosureInventory:
    observed: int
    unexpected: int
    missing_required: int
    missing_fixed: int
    wrong_kind: int

    @property
    def within_fixture_policy(self) -> bool:
        return not (
            self.unexpected or self.missing_required or self.missing_fixed or self.wrong_kind
        )


def _validate_path(path: Path) -> None:
    if type(path) is not tuple or not 1 <= len(path) <= MAX_DEPTH or type(path[0]) is not str:
        raise ValueError("invalid claim path")
    for part in path:
        if type(part) is str and len(part) <= MAX_TEXT:
            continue
        if type(part) is int and 0 <= part < MAX_NODES:
            continue
        raise ValueError("invalid claim path segment")


def _policy(
    required: tuple[ClaimSlot, ...],
    optional: tuple[ClaimSlot, ...],
    approved_fixed: tuple[ClaimSlot, ...],
) -> dict[Path, str]:
    groups = (required, optional, approved_fixed)
    if any(type(group) is not tuple for group in groups) or sum(map(len, groups)) > MAX_NODES:
        raise ValueError("invalid policy size")
    slots: dict[Path, str] = {}
    containers: dict[Path, type] = {}
    for group in groups:
        for slot in group:
            if type(slot) is not ClaimSlot:
                raise ValueError("invalid claim slot")
            _validate_path(slot.path)
            if type(slot.kind) is not str or slot.kind not in _KINDS:
                raise ValueError("invalid claim kind")
            if slot.path in slots:
                raise ValueError("overlapping claim paths")
            slots[slot.path] = slot.kind
            for depth, segment in enumerate(slot.path):
                parent = slot.path[:depth]
                container = dict if type(segment) is str else list
                if containers.setdefault(parent, container) is not container:
                    raise ValueError("incompatible container policy")
    if slots.keys() & containers.keys():
        raise ValueError("overlapping claim paths")
    return slots


def _inventory(payload: dict) -> dict[Path, str]:
    if type(payload) is not dict:
        raise ValueError("expected normalized object")
    leaves: dict[Path, str] = {}
    seen = 0

    def visit(value: object, path: Path) -> None:
        nonlocal seen
        seen += 1
        if seen > MAX_NODES or len(path) > MAX_DEPTH:
            raise ValueError("fixture exceeds traversal bounds")
        kind = type(value)
        if kind is dict or kind is list:
            if len(value) > MAX_NODES - seen:
                raise ValueError("fixture exceeds traversal bounds")
            if kind is dict:
                for key, child in value.items():
                    if type(key) is not str or len(key) > MAX_TEXT:
                        raise ValueError("invalid object key")
                    visit(child, (*path, key))
            else:
                for index, child in enumerate(value):
                    visit(child, (*path, index))
            if not value and path:
                leaves[path] = "empty_object" if kind is dict else "empty_array"
        elif kind is str and len(value) <= MAX_TEXT:
            leaves[path] = "string"
        elif kind is bool:
            leaves[path] = "boolean"
        elif kind is int and value.bit_length() <= MAX_INT_BITS:
            leaves[path] = "integer"
        elif kind is float and isfinite(value):
            leaves[path] = "number"
        elif value is None:
            leaves[path] = "null"
        else:
            raise ValueError("unsupported or oversized fixture value")

    visit(payload, ())
    return leaves


def audit_disclosure(
    payload: dict,
    *,
    required: tuple[ClaimSlot, ...] = (),
    optional: tuple[ClaimSlot, ...] = (),
    approved_fixed: tuple[ClaimSlot, ...] = (),
) -> DisclosureInventory:
    """Compare exact typed terminal paths; fixed metadata needs explicit listing.

    Missing optional slots do not fail the fixture check. Missing fixed slots do.
    Wrong kinds are counted separately from absent paths. Any unlisted terminal
    is unexpected, including nested empty containers. The root is never a claim.
    Integer keys are array indices, not string object keys. No wildcard semantics.
    """
    expected = _policy(required, optional, approved_fixed)
    observed = _inventory(payload)
    return DisclosureInventory(
        observed=len(observed),
        unexpected=len(observed.keys() - expected.keys()),
        missing_required=sum(slot.path not in observed for slot in required),
        missing_fixed=sum(slot.path not in observed for slot in approved_fixed),
        wrong_kind=sum(
            observed[path] != expected[path] for path in observed.keys() & expected.keys()
        ),
    )
