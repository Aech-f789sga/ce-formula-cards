"""Merge the remaining duplicate entries and repair copied definitions.

The source decks occasionally repeat an entry under two names (Gage / Relative
Pressure, Strip / Continuous footing, Basic capacity / Road capacity, Tangent
runout / Tangent run out) or copy one definition onto a neighbouring term
(Fill or embankment, Distance gaps, Profile, Mean Sea level).  Each pair is
merged into one card with a definition that fits both names, and saved marks
on the removed name follow the surviving card.
"""

import json
import re
from collections import defaultdict

SRC = "../terms.js"
OUT = "../terms.js"

ORDER = ["geotech", "hydraulics", "structural", "highway", "ports"]

# removed key -> surviving key
MERGE = {
    "relative-pressure": "gage-pressure",
    "continuous-footing": "strip-footing",
    "road-capacity": "basic-capacity",
    "tangent-run-out": "tangent-runout-tro",
}

FIX = {
    "gage-pressure":
        "Pressure above or below the atmosphere; also called relative pressure. "
        "It can be measured by pressure gauges or manometers.",
    "strip-footing":
        "Also called a continuous footing: a horizontally long footing supporting a wall. "
        "Usually a shallow footing.",
    "fill-or-embankment":
        "The existing ground is below the construction section.",
    "distance-gaps":
        "The distance between the rear of one vehicle and the front of the following vehicle in a traffic stream.",
    "profile":
        "This view has elevation as its vertical axis and horizontal distance, measured along the "
        "centerline, as its horizontal axis.",
    "mean-sea-level":
        "The average height of the sea surface over a 19-year period.",
    "tangent-runout-tro":
        "Is the length of superelevation development from the normal cross slope to the zero cross slope "
        "point on the tangent; also called tangent run out.",
}

STOP = set(
    """a an the of to in for on at by with from and or is are was were be been being
    that this these those it its as which who whom whose when where while than then
    can may shall will would should could not no nor but if so such into over under
    between within without about above below more most less least other another
    same each any all both few many some own only very too also use used using""".split()
)


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 2 and w not in STOP}


def compute_near(items):
    toks = [tokens(i["t"]) for i in items]
    dtoks = [tokens(i["d"]) for i in items]
    by_cat = defaultdict(list)
    for idx, it in enumerate(items):
        by_cat[it["cat"]].append(idx)
    for idx, it in enumerate(items):
        scored = []
        for j in by_cat[it["cat"]]:
            if j == idx:
                continue
            other = items[j]
            s = 0.0
            if other["sec"] and other["sec"] == it["sec"]:
                s += 4.0
            a, b = toks[idx], toks[j]
            if a and b:
                s += 6.0 * len(a & b) / len(a | b)
            da, db = dtoks[idx], dtoks[j]
            if da and db:
                s += 5.0 * len(da & db) / len(da | db)
            s -= 0.35 * abs(len(it["t"]) - len(other["t"]))
            s += 0.8 if abs(len(it["t"].split()) - len(other["t"].split())) <= 1 else 0
            scored.append((s, j))
        scored.sort(reverse=True)
        it["near"] = [j for _, j in scored[:16]]


def main():
    src = open(SRC, encoding="utf-8").read()
    payload = json.loads(src[src.index("{"): src.rindex("}") + 1])
    items = [it for it in payload["items"] if it["k"] not in MERGE]
    have = {it["k"] for it in items}
    for k in MERGE.values():
        assert k in have, k
    for it in items:
        if it["k"] in FIX:
            it["d"] = FIX[it["k"]]

    for n, it in enumerate(items):
        it["i"] = n
    compute_near(items)

    out = [{
        "i": it["i"], "k": it["k"], "cat": it["cat"], "sec": it["sec"],
        "t": it["t"], "d": it["d"], "p": it["p"], "near": it["near"],
    } for it in items]

    counts = defaultdict(int)
    for it in out:
        counts[it["cat"]] += 1
    cats = []
    for c in payload["cats"]:
        c = dict(c)
        c["count"] = counts[c["id"]]
        cats.append(c)

    legacy = [MERGE.get(k, k) for k in payload["legacy"]]

    payload = {"cats": cats, "items": out, "legacy": legacy}
    js = "window.TERMS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(OUT, "w", encoding="utf-8").write(js)

    print("items ->", len(out))
    for c in cats:
        print(f"  {c['name']:26s} {c['count']:4d}")


if __name__ == "__main__":
    main()
