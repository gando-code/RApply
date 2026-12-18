"""SQLite local transaction model; synthetic only, no network or real payments."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from rapply.core import digest


class Rejected(ValueError):
    pass


class Ledger:
    """Grant ancestry, revocation, bounded budgets, idempotency and event chain.

    All authorizations in this local prototype originate from trusted fixture code.
    No token signature, authenticated principal, real receiver, or external commit.
    """

    def __init__(self, path: Path):
        self.path = path
        with self.tx() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS grants(
              id TEXT PRIMARY KEY, parent TEXT REFERENCES grants(id),
              actor TEXT NOT NULL, action TEXT NOT NULL, recipient TEXT NOT NULL,
              cap INTEGER NOT NULL CHECK(cap>=0), expires INTEGER NOT NULL,
              revoked INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS budgets(id TEXT PRIMARY KEY,
              remaining INTEGER NOT NULL CHECK(remaining>=0));
            CREATE TABLE IF NOT EXISTS actions(id TEXT PRIMARY KEY, grant_id TEXT,
              payload_digest TEXT NOT NULL, state TEXT NOT NULL, amount INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,
              kind TEXT NOT NULL, payload TEXT NOT NULL, prev TEXT NOT NULL, hash TEXT NOT NULL);
            """)

    @contextmanager
    def tx(self):
        db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        try:
            yield db
        except BaseException:
            db.rollback()
            raise
        else:
            db.commit()
        finally:
            db.close()

    def _log(self, db, kind: str, payload: str) -> None:
        row = db.execute("SELECT hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
        prev = row["hash"] if row else "genesis"
        h = digest([prev, kind, payload])
        db.execute(
            "INSERT INTO events(kind,payload,prev,hash) VALUES(?,?,?,?)", (kind, payload, prev, h)
        )

    def seed_budget(self, ident: str, cents: int) -> None:
        with self.tx() as db:
            db.execute("INSERT INTO budgets VALUES(?,?)", (ident, cents))

    def issue(
        self,
        ident: str,
        actor: str,
        action: str,
        recipient: str,
        cap: int,
        expires: int,
        parent: str | None = None,
    ) -> None:
        if cap < 0:
            raise Rejected("negative cap")
        with self.tx() as db:
            if parent:
                p = db.execute("SELECT * FROM grants WHERE id=?", (parent,)).fetchone()
                if (
                    not p
                    or p["revoked"]
                    or p["action"] != action
                    or p["recipient"] != recipient
                    or cap > p["cap"]
                    or expires > p["expires"]
                ):
                    raise Rejected("delegation broadens authority")
            db.execute(
                "INSERT INTO grants(id,parent,actor,action,recipient,cap,expires) "
                "VALUES(?,?,?,?,?,?,?)",
                (ident, parent, actor, action, recipient, cap, expires),
            )
            self._log(db, "grant", ident)

    def revoke(self, ident: str) -> None:
        with self.tx() as db:
            if db.execute("UPDATE grants SET revoked=1 WHERE id=?", (ident,)).rowcount != 1:
                raise Rejected("unknown grant")
            self._log(db, "revoke", ident)

    def _chain(self, db, ident: str, now: int):
        chain = []
        seen = set()
        while ident:
            if ident in seen:
                raise Rejected("cycle")
            seen.add(ident)
            g = db.execute("SELECT * FROM grants WHERE id=?", (ident,)).fetchone()
            if not g or g["revoked"] or now >= g["expires"]:
                raise Rejected("grant invalid")
            chain.append(g)
            ident = g["parent"]
        return chain

    def reserve(
        self,
        key: str,
        grant: str,
        actor: str,
        action: str,
        recipient: str,
        amount: int,
        budget: str,
        now: int,
        revision: int,
        approved_revision: int,
    ) -> str:
        if amount < 0 or revision != approved_revision:
            raise Rejected("invalid amount or stale revision")
        payload = digest([grant, actor, action, recipient, amount, budget, revision])
        with self.tx() as db:
            existing = db.execute("SELECT * FROM actions WHERE id=?", (key,)).fetchone()
            if existing:
                if existing["payload_digest"] != payload:
                    raise Rejected("idempotency conflict")
                return str(existing["state"])
            chain = self._chain(db, grant, now)
            g = chain[0]
            if (g["actor"], g["action"], g["recipient"]) != (actor, action, recipient):
                raise Rejected("scope mismatch")
            for ancestor in chain:
                # Sum prior reservations for descendant grants across the ancestry.
                spent = db.execute(
                    """
                  WITH RECURSIVE descendants(id) AS (
                    SELECT ? UNION ALL SELECT grants.id FROM grants
                    JOIN descendants ON grants.parent=descendants.id
                  )
                  SELECT COALESCE(SUM(amount),0) FROM actions
                  WHERE grant_id IN (SELECT id FROM descendants)
                """,
                    (ancestor["id"],),
                ).fetchone()[0]
                if spent + amount > ancestor["cap"]:
                    raise Rejected("grant cap exhausted")
            changed = db.execute(
                "UPDATE budgets SET remaining=remaining-? WHERE id=? AND remaining>=?",
                (amount, budget, amount),
            ).rowcount
            if changed != 1:
                raise Rejected("insufficient resources")
            db.execute(
                "INSERT INTO actions VALUES(?,?,?,?,?)", (key, grant, payload, "reserved", amount)
            )
            self._log(db, "reserved", key)
        return "reserved"

    def state(self, key: str, new: str, receipt_verified_fixture: bool = False) -> str:
        """Model receipt/reconciliation; boolean is fixture, not a real signature."""
        with self.tx() as db:
            row = db.execute("SELECT state FROM actions WHERE id=?", (key,)).fetchone()
            if not row:
                raise Rejected("unknown action")
            old = row["state"]
            allowed = {"reserved": {"unknown"}, "unknown": {"confirmed", "rejected"}}
            if new not in allowed.get(old, set()):
                raise Rejected("invalid transition")
            if new in {"confirmed", "rejected"} and not receipt_verified_fixture:
                raise Rejected("unverified receipt")
            db.execute("UPDATE actions SET state=? WHERE id=?", (new, key))
            self._log(db, new, key)
        return new

    def remaining(self, budget: str) -> int:
        with self.tx() as db:
            row = db.execute("SELECT remaining FROM budgets WHERE id=?", (budget,)).fetchone()
            return int(row["remaining"])

    def audit_valid(self) -> bool:
        with self.tx() as db:
            prev = "genesis"
            for row in db.execute("SELECT * FROM events ORDER BY seq"):
                if row["prev"] != prev or row["hash"] != digest(
                    [prev, row["kind"], row["payload"]]
                ):
                    return False
                prev = row["hash"]
        return True
