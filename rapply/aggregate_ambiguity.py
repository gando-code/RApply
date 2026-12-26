"""Finite ambiguity diagnostic for fabricated binary aggregate transcripts only.

No rows, identifiers, inferred values, assignments, I/O, or release decisions.
Not differential privacy, an anonymizer, or a privacy guarantee.
"""

from dataclasses import dataclass

MAX_SLOTS = 10
MAX_OBSERVATIONS = 16


@dataclass(frozen=True, slots=True)
class AggregateAmbiguity:
    """Number of compatible worlds and number of invariant anonymous slots.

    An impossible transcript has zero worlds and undefined forced-slot count.
    """

    compatible_worlds: int
    forced_slots: int | None


def aggregate_ambiguity(
    slots: int, observations: tuple[tuple[int, int], ...]
) -> AggregateAmbiguity:
    """Enumerate possible fictional binary worlds consistent with exact counts.

    Each observation is (nonempty subset bitmask, subset sum). A slot is forced
    if its value is identical in every compatible world. The empty transcript
    is allowed. Bounds are deliberately tiny; never use real applicant data.
    """
    if type(slots) is not int:
        raise TypeError("slots must be a plain integer")
    if not 1 <= slots <= MAX_SLOTS:
        raise ValueError("slot count outside fixture bounds")
    if type(observations) is not tuple:
        raise TypeError("observations must be a tuple")
    if len(observations) > MAX_OBSERVATIONS:
        raise ValueError("too many observations")
    limit = 1 << slots
    for item in observations:
        if type(item) is not tuple or len(item) != 2:
            raise TypeError("observation must be a pair")
        mask, count = item
        if type(mask) is not int or type(count) is not int:
            raise TypeError("mask and count must be plain integers")
        if not 0 < mask < limit or not 0 <= count <= mask.bit_count():
            raise ValueError("invalid subset or count")

    worlds = 0
    ever_one = 0
    always_one = limit - 1
    for world in range(limit):
        if all((world & mask).bit_count() == count for mask, count in observations):
            worlds += 1
            ever_one |= world
            always_one &= world
    if worlds == 0:
        return AggregateAmbiguity(0, None)
    return AggregateAmbiguity(worlds, slots - (ever_one ^ always_one).bit_count())
