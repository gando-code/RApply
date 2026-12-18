"""69 capability traceability experiments mapped to limited executable mechanisms.

Reuses a small, explicit scenario suite rather than claiming 69 implementations.
Each row states the tested proxy, expected outcome, and untested capability claim.
"""

from __future__ import annotations

import csv
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

from rapply.core import (
    Candidate,
    Evidence,
    Interface,
    Opportunity,
    allocate,
    composable,
    digest,
    match,
    minimal_disclosure,
    outcome_bounds,
    profile_roundtrip,
    training_path,
)
from rapply.ledger import Ledger, Rejected

NOW = 100
TRUST = {"issuer-fixture"}
EVIDENCE = Evidence("networking", "issuer-fixture", "verified_fixture", 200, "c1", "ev1")
CANDIDATE = Candidate("c1", 4000, True, (EVIDENCE,))
JOB = Opportunity("j1", 1, 200, ("networking",), 5000, True, 1)


def rejects(fn) -> bool:
    try:
        fn()
    except (Rejected, ValueError):
        return True
    return False


def ledger_case(kind: str) -> bool:
    with tempfile.TemporaryDirectory() as d:
        ledger = Ledger(Path(d) / "fixture.sqlite")
        ledger.seed_budget("training", 100)
        ledger.issue("root", "a", "reserve", "school", 100, 200)

        def call(
            key="k",
            grant="root",
            actor="a",
            action="reserve",
            recipient="school",
            amount=70,
            now=100,
            revision=1,
            approved=1,
        ):
            return ledger.reserve(
                key, grant, actor, action, recipient, amount, "training", now, revision, approved
            )

        if kind == "scope":
            return rejects(lambda: call(recipient="other")) and ledger.remaining("training") == 100
        if kind == "expiry":
            return rejects(lambda: call(now=200))
        if kind == "revoke":
            ledger.revoke("root")
            return rejects(call)
        if kind == "stale":
            return rejects(lambda: call(revision=2))
        if kind == "idempotency":
            return (
                call() == call() == "reserved"
                and ledger.remaining("training") == 30
                and rejects(lambda: call(amount=1))
            )
        if kind == "delegation":
            return (
                rejects(lambda: ledger.issue("bad", "b", "submit", "school", 10, 150, "root"))
                and rejects(lambda: ledger.issue("bad2", "b", "reserve", "other", 10, 150, "root"))
                and rejects(
                    lambda: ledger.issue("bad3", "b", "reserve", "school", 101, 150, "root")
                )
                and rejects(lambda: ledger.issue("bad4", "b", "reserve", "school", 10, 201, "root"))
            )
        if kind == "ancestry":
            ledger.issue("child", "b", "reserve", "school", 70, 180, "root")
            ledger.revoke("root")
            return rejects(lambda: call(grant="child", actor="b"))
        if kind == "concurrency":
            ledger.issue("child", "b", "reserve", "school", 70, 180, "root")

            def run(args):
                try:
                    call(*args)
                    return True
                except Rejected:
                    return False

            with ThreadPoolExecutor(max_workers=2) as pool:
                values = list(pool.map(run, [("a", "root", "a"), ("b", "child", "b")]))
            return sum(values) == 1 and ledger.remaining("training") == 30
        if kind == "receipt":
            call()
            ledger.state("k", "unknown")
            return (
                rejects(lambda: ledger.state("k", "confirmed"))
                and ledger.state("k", "confirmed", True) == "confirmed"
            )
        if kind == "unknown":
            call()
            return ledger.state("k", "unknown") == call() == "unknown"
        if kind == "audit":
            call()
            return ledger.audit_valid()
        if kind == "negative":
            return rejects(lambda: call(amount=-1)) and ledger.remaining("training") == 100
        raise ValueError("unknown scenario")


