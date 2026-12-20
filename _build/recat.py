"""Re-sort the term deck into five clean categories.

The old deck had six categories because "Definition of Terms.pdf" was parsed
as its own "Transportation" deck.  That PDF is really an alphabetical glossary
that mixes every subject: p1-8 transportation/highway + ports, p9 hydraulics,
p10 geotechnical then structural, p11 structural.  Nearly all of its terms
already exist, with fuller definitions, in the dedicated decks.  Separately,
the combined Highway/Ports PDF returns to highway on pages 31-33, so those
items had been filed under Ports & Harbor.

This script:
  * folds the glossary into the five subject categories and de-duplicates
    (a merged definition keeps every fact from both versions);
  * moves the pages 31-33 items from Ports back to Highway & Transportation;
  * repairs section labels that came from the same page-split bug;
  * gives every surviving item a stable key `k` and records `legacy`, a map
    from the old array index to the new key, so the quiz can migrate a
    visitor's saved Known / Review marks without losing anything.
"""

import json
import re
from collections import defaultdict, OrderedDict

# input: the six-category deck as committed in a910522
#   git show a910522:terms.js > _build/terms_before_recat.js
SRC = "terms_before_recat.js"
OUT = "../terms.js"

CATS = OrderedDict([
    ("geotech", ("Geotechnical", "#2f6b1e")),
    ("hydraulics", ("Hydraulics", "#1c4f7c")),
    ("structural", ("Structural", "#a4700a")),
    ("highway", ("Highway & Transportation", "#8a5a1b")),
    ("ports", ("Ports & Harbor", "#1f6f6b")),
])
ORDER = list(CATS)


def key(term):
    return re.sub(r"[^a-z0-9]", "", term.lower())


def slug(term):
    return re.sub(r"[^a-z0-9]+", "-", term.lower()).strip("-")


# ---------------------------------------------------------------- glossary --
# glossary items live at old indices 350-652 (the old "transport" deck) and
# 982-1058 (highway pages 31-33 that had been filed under Ports & Harbor).
def is_glossary(i):
    return 350 <= i <= 652 or i >= 982


# old index -> category for glossary items that have no twin in a dedicated deck
GLOSSARY_HOME = {
    "Batching": ("highway", "Concrete"),
    "Broken back curve": ("highway", "Horizontal Alignment"),
    "Catch point": ("highway", "Earthwork"),
    "Circular curves": ("highway", "Horizontal Alignment"),
    "Compound curve": ("highway", "Horizontal Alignment"),
    "Cost of borrow": ("highway", "Earthwork"),
    "Crossing conflicts": ("highway", "Traffic Conflicts"),
    "Cross slope": ("highway", "Geometric Design"),
    "Curing": ("highway", "Concrete"),
    "Cut or excavation": ("highway", "Earthwork"),
    "Drainage": ("highway", "Drainage"),
    "Delay": ("highway", "Traffic Flow"),
    "Design speed": ("highway", "Geometric Design"),
    "Distance gaps": ("highway", "Traffic Flow"),
    "Distance separation": ("highway", "Traffic Flow"),
    "Diverging conflicts": ("highway", "Traffic Conflicts"),
    "Earthwork": ("highway", "Earthwork"),
    "Elevation": ("highway", "Plans and Specifications"),
    "Estimates": ("highway", "Plans and Specifications"),
    "Facility oriented organization": ("highway", "Transportation Organizations"),
    "Fill or embankment": ("highway", "Earthwork"),
    "Free haul distance": ("highway", "Earthwork"),
    "Gap": ("highway", "Traffic Flow"),
    "Geometric cross section": ("highway", "Plans and Specifications"),
    "Geotextiles": ("highway", "Pavement Design"),
    "Grade": ("highway", "Geometric Design"),
    "Grade separation": ("highway", "Traffic Conflicts"),
    "Haul": ("highway", "Earthwork"),
    "Headway": ("highway", "Traffic Flow"),
    "Horizontal Control": ("highway", "Surveys and Layout"),
    "Horizontal tangents": ("highway", "Horizontal Alignment"),
    "Limit of economic haul": ("highway", "Earthwork"),
    "Mass diagram": ("highway", "Earthwork"),
    "Merging conflicts": ("highway", "Traffic Conflicts"),
    "Macroscopic": ("highway", "Traffic Flow"),
    "Microscopic": ("highway", "Traffic Flow"),
    "Occupancy": ("highway", "Traffic Flow"),
    "Operating organization": ("highway", "Transportation Organizations"),
    "Plans": ("highway", "Plans and Specifications"),
    "Plain view": ("highway", "Plans and Specifications"),
    "Profile": ("highway", "Plans and Specifications"),
    "Profile grade": ("highway", "Plans and Specifications"),
    "Shoulders": ("highway", "Geometric Design"),
    "Specifications": ("highway", "Plans and Specifications"),
    "Speed": ("highway", "Traffic Flow"),
    "Structural number": ("highway", "Pavement Design"),
    "Superelevation diagram": ("highway", "Superelevation"),
    "Superelevation or banking of curves": ("highway", "Superelevation"),
    "Superelevation transition": ("highway", "Superelevation"),
    "Time sharing": ("highway", "Traffic Conflicts"),
    "Traffic congestion": ("highway", "Traffic Engineering"),
    "Traffic safety": ("highway", "Traffic Engineering"),
    "Transition curves": ("highway", "Horizontal Alignment"),
    "Vehicle dynamic": ("highway", "Superelevation"),
    "Vertical curve": ("highway", "Vertical Alignment"),
    "Weaving conflicts": ("highway", "Traffic Conflicts"),
    "4 basic elements of standard plans": ("highway", "Plans and Specifications"),
    "Shrinkage and swell": ("highway", "Earthwork"),
    "Wind Seiching": ("ports", "Types of Waves"),
    "Power": ("hydraulics", "Bernoulli's Energy Theorem"),
    "Liquefaction": ("geotech", "Other terms"),
    "Screeding": ("structural", ""),
}

