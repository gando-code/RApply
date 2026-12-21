"""Read-only blocking-pair audit for a small fictional introduction snapshot."""

from collections import defaultdict
from dataclasses import dataclass

Pair = tuple[str, str]


@dataclass(frozen=True)
class BlockingPairAudit:
    """Witness sets under three definitions, not employment decisions."""

    weak_blocks: tuple[Pair, ...]
    strong_blocks: tuple[Pair, ...]
    super_blocks: tuple[Pair, ...]


def audit_blocking_pairs(
    ranks: dict[Pair, tuple[int, int]],
    capacity: dict[str, int],
    proposed: tuple[Pair, ...],
) -> BlockingPairAudit:
    """Audit one feasible hypothetical allocation; never choose or execute one.

    Each edge is explicitly mutually acceptable in the fictional snapshot.
    Ranks are local ordinal tiers (lower is preferred, equal is a stated tie),
    candidate over jobs and job over candidates, respectively. All listed
    edges are preferred to being unmatched or a vacant slot; absent edges
    are outside the model. Unknown preferences are not ties. A job's
    preferences are responsive to individual ranks, not team composition.
    At most one slot per candidate; capacities may be zero.
    Weak stability excludes pairs where both strictly prefer the change;
    strong also excludes pairs with one strict and the other indifferent;
    super additionally excludes pairs with both indifferent. These nested
    witness sets do not imply universal welfare, fairness, or consent.
    """
    if len(ranks) > 18 or len(capacity) > 18 or len(proposed) > 18:
        raise ValueError("small research fixture bound")
    if any(
        type(job) is not str or not job.strip() or type(slots) is not int or slots < 0
        for job, slots in capacity.items()
    ):
        raise ValueError("invalid capacity")

    for pair, tier in ranks.items():
        if (
            type(pair) is not tuple
            or len(pair) != 2
            or any(type(part) is not str or not part.strip() for part in pair)
            or pair[1] not in capacity
            or type(tier) is not tuple
            or len(tier) != 2
            or any(type(rank) is not int or rank < 0 for rank in tier)
        ):
            raise ValueError("invalid edge or unknown ordinal rank")

    assigned: dict[str, str] = {}
    held: dict[str, list[int]] = defaultdict(list)
    for pair in proposed:
        if (
            type(pair) is not tuple
            or len(pair) != 2
            or any(type(part) is not str for part in pair)
            or pair not in ranks
            or pair[0] in assigned
        ):
            raise ValueError("allocation outside snapshot or duplicate candidate")
        candidate, job = pair
        assigned[candidate] = job
        held[job].append(ranks[pair][1])
        if len(held[job]) > capacity[job]:
            raise ValueError("allocation exceeds capacity")

    weak: list[Pair] = []
    strong: list[Pair] = []
    super_: list[Pair] = []
    for pair, (candidate_rank, job_rank) in sorted(ranks.items()):
        candidate, job = pair
        current = assigned.get(candidate)
        if current == job or capacity[job] == 0:
            continue

        if current is None:
            candidate_strict = candidate_nonstrict = True
        else:
            current_rank = ranks[(candidate, current)][0]
            candidate_strict = candidate_rank < current_rank
            candidate_nonstrict = candidate_rank <= current_rank

        occupants = held[job]
        if len(occupants) < capacity[job]:
            job_strict = job_nonstrict = True
        else:
            worst = max(occupants)
            job_strict = job_rank < worst
            job_nonstrict = job_rank <= worst

        if candidate_nonstrict and job_nonstrict:
            super_.append(pair)
            if candidate_strict or job_strict:
                strong.append(pair)
            if candidate_strict and job_strict:
                weak.append(pair)
    return BlockingPairAudit(tuple(weak), tuple(strong), tuple(super_))
