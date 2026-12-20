"""Fold in the remaining PDF entries that are notation or reference knowledge,
and repair four definitions that the parser cut off at a bold sub-item.

  * "Power and Efficiency" is the hydraulics deck's own entry for Power; it
    replaces the one-line glossary copy so the definition is not duplicated.
  * "160 DM" and "90 LC" are sign-lettering notations; "Letter spacing" is the
    narrow / medium / wide classification they refer to.
  * Harbor, Port, Astronomical tide and White legend on blue background ended
    in a dangling "are:" / "into:" because the bold list items below them were
    split into separate rows; the lists are restored in place.
"""

import json
import re
from collections import defaultdict

SRC = "../terms.js"
OUT = "../terms.js"

ORDER = ["geotech", "hydraulics", "structural", "highway", "ports"]

REMOVE = {"power"}

ADD = [
    ("hydraulics", "Fundamentals of Fluid Flow", "Power and Efficiency",
     "The rate at which work is done.", 3),
    ("highway", "Letter Series", "Letter spacing",
     "Standard letter tables for capital letters comprise three steps of spacing: narrow, medium and wide.", 10),
    ("highway", "Letter Series", "160 DM",
     "Would mean 160 mm Series D letters at medium spacing.", 10),
    ("highway", "Letter Series", "90 LC",
     "Would mean 90 mm lower-case letters that are always at wide spacing.", 10),
]

FIX = {
    "harbor": (
        "A protected water area to provide safe and suitable accommodation for ships for the transfer of "
        "cargo, refueling, repairs, etc. Harbors may be subdivided into: natural harbors (protected from "
        "storms and waves by the natural configuration of the land), semi-natural harbors (with both "
        "natural and artificial protection), and artificial harbors (protected from the effect of waves by "
        "means of breakwaters, or created by dredging)."
    ),
    "port": (
        "A sheltered place where the ship may receive or discharge cargo. It includes the harbor with its "
        "approach channels and anchorage places. Ports may be subdivided into: ocean ports (located on "
        "coasts, tidal estuaries or river mouths where the port can be reached directly by ocean-going "
        "ships) and inland waterway ports (located on navigable rivers, channels and lakes)."
    ),
    "astronomical-tide": (
        "The periodic rise and fall of sea level in response to the gravitational attraction of the sun and "
        "moon as modified by the earth's rotation."
    ),
    "white-legend-on-blue-background": (
        "Signs indicating roadside facilities, services and legends used. The size adopted will depend on "
        "the required letter size, the number of words in the legend, symbols used and the general arrangement."
    ),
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
    items = [it for it in payload["items"] if it["k"] not in REMOVE]
    have = {it["k"] for it in items}

    for it in items:
        if it["k"] in FIX:
            it["d"] = FIX[it["k"]]

    for cat, sec, term, definition, page in ADD:
        k = slug(term)
        assert k not in have, k
        have.add(k)
        items.append({
            "i": 0, "k": k, "cat": cat, "sec": sec, "t": term,
            "d": definition, "p": page, "near": [],
        })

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

    legacy = ["power-and-efficiency" if k == "power" else k for k in payload["legacy"]]

    payload = {"cats": cats, "items": out, "legacy": legacy}
    js = "window.TERMS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(OUT, "w", encoding="utf-8").write(js)

    print("items ->", len(out))
    for c in cats:
        print(f"  {c['name']:26s} {c['count']:4d}")


if __name__ == "__main__":
    main()