# glossary terms whose concept is already covered by a differently-named
# dedicated item: drop the glossary copy and point old progress at the survivor
GLOSSARY_ALIAS = {
    "Capacity": 886,            # Speed Capacity
    "Guide sign": 691,          # Guide signs (Informative Signs)
    "Maximum free speed": 888,  # Mean free speed
    "Overhead sign": 693,       # Overhead signs
    "Traffic cone": 697,        # Traffic Cones
    "Beaufort Scale": 921,      # Beaufort's Scale
    "Soft Story": 311,          # Soft Storey
    "Joint or crack spalling": 854,  # Joint spalling
    "Subbases": 828,            # Subbase (merged below)
    "Pavements": 825,           # Pavement (merged below)
}

# ------------------------------------------------------- dedicated edits ----
# fuller wording kept when the glossary version added a fact
DEF_FIX = {
    668: "Distance traveled by the vehicle after the application of the brakes until it will stop.",
    259: "Material's resistance to fracture; the ability of a material to absorb energy in the plastic range.",
    898: "A platform built in the harbor parallel to the shore and backed up by ground; the term can be substituted for wharf when applied to great solid structures in large ports.",
    828: "The part of the road structure which is immediately above the subgrade and composed of stone boulders or superior soil; usually local aggregate materials, either unstabilized compacted aggregate or stabilized materials.",
    825: "The layered structure placed over a soil subgrade for forming a road; it consists of base courses, surface courses, subbase and subgrade.",
}

# duplicates that already sat inside one category
DROP_OLD = {244: 151}  # second "Hydrodynamics" in Hydraulics

# ---------------------------------------------------------- section fixes ---
SEC_FIX = {}
for i in (653, 654):
    SEC_FIX[i] = "Road Classification"
SEC_FIX[662] = "Parking"
SEC_FIX[671] = "Curbs and Gutters"
SEC_FIX[672] = "Drainage"
SEC_FIX[673] = "Shoulders"
for i in range(711, 717):
    SEC_FIX[i] = "Letter Series"
for i in (717, 718):
    SEC_FIX[i] = "Regulatory Signs"
SEC_FIX[743] = "Guide Signs"
for i in (744, 745, 746):
    SEC_FIX[i] = "Route Markers"
for i in range(747, 759):
    SEC_FIX[i] = "Instruction Signs"
SEC_FIX[764] = "Pavement Markings"
for i in range(773, 787):
    SEC_FIX[i] = "Road Markings: Definitions"
for i in range(816, 834):
    SEC_FIX[i] = "Pavements and Pavement Materials"
SEC_FIX[836] = "Pavements and Pavement Materials"
for i in range(840, 857):
    SEC_FIX[i] = "Pavement Distress"

# Ports: headings on pages 27-29 were not bold, so the section label from the
# previous heading carried over.
SEC_FIX[906] = "Marine Structures"
for i in (919, 920, 921):
    SEC_FIX[i] = "Wind"
for i in (922, 923, 924):
    SEC_FIX[i] = "Direction of Wind"
for i in range(925, 936):
    SEC_FIX[i] = "Tides"
SEC_FIX[933] = "Waves"  # Diffraction
SEC_FIX[934] = "Waves"  # Refraction
for i in range(950, 959):
    SEC_FIX[i] = "Waves"

