"""Independent finite fixture checks for the freshness-only diagnostic."""

import unittest
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta, timezone
from itertools import product

from rapply.service_freshness import (
    ReviewReason as R,
)
from rapply.service_freshness import (
    ServiceSnapshot,
    diagnose_service_freshness,
)

NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)
BASE = ServiceSnapshot(
    "fictional-directory-a",
    "fictional-service-a",
    date(2026, 12, 18),
    datetime(2026, 12, 17, 12, tzinfo=UTC),
    NOW,
)


def check(snapshot=BASE, *, now=NOW, assurance=2, retrieval=1):
    return diagnose_service_freshness(
        snapshot,
        as_of=now,
        max_assurance_days=assurance,
        max_retrieval_days=retrieval,
    )


class ServiceFreshnessTest(unittest.TestCase):
    def test_inclusive_windows_and_independent_clocks(self):
        old_read = replace(BASE, retrieved_at=NOW - timedelta(days=1))
        self.assertTrue(check(old_read).within_local_window)
        self.assertEqual(check(old_read, retrieval=0).reasons, (R.OLD_RETRIEVAL,))
        self.assertEqual(check(BASE, assurance=1).reasons, (R.OLD_ASSURANCE,))
        # A recent fetch or modification cannot renew missing assurance.
        self.assertIn(R.MISSING_ASSURANCE, check(replace(BASE, assured_date=None)).reasons)
        old_assurance = replace(BASE, assured_date=date(2026, 12, 1))
        self.assertIn(R.OLD_ASSURANCE, check(old_assurance).reasons)
        self.assertIn(R.CHANGED_AFTER_ASSURANCE, check(old_assurance).reasons)

    def test_date_only_ordering_and_missing_provenance(self):
        same_day = replace(BASE, last_modified=datetime(2026, 12, 18, tzinfo=UTC))
        self.assertEqual(check(same_day).reasons, (R.SAME_DAY_ORDER_UNKNOWN,))
        later = replace(BASE, last_modified=NOW)
        self.assertEqual(check(later).reasons, (R.CHANGED_AFTER_ASSURANCE,))
        self.assertEqual(
            check(replace(BASE, last_modified=None)).reasons, (R.MISSING_MODIFICATION,)
        )
        self.assertEqual(
            check(replace(BASE, source_id=" ", service_id="")).reasons,
            (R.MISSING_SOURCE, R.MISSING_SERVICE),
        )

    def test_future_and_snapshot_inconsistency(self):
        future = replace(
            BASE,
            retrieved_at=NOW + timedelta(hours=1),
            last_modified=NOW + timedelta(minutes=1),
            assured_date=NOW.date() + timedelta(days=1),
        )
        self.assertEqual(
            check(future).reasons,
            (
                R.FUTURE_RETRIEVAL,
                R.FUTURE_ASSURANCE,
                R.ASSURANCE_AFTER_RETRIEVAL,
                R.FUTURE_MODIFICATION,
            ),
        )
        contradictory = replace(BASE, retrieved_at=NOW - timedelta(days=4))
        self.assertEqual(
            check(contradictory).reasons,
            (R.OLD_RETRIEVAL, R.ASSURANCE_AFTER_RETRIEVAL, R.MODIFICATION_AFTER_RETRIEVAL),
        )

    def test_invalid_normalization_and_policy(self):
        naive = NOW.replace(tzinfo=None)
        nonutc = NOW.astimezone(timezone(timedelta(hours=1)))
        self.assertEqual(
            check(
                replace(BASE, retrieved_at=naive, last_modified=nonutc, assured_date=NOW)
            ).reasons,
            (R.INVALID_RETRIEVAL, R.INVALID_ASSURANCE, R.INVALID_MODIFICATION),
        )
        for invalid in (-1, 3651, True, 1.5, "1"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                check(assurance=invalid)
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                check(retrieval=invalid)
        for invalid in (naive, nonutc, NOW.date(), None):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                check(now=invalid)

    def test_retrieval_age_microsecond_boundary(self):
        modified = NOW - timedelta(days=3)
        assured = (NOW - timedelta(days=2)).date()
        snapshot = replace(
            BASE,
            last_modified=modified,
            assured_date=assured,
            retrieved_at=NOW - timedelta(days=1, microseconds=1),
        )
        self.assertEqual(check(snapshot).reasons, (R.OLD_RETRIEVAL,))

    def test_exhaustive_integer_day_oracle(self):
        # Independent scalar truth conditions, with noon timestamps and
        # offsets relative to the evaluation day. No use of ReviewReason or
        # of implementation helpers to determine the expected classification.
        offsets = (None, -3, -2, -1, 0, 1)
        count = 0
        for a, m, r, aw, rw in product(offsets, offsets, offsets[1:], range(3), range(3)):
            expected = a is not None and m is not None and -rw <= r <= 0 and -aw <= a <= r and m < a
            snapshot = replace(
                BASE,
                assured_date=None if a is None else NOW.date() + timedelta(days=a),
                last_modified=None if m is None else NOW + timedelta(days=m),
                retrieved_at=NOW + timedelta(days=r),
            )
            result = check(snapshot, assurance=aw, retrieval=rw)
            self.assertEqual(result.within_local_window, expected, (a, m, r, aw, rw))
            if expected:
                self.assertEqual(result.reasons, ())
            else:
                self.assertTrue(result.reasons)
            count += 1
        self.assertEqual(count, 1620)


if __name__ == "__main__":
    unittest.main()
