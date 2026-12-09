import json, re, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "terms.js")
raw = open(SRC, encoding="utf-8").read()
head = "window.TERMS = "
data = json.loads(raw[len(head):].rstrip(";\n"))
items = data["items"]

# ---- single-token corrections -------------------------------------------
TOK = {
    "pf": "of", "nto": "into", "ritcher": "Richter", "elatsic": "elastic",
    "asphatic": "asphaltic", "morring": "mooring", "geoemtric": "geometric",
    "decima": "decimal", "spailling": "spalling", "moonson": "monsoon",
    "slobing": "sloping", "cuved": "curved", "juntion": "junction",
    "indude": "include", "induded": "included", "overconsoldation": "overconsolidation",
    "stregth": "strength", "terzagh": "Terzaghi", "meyorhof": "Meyerhof",
    "capcity": "capacity", "delatant": "dilatant", "tempreartur": "temperature",
    "pressureb": "pressure", "eexerted": "exerted", "cocrte": "concrete",
    "occursa": "occurs a", "strainwithout": "strain without",
    "thespecimen": "the specimen", "youngs": "Young's", "sinewave": "sine wave",
    "slumptest": "slump test", "beuforts": "Beaufort", "continously": "continuously",
    "bserver": "observer", "releiving": "relieving", "crester": "crested",
    "taffic": "traffic", "hookes": "Hooke's", "bys": "bays",
    "delianation": "delineation", "siide": "side", "junctipm": "junction",
    "obsruction": "obstruction", "ttop": "top", "sich": "such",
    "acceoted": "accepted", "tolss": "tolls", "funday": "Fundy",
    "quandrature": "quadrature", "iis": "is", "strea": "stream",
    "aelian": "Aeolian", "sume": "sum", "torriceli's": "Torricelli's",
    "ribes": "ribs", "beclassified": "be classified",
    "board'scommittee": "Board's Committee", "ie": "i.e.", "gm": "GM",
    "of-plain": "of plain", "comers": "corners", "thsection": "section",
}
PROPER = {"youngs", "gm", "torriceli's", "board'scommittee", "ritcher", "terzagh",
          "meyorhof", "beuforts", "funday", "ie"}

PHRASES = [
    ("by the a Highway", "by the Highway"),
    ("cap ng capacity", "capacity"),
    ("for for motor", "for motor"),
    ("When a accommodations for breakwater supports a roadway",
     "When accommodations for a breakwater support a roadway"),
    ("which permits flow of water or other liquids through or it is the case with which",
     "which permits flow of water or other liquids through it; or the ease with which"),
    ("temporarily loss strength", "temporarily loses strength"),
    ("exceed its capacity", "exceeds its capacity"),
    ('wider base"(a toe or heel or both) to increase its stability. some reinforcement',
     "wider base (a toe or heel or both) to increase its stability. Some reinforcement"),
    ('States that, " As the speed', 'States that, "As the speed'),
    ('with no; blind comers"', "with no blind corners,"),
    ("consolidated- undrained", "consolidated-undrained"),
    ("mutually- orthogonal", "mutually orthogonal"),
    ("cross- sectional", "cross-sectional"),
    ("non- commercial", "non-commercial"),
    ("semi- enclosed", "semi-enclosed"),
    ("near- elliptical", "near-elliptical"),
    ("slow- moving", "slow-moving"),
    ("'No- Passing'", "'No-Passing'"),
    ("high- speed", "high-speed"),
    ("spiral chord", "spinal cord"),
    ("I- the type normally used. Such signs", "I. The type normally used. Such signs"),
    ("of a accepted gap", "of an accepted gap"),
    ("Structure load to is that part", "Structure load is that part"),
    ("building, load into the underlying soil", "building load into the underlying soil"),
    ("practical limits'.", "practical limits."),
    ("this type of wall'.", "this type of wall."),
    ("These ribs, which acts as tension ties", "These ribs, which act as tension ties"),
    ("layers pr crushed aggregate", "layers of crushed aggregate"),
    ("City I Municipal Roads", "City / Municipal Roads"),
    ("Where non - motorized traffic", "Where non-motorized traffic"),
    ("loading areas ( only permitted", "loading areas (only permitted"),
]

TITLE = {
    52: "Permeability",
    244: "Hydrodynamics",
    892: "Queue",
    919: "Wind",
    167: "Vapor Pressure",
    332: "Ductile material (\u03b5)",
    728: "Blind; Aged; Playground; School; Disabled",
    499: "Sloping rope",
    918: "Sloping rope",
}

DEF = {
    111: "The ratio of the ultimate net bearing to the allowable bearing capacity "
         "or to the applied maximum vertical stress.",
    658: "On through streets or boulevards clear of traffic, with no blind corners, "
         "when so designated, the maximum speed for motor trucks and buses.",
}

WORD = re.compile(r"[A-Za-z][A-Za-z'\-\u2019]*")

def fix_text(s):
    for a, b in PHRASES:
        s = s.replace(a, b)
    def rep(m):
        w = m.group(0)
        k = w.lower()
        if k not in TOK:
            return w
        r = TOK[k]
        if k in PROPER:
            return r
        return r[0].upper() + r[1:] if w[0].isupper() else r
    s = WORD.sub(rep, s)
    # second pass so phrase fixes can follow token fixes
    for a, b in PHRASES:
        s = s.replace(a, b)
    return s

changes = []
for it in items:
    for field in ("t", "d"):
        old = it[field]
        if it["i"] in TITLE and field == "t":
            new = TITLE[it["i"]]
        elif it["i"] in DEF and field == "d":
            new = DEF[it["i"]]
        else:
            new = fix_text(old)
        if new != old:
            it[field] = new
            changes.append((it["i"], field, old, new))

print(f"{len(changes)} fields changed")
for c in changes:
    print(f"\n#{c[0]} {c[1]}")
    print(f"  - {c[2]}")
    print(f"  + {c[3]}")

if "--apply" in sys.argv:
    out = head + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(SRC, "w", encoding="utf-8").write(out)
    print("\nwritten", len(out), "bytes")