# small fixes elsewhere
SEC_FIX[11] = "Soil Properties"  # "Submerged" was a wrapped term, not a heading
for i in (150, 151, 152, 153):
    SEC_FIX[i] = "Fluid Mechanics"

# --------------------------------------------------------------- near list --
STOP = set(
    """a an the of to in for on at by with from and or is are was were be been being
    that this these those it its as which who whom whose when where while than then
    can may shall will would should could not no nor but if so then such into over under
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
    old = payload["items"]
    n_old = len(old)

    by_key = defaultdict(list)
    for it in old:
        by_key[key(it["t"])].append(it)

    # old index -> new key, filled as items are decided
    legacy = [""] * n_old
    for old_i, target in DROP_OLD.items():
        legacy[old_i] = ("ded", target)

    # ---- dedicated items that survive as-is (minus a few edits) ------------
    survivors = []
    for it in old:
        if is_glossary(it["i"]):
            continue
        if it["i"] in DROP_OLD:
            continue
        it = dict(it)
        if it["i"] in DEF_FIX:
            it["d"] = DEF_FIX[it["i"]]
        if it["i"] in SEC_FIX:
            it["sec"] = SEC_FIX[it["i"]]
        survivors.append(it)

    # ---- glossary items: drop twins, place the rest ------------------------
    for k, group in by_key.items():
        gl = [x for x in group if is_glossary(x["i"])]
        if not gl:
            continue
        ded = [x for x in group if not is_glossary(x["i"]) and x["i"] not in DROP_OLD]
        if ded:
            # covered by a dedicated deck; map old marks to the fullest twin
            winner = max(ded, key=lambda x: len(x["d"]))
            for x in gl:
                legacy[x["i"]] = ("ded", winner["i"])
            continue

        name = gl[0]["t"]
        if name in GLOSSARY_ALIAS:
            for x in gl:
                legacy[x["i"]] = ("ded", GLOSSARY_ALIAS[name])
            continue

        home = GLOSSARY_HOME.get(name)
        if home is None:
            raise SystemExit(f"no home for glossary term: {name!r} ({[x['i'] for x in gl]})")
        # the transportation-glossary copy has the tidier text
        rep = sorted(gl, key=lambda x: (x["i"] > 652, x["i"]))[0]
        cat, sec = home
        new = dict(rep)
        new["cat"] = cat
        new["sec"] = sec
        survivors.append(new)
        for x in gl:
            legacy[x["i"]] = ("new", rep["i"])

    # ---- order: category order, then original position ---------------------
    survivors.sort(key=lambda it: (ORDER.index(it["cat"]), it["i"]))

    # ---- stable keys -------------------------------------------------------
    base_count = defaultdict(int)
    for it in survivors:
        base_count[slug(it["t"])] += 1
    for it in survivors:
        s = slug(it["t"])
        it["k"] = s if base_count[s] == 1 else f"{s}@{it['cat']}"

    # ---- near lists and running index -------------------------------------
    for it in survivors:
        it["_old"] = it["i"]
        it.pop("near", None)
    compute_near(survivors)
    for n, it in enumerate(survivors):
        it["i"] = n

    # keep key order readable
    out = []
    for it in survivors:
        out.append({
            "i": it["i"], "k": it["k"], "cat": it["cat"], "sec": it["sec"],
            "t": it["t"], "d": it["d"], "p": it["p"], "near": it["near"],
        })

    new_key_by_old = {it["_old"]: it["k"] for it in survivors}
    # resolve legacy map: old index -> new key
    for i in range(n_old):
        if legacy[i] == "":
            if i in new_key_by_old:
                legacy[i] = new_key_by_old[i]
            else:
                raise SystemExit(f"old item {i} ({old[i]['t']}) has no destination")
        else:
            kind, ref = legacy[i]
            if kind == "ded":
                if ref not in new_key_by_old:
                    raise SystemExit(f"alias target {ref} dropped")
                legacy[i] = new_key_by_old[ref]
            else:
                legacy[i] = new_key_by_old[ref]

    cats = []
    for cid, (name, colour) in CATS.items():
        cnt = sum(1 for it in out if it["cat"] == cid)
        cats.append({"id": cid, "name": name, "color": colour, "count": cnt})

    payload = {"cats": cats, "items": out, "legacy": legacy}
    js = "window.TERMS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(OUT, "w", encoding="utf-8").write(js)

    print("items", n_old, "->", len(out))
    for c in cats:
        print(f"  {c['name']:26s} {c['count']:4d}")
    # sanity: keys unique, legacy complete
    assert len({it["k"] for it in out}) == len(out)
    assert len(legacy) == n_old and all(legacy)
    json.dump({"legacy": legacy, "cats": cats}, open("recat_report.json", "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
