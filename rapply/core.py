"""Deterministic, small-scope research primitives. Not production authorization."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from itertools import combinations
from typing import Any


def canonical(obj: Any) -> bytes:
    """Local stable JSON, NOT a full RFC 8785 implementation."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(obj: Any) -> str:
    return hashlib.sha256(canonical(obj)).hexdigest()


@dataclass(frozen=True)
class Evidence:
    skill: str
    issuer: str
    status: str
    expires: int
    subject: str
    evidence_id: str

    def usable(self, subject: str, now: int, trusted_issuers: set[str]) -> bool:
        # In this synthetic model, trusted_issuers and status are test fixtures,
        # not cryptographic validation or an actual credential registry.
        return (
            self.subject == subject
            and self.issuer in trusted_issuers
            and self.status == "verified_fixture"
            and self.expires > now
            and bool(self.evidence_id)
        )


@dataclass(frozen=True)
class Opportunity:
    job_id: str
    revision: int
    expires: int
    required: tuple[str, ...]
    pay_cents_hour: int
    remote: bool
    capacity: int
    active: bool = True

    def valid(self, now: int) -> bool:
        return self.active and now < self.expires and self.capacity > 0


@dataclass(frozen=True)
class Candidate:
    ref: str
    minimum_pay_cents_hour: int
    remote_only: bool
    evidence: tuple[Evidence, ...]


def match(candidate: Candidate, job: Opportunity, now: int, issuers: set[str]) -> dict[str, Any]:
    """Opportunity discovery recommendation only; never hiring or rejection."""
    verified = {e.skill for e in candidate.evidence if e.usable(candidate.ref, now, issuers)}
    missing = sorted(set(job.required) - verified)
    conflicts = []
    if not job.valid(now):
        conflicts.append("opportunity_not_current")
    if job.pay_cents_hour < candidate.minimum_pay_cents_hour:
        conflicts.append("candidate_pay_floor")
    if candidate.remote_only and not job.remote:
        conflicts.append("candidate_work_mode")
    status = "clarify" if missing else "potential_intro"
    if conflicts:
        status = "review_conflict"
    return {
        "candidate": candidate.ref,
        "job": job.job_id,
        "revision": job.revision,
        "status": status,
        "unverified_requirements": missing,
        "preference_conflicts": conflicts,
        "verified_overlap": sorted(verified & set(job.required)),
        "not_a_hiring_decision": True,
    }


def minimal_disclosure(payload: dict[str, Any], permitted: set[str]) -> dict[str, Any]:
    """Field allowlist; does not provide anonymity or cryptographic privacy."""
    return {k: v for k, v in payload.items() if k in permitted}


def training_path(gaps: set[str], offers: list[dict[str, Any]], cap: int) -> list[dict[str, Any]]:
    """Only opt-in, directly relevant, funded and nonproductive-work fixtures."""
    return sorted(
        (
            o
            for o in offers
            if o["skill"] in gaps
            and o["opt_in"]
            and o["funded"]
            and not o["unpaid_productive_work"]
            and 0 <= o["cost_cents"] <= cap
        ),
        key=lambda o: (o["cost_cents"], o["id"]),
    )


def allocate(edges: list[tuple[str, str, int]], capacity: dict[str, int]) -> dict[str, Any]:
    """Exact small-instance enumeration; consented introductions only, max 18 edges.

    Score is an illustrative preference index, not a score of human worth.
    Maximize number of feasible opt-in intros then total score; no compelled allocation.
    """
    if len(edges) > 18 or any(v < 0 for v in capacity.values()):
        raise ValueError("small research fixture bound")
    best: tuple[int, int] = (-1, -1)
    chosen: tuple[tuple[str, str, int], ...] = ()
    for size in range(len(edges) + 1):
        for seq in combinations(edges, size):
            if len({e[0] for e in seq}) != len(seq):
                continue
            if any(sum(e[1] == j for e in seq) > capacity.get(j, 0) for j in {e[1] for e in seq}):
                continue
            value = (size, sum(e[2] for e in seq))
            if value > best:
                best, chosen = value, seq
    return {"count": best[0], "score": best[1], "introductions": list(chosen)}


def outcome_bounds(n: int, observed: int, successes: int) -> tuple[float, float]:
    if not 0 <= successes <= observed <= n or n == 0:
        raise ValueError("invalid observed sample")
    return successes / n, (successes + n - observed) / n


@dataclass(frozen=True)
class Interface:
    requires: frozenset[str]
    guarantees: frozenset[str]


def composable(upstream: Interface, downstream: Interface) -> bool:
    return downstream.requires <= upstream.guarantees


def profile_roundtrip(c: Candidate) -> dict[str, Any]:
    return json.loads(canonical(asdict(c)))
