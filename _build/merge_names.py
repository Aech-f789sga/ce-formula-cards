"""Give merged synonym cards both names in the title.

Where two different names for the same term were folded into one card, the
title now reads "Primary / Other name" (e.g. "Gage Pressure / Relative
Pressure"). Stable keys stay unchanged so saved progress still maps.
"""

import json
import re
from collections import defaultdict

SRC = "../terms.js"
OUT = "../terms.js"

RENAME = {
    "gage-pressure": "Gage Pressure / Relative Pressure",
    "strip-footing": "Strip footing / Continuous footing",
    "basic-capacity": "Basic capacity / Road capacity",
    "tangent-runout-tro": "Tangent runout (Tro) / Tangent run out",
    "speed-capacity": "Speed Capacity / Capacity",
    "joint-spalling": "Joint spalling / Joint or crack spalling",
    "mean-free-speed": "Mean free speed / Maximum free speed",
}

# definitions no longer need the "also called ..." clause once the alias is in the title
FIX = {
    "gage-pressure":
        "Pressure above or below the atmosphere. It can be measured by pressure gauges or manometers.",
    "strip-footing":
        "A horizontally long footing supporting a wall. Usually a shallow footing.",
    "tangent-runout-tro":
        "Is the length of superelevation development from the normal cross slope to the zero cross slope "
        "point on the tangent.",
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
    items = payload["items"]
    byk = {it["k"]: it for it in items}
    for k, name in RENAME.items():
        assert k in byk, k
        byk[k]["t"] = name
    for k, d in FIX.items():
        byk[k]["d"] = d
    compute_near(items)

    out = [{
        "i": it["i"], "k": it["k"], "cat": it["cat"], "sec": it["sec"],
        "t": it["t"], "d": it["d"], "p": it["p"], "near": it["near"],
    } for it in items]
    payload = {"cats": payload["cats"], "items": out, "legacy": payload["legacy"]}
    js = "window.TERMS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(OUT, "w", encoding="utf-8").write(js)

    for k, name in RENAME.items():
        print(f"  {name}  ->  {byk[k]['d'][:70]}")


if __name__ == "__main__":
    main()
