"""Add back the short-definition terms the first parser pass skipped.

parse_terms.py discarded any entry whose definition was under 30 characters.
That threw away a dozen real terms that simply have terse definitions
("Wave Crest - the highest point of the wave", "Ebb tide - the falling tide",
"60 kph - Low risk pedestrian areas", ...).  This restores them with their
source wording, cleaned up, and recomputes the confusion lists.
"""

import json
import re
from collections import defaultdict, OrderedDict

SRC = "../terms.js"
OUT = "../terms.js"

ORDER = ["geotech", "hydraulics", "structural", "highway", "ports"]

ADD = [
    # (cat, sec, term, definition, page)
    ("hydraulics", "Principles of Hydrostatics", "Absolute Pressure",
     "Pressure above absolute zero.", 2),
    ("structural", "", "Actual displacement",
     "The actual ground displacement during an earthquake, as measured by a seismometer.", 2),
    ("highway", "Current Speed Limit", "60 kph",
     "Low-risk pedestrian areas.", 3),
    ("highway", "Fundamentals of Traffic Flow", "2,000 vehicles/hour",
     "Ideal capacity of a road.", 3),
    ("highway", "Letter Series", "Series C",
     "Only used in special cases.", 10),
    ("highway", "Guide Signs", "White legend on brown background",
     "Used for tourist interests and attractions.", 12),
    ("highway", "Guide Signs", "Types of Advance Direction signs",
     "Stack and diagrammatic.", 13),
    ("highway", "Type of raised Pavement of markers", "Single faced raised pavement markers",
     "Placed on divided roadways.", 21),
    ("highway", "Type of raised Pavement of markers", "White markers",
     "Used for white pavement markings.", 21),
    ("ports", "Tides", "Ebb tide",
     "The falling tide.", 28),
    ("ports", "Waves Characteristic", "Wave Crest",
     "The highest point of the wave.", 29),
    ("ports", "Waves Characteristic", "Wave trough",
     "The lowest point of the wave.", 29),
]

STOP = set(
    """a an the of to in for on at by with from and or is are was were be been being
    that this these those it its as which who whom whose when where while than then
    can may shall will would should could not no nor but if so such into over under
    between within without about above below more most less least other another
    same each any all both few many some own only very too also use used using""".split()
)


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 2 and w not in STOP}


def slug(term):
    return re.sub(r"[^a-z0-9]+", "-", term.lower()).strip("-")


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
    have = {it["k"] for it in items}

    n0 = len(items)
    for cat, sec, term, definition, page in ADD:
        k = slug(term)
        assert k not in have, k
        have.add(k)
        items.append({
            "i": 0, "k": k, "cat": cat, "sec": sec, "t": term,
            "d": definition, "p": page, "near": [],
        })

    # keep each deck in its existing order; new cards sit at the end of theirs
    items.sort(key=lambda it: (ORDER.index(it["cat"]), it["i"] if it["i"] else 10 ** 6))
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

    payload = {"cats": cats, "items": out, "legacy": payload["legacy"]}
    js = "window.TERMS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(OUT, "w", encoding="utf-8").write(js)

    print("items", n0, "->", len(out))
    for c in cats:
        print(f"  {c['name']:26s} {c['count']:4d}")


if __name__ == "__main__":
    main()
