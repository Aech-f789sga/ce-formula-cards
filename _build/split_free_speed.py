"""Split Mean free speed and Maximum free speed back into two cards.

The source glossary gives both the same sentence ("the maximum speed that can
be attained on a highway as the flow tends to zero"), but they are two
different quantities: the maximum free speed is that upper limit, while the
mean free speed is the average of the free-flow speeds of vehicles when flow
is very light.  Restore Maximum free speed as its own card.
"""

import json
import re
from collections import defaultdict

SRC = "../terms.js"
OUT = "../terms.js"

ORDER = ["geotech", "hydraulics", "structural", "highway", "ports"]

OLD_INDEX_MAX_FREE_SPEED = 441  # the glossary's "Maximum free speed" row

MEAN_DEF = "The average speed of vehicles on a highway when traffic is very light, i.e. as the flow tends to zero."
MAX_DEF = "The maximum speed that can be attained on a highway as the flow tends to zero."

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
    items = payload["items"]

    mean = next(it for it in items if it["k"] == "mean-free-speed")
    mean["t"] = "Mean free speed"
    mean["d"] = MEAN_DEF
    assert not any(it["k"] == "maximum-free-speed" for it in items)

    items.append({
        "i": 10 ** 6, "k": "maximum-free-speed", "cat": "highway",
        "sec": "Fundamentals of Traffic Flow", "t": "Maximum free speed",
        "d": MAX_DEF, "p": 4, "near": [],
    })

    items.sort(key=lambda it: (ORDER.index(it["cat"]), it["i"]))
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

    legacy = list(payload["legacy"])
    legacy[OLD_INDEX_MAX_FREE_SPEED] = "maximum-free-speed"

    payload = {"cats": cats, "items": out, "legacy": legacy}
    js = "window.TERMS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(OUT, "w", encoding="utf-8").write(js)

    print("items ->", len(out))
    for c in cats:
        print(f"  {c['name']:26s} {c['count']:4d}")


if __name__ == "__main__":
    main()
