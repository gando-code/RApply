"""Synthetic diagnostic: not production verification. Standard library only."""

import json
from itertools import permutations


def run():
    orders = [
        p
        for p in permutations(("Ac", "Ax", "Bc", "Bx", "R"))
        if p.index("Ac") < p.index("Ax") and p.index("Bc") < p.index("Bx")
    ]

    def sim(p, atomic):
        money = 100
        revoked = False
        cached = {}
        over = post = False
        for x in p:
            if x == "R":
                revoked = True
                continue
            if x[1] == "c":
                cached[x[0]] = not revoked and money >= 70
            elif (not revoked and money >= 70) if atomic else cached[x[0]]:
                post |= revoked
                money -= 70
                over |= money < 0
        return over, post

    results = {}
    for a in (False, True):
        vals = [sim(p, a) for p in orders]
        results["atomic" if a else "cached"] = {
            "schedules": len(vals),
            "unsafe": sum(x or y for x, y in vals),
            "overspend": sum(x for x, y in vals),
            "post_revocation": sum(y for x, y in vals),
        }
    parent = ({"discover", "prepare"}, {"A"}, 100, 50)
    cases = [
        ({"prepare"}, {"A"}, 50, 40),
        ({"submit"}, {"A"}, 50, 40),
        ({"prepare"}, {"B"}, 50, 40),
        ({"prepare"}, {"A"}, 120, 40),
        ({"prepare"}, {"A"}, 50, 60),
    ]
    d = [
        a <= parent[0] and r <= parent[1] and b <= parent[2] and t <= parent[3]
        for a, r, b, t in cases
    ]
    if d != [True, False, False, False, False] or results["atomic"]["unsafe"] != 0:
        raise RuntimeError("Legacy diagnostic acceptance criteria failed")
    return {
        "concurrent": results,
        "delegation": d,
        "limits": "Sequential enumerated model of event interleavings; no database, cryptography, network, external effects or field validation.",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
