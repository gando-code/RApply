"""Exact descriptive bounds for two independent synthetic binary-outcome cohorts.

This is not an estimator of causal effects, a privacy mechanism, or a decision gate.
Only fabricated aggregate counts are intended; no applicant-level input or I/O.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

MAX_TOTAL = 1_000_000
Direction = Literal["strictly_higher", "strictly_lower", "equal", "indeterminate"]


@dataclass(frozen=True, slots=True)
class BinaryCohort:
    """Counts for a fixed synthetic cohort with observed and unobserved outcomes."""

    total: int
    observed: int
    successes: int

    def __post_init__(self) -> None:
        if any(type(count) is not int for count in (self.total, self.observed, self.successes)):
            raise TypeError("counts must be plain integers")
        if (
            not 1 <= self.total <= MAX_TOTAL
            or not 0 <= self.successes <= self.observed <= self.total
        ):
            raise ValueError(
                "require 1 <= total <= MAX_TOTAL and 0 <= successes <= observed <= total"
            )

    def rate_bounds(self) -> tuple[Fraction, Fraction]:
        """Extrema of the eventual success fraction over every possible completion."""
        return (
            Fraction(self.successes, self.total),
            Fraction(self.successes + self.total - self.observed, self.total),
        )


@dataclass(frozen=True, slots=True)
class OutcomeContrast:
    lower: Fraction
    upper: Fraction
    direction: Direction


def outcome_contrast(first: BinaryCohort, second: BinaryCohort) -> OutcomeContrast:
    """Bound first minus second; direction holds across all independent completions.

    Endpoints are attainable if each missing outcome can independently be 0 or 1.
    The interval is a hull, not a claim that every interior value is attainable.
    A bound that merely touches zero cannot establish a strictly signed direction.
    """
    first_low, first_high = first.rate_bounds()
    second_low, second_high = second.rate_bounds()
    lower = first_low - second_high
    upper = first_high - second_low
    direction: Direction = "indeterminate"
    if lower > 0:
        direction = "strictly_higher"
    elif upper < 0:
        direction = "strictly_lower"
    elif lower == upper == 0:
        direction = "equal"
    return OutcomeContrast(lower, upper, direction)
