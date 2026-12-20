"""Synthetic, read-only service directory freshness diagnostics inspired by HSDS."""

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from enum import StrEnum


class ReviewReason(StrEnum):
    MISSING_SOURCE = "missing_source"
    MISSING_SERVICE = "missing_service"
    INVALID_RETRIEVAL = "invalid_retrieval"
    FUTURE_RETRIEVAL = "future_retrieval"
    OLD_RETRIEVAL = "old_retrieval"
    MISSING_ASSURANCE = "missing_assurance"
    INVALID_ASSURANCE = "invalid_assurance"
    FUTURE_ASSURANCE = "future_assurance"
    ASSURANCE_AFTER_RETRIEVAL = "assurance_after_retrieval"
    OLD_ASSURANCE = "old_assurance"
    MISSING_MODIFICATION = "missing_modification"
    INVALID_MODIFICATION = "invalid_modification"
    FUTURE_MODIFICATION = "future_modification"
    MODIFICATION_AFTER_RETRIEVAL = "modification_after_retrieval"
    CHANGED_AFTER_ASSURANCE = "changed_after_assurance"
    SAME_DAY_ORDER_UNKNOWN = "same_day_order_unknown"


@dataclass(frozen=True)
class ServiceSnapshot:
    """Fictional normalized metadata only; not a full HSDS service object."""

    source_id: str
    service_id: str
    assured_date: date | None
    last_modified: datetime | None
    retrieved_at: datetime


@dataclass(frozen=True)
class FreshnessDiagnostic:
    """Empty reasons means only that the local metadata checks passed."""

    reasons: tuple[ReviewReason, ...]

    @property
    def within_local_window(self) -> bool:
        return not self.reasons


def _utc_datetime(value: object) -> bool:
    # Require normalized UTC explicitly rather than silently guessing a timezone
    # or executing arbitrary custom tzinfo conversion code.
    return type(value) is datetime and value.tzinfo is UTC


def diagnose_service_freshness(
    snapshot: ServiceSnapshot,
    *,
    as_of: datetime,
    max_assurance_days: int,
    max_retrieval_days: int,
) -> FreshnessDiagnostic:
    """Assess timestamps under caller-supplied, nonstandard research windows.

    UTC calendar days for assurance, elapsed 24-hour days for retrieval;
    boundaries inclusive. Assume the upstream date denotes a UTC calendar
    date, without time of day: same-day modification ordering is unknown.
    Both dates are necessary in this conservative local diagnostic. No
    contact, source authentication, service availability, eligibility,
    ranking, enrollment, or referral is inferred, even on an empty result.
    Missing or ambiguous metadata calls for review, not exclusion.
    """
    if not _utc_datetime(as_of):
        raise ValueError("as_of must be a normalized UTC datetime")
    for limit in (max_assurance_days, max_retrieval_days):
        if type(limit) is not int or not 0 <= limit <= 3650:
            raise ValueError("research windows must be integer days in [0, 3650]")

    reasons: list[ReviewReason] = []
    if type(snapshot.source_id) is not str or not snapshot.source_id.strip():
        reasons.append(ReviewReason.MISSING_SOURCE)
    if type(snapshot.service_id) is not str or not snapshot.service_id.strip():
        reasons.append(ReviewReason.MISSING_SERVICE)

    retrieved = snapshot.retrieved_at
    retrieval_valid = _utc_datetime(retrieved)
    if not retrieval_valid:
        reasons.append(ReviewReason.INVALID_RETRIEVAL)
    elif retrieved > as_of:
        reasons.append(ReviewReason.FUTURE_RETRIEVAL)
    elif as_of - retrieved > timedelta(days=max_retrieval_days):
        reasons.append(ReviewReason.OLD_RETRIEVAL)

    assured = snapshot.assured_date
    assurance_valid = type(assured) is date
    if assured is None:
        reasons.append(ReviewReason.MISSING_ASSURANCE)
    elif not assurance_valid:
        reasons.append(ReviewReason.INVALID_ASSURANCE)
    else:
        if assured > as_of.date():
            reasons.append(ReviewReason.FUTURE_ASSURANCE)
        if retrieval_valid and assured > retrieved.date():
            reasons.append(ReviewReason.ASSURANCE_AFTER_RETRIEVAL)
        if (as_of.date() - assured).days > max_assurance_days:
            reasons.append(ReviewReason.OLD_ASSURANCE)

    modified = snapshot.last_modified
    if modified is None:
        reasons.append(ReviewReason.MISSING_MODIFICATION)
    elif not _utc_datetime(modified):
        reasons.append(ReviewReason.INVALID_MODIFICATION)
    else:
        if modified > as_of:
            reasons.append(ReviewReason.FUTURE_MODIFICATION)
        if retrieval_valid and modified > retrieved:
            reasons.append(ReviewReason.MODIFICATION_AFTER_RETRIEVAL)
        if assurance_valid:
            if modified.date() > assured:
                reasons.append(ReviewReason.CHANGED_AFTER_ASSURANCE)
            elif modified.date() == assured:
                reasons.append(ReviewReason.SAME_DAY_ORDER_UNKNOWN)

    return FreshnessDiagnostic(tuple(reasons))