def evaluate_scenarios() -> dict[str, bool]:
    offers = [
        {
            "id": "a",
            "skill": "cloud",
            "opt_in": True,
            "funded": True,
            "unpaid_productive_work": False,
            "cost_cents": 4000,
        },
        {
            "id": "b",
            "skill": "cloud",
            "opt_in": True,
            "funded": True,
            "unpaid_productive_work": True,
            "cost_cents": 0,
        },
        {
            "id": "c",
            "skill": "cloud",
            "opt_in": False,
            "funded": True,
            "unpaid_productive_work": False,
            "cost_cents": 0,
        },
    ]
    p = allocate(
        [("a", "A", 95), ("a", "B", 94), ("b", "A", 93), ("c", "B", 92), ("c", "C", 91)],
        dict.fromkeys(["A", "B", "C"], 1),
    )
    out = {
        "roundtrip": profile_roundtrip(CANDIDATE)["ref"] == CANDIDATE.ref,
        "good_match": match(CANDIDATE, JOB, NOW, TRUST)["status"] == "potential_intro",
        "unknown_evidence": match(replace(CANDIDATE, evidence=()), JOB, NOW, TRUST)["status"]
        == "clarify",
        "evidence_expired": not replace(EVIDENCE, expires=NOW).usable("c1", NOW, TRUST),
        "wrong_subject": not EVIDENCE.usable("other", NOW, TRUST),
        "issuer_untrusted": not EVIDENCE.usable("c1", NOW, set()),
        "pay_floor": "candidate_pay_floor"
        in match(CANDIDATE, replace(JOB, pay_cents_hour=3000), NOW, TRUST)["preference_conflicts"],
        "remote": "candidate_work_mode"
        in match(CANDIDATE, replace(JOB, remote=False), NOW, TRUST)["preference_conflicts"],
        "closed": not replace(JOB, active=False).valid(NOW),
        "capacity": p["count"] == 3 and p["score"] == 278,
        "privacy": minimal_disclosure({"skill": "network", "name": "synthetic"}, {"skill"})
        == {"skill": "network"},
        "learning": [x["id"] for x in training_path({"cloud"}, offers, 5000)] == ["a"],
        "unfunded": not training_path({"cloud"}, [dict(offers[0], funded=False)], 5000),
        "composition": not composable(
            Interface(frozenset(), frozenset({"a"})), Interface(frozenset({"b"}), frozenset())
        ),
        "digest_change": digest({"pay": 1}) != digest({"pay": 2}),
        "missing_outcomes": outcome_bounds(100, 40, 32) == (0.32, 0.92),
    }
    for kind in (
        "scope",
        "expiry",
        "revoke",
        "stale",
        "idempotency",
        "delegation",
        "ancestry",
        "concurrency",
        "receipt",
        "unknown",
        "audit",
        "negative",
    ):
        out[kind] = ledger_case(kind)
    return out


# Ordered by immutable 69 prior capability IDs, one explicit proxy per capability.
PROXIES = [
    "idempotency",
    "roundtrip",
    "good_match",
    "wrong_subject",
    "closed",
    "scope",
    "unknown_evidence",
    "digest_change",
    "delegation",
    "privacy",
    "closed",
    "learning",
    "composition",
    "pay_floor",
    "privacy",
    "remote",
    "unknown",
    "learning",
    "missing_outcomes",
    "unfunded",
    "evidence_expired",
    "stale",
    "privacy",
    "composition",
    "scope",
    "unknown_evidence",
    "capacity",
    "issuer_untrusted",
    "learning",
    "missing_outcomes",
    "scope",
    "missing_outcomes",
    "composition",
    "scope",
    "stale",
    "unknown_evidence",
    "capacity",
    "unknown",
    "wrong_subject",
    "closed",
    "privacy",
    "unfunded",
    "roundtrip",
    "learning",
    "scope",
    "missing_outcomes",
    "roundtrip",
    "digest_change",
    "wrong_subject",
    "stale",
    "unfunded",
    "revoke",
    "unknown",
    "issuer_untrusted",
    "composition",
    "privacy",
    "pay_floor",
    "receipt",
    "missing_outcomes",
    "composition",
    "digest_change",
    "concurrency",
    "ancestry",
    "audit",
    "stale",
    "negative",
    "missing_outcomes",
    "unknown",
    "audit",
]


def run(registry: Path) -> dict[str, Any]:
    with registry.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 69 or len(PROXIES) != 69:
        raise ValueError(f"registry/proxy coverage mismatch: {len(rows)}/{len(PROXIES)}")
    scores = evaluate_scenarios()
    return {
        "status": "synthetic_only",
        "distinct_mechanism_scenarios": len(scores),
        "passed_scenarios": sum(scores.values()),
        "scenarios": scores,
        "capability_count": len(rows),
        "capabilities": [
            {
                "id": row["id"],
                "name": row["capability"],
                "proxy": proxy,
                "passed_proxy": scores[proxy],
                "implementation_status": "partial_proxy_only",
                "untested_full_hypothesis": row["falsification test"],
            }
            for row, proxy in zip(rows, PROXIES, strict=True)
        ],
        "limitations": "Proxy association is traceability, not 69 independently verified features. "
        "Evidence, identity, model calibration, external transactions and market outcomes remain unverified.",
    }


if __name__ == "__main__":
    result = run(Path("docs/research/capability_registry.csv"))
    print(json.dumps(result, indent=2))
    raise SystemExit(
        0 if result["passed_scenarios"] == result["distinct_mechanism_scenarios"] else 1
    )
