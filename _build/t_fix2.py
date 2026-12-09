import json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "terms.js")
raw = open(SRC, encoding="utf-8").read()
head = "window.TERMS = "
data = json.loads(raw[len(head):].rstrip(";\n"))
items = data["items"]

# (old, new) applied to every title and definition
GLOBAL = [
    ("Th headway", "The headway"),
    ("Distanced traveled", "Distance traveled"),
    ("a two lane, wo way highway", "a two-lane, two-way highway"),
    ("traverse joins", "transverse joints"),
    ("traverse joints", "transverse joints"),
    ("Traverse cracking", "Transverse cracking"),
    ("Traverse joint", "Transverse joint"),
    ("Wearing coarse", "Wearing course"),
    ("heel paths", "wheel paths"),
    ("the;ss of sound concrete", "the loss of sound concrete"),
    ("interconnected of interfaced cracks", "interconnected or interfaced cracks"),
    ("mix od coarse aggregate fine aggregate", "mix of coarse aggregate, fine aggregate"),
    ("can pads a given point", "can pass a given point"),
    ("which can possible be attained", "which can possibly be attained"),
    ("Defines as the", "Defined as the"),
    ("the ration of inertia force", "the ratio of inertia force"),
    ("the ratio dynamic pressure", "the ratio of dynamic pressure"),
    ("an are commonly express in terms", "and are commonly expressed in terms"),
    ("can be measure by", "can be measured by"),
    ("The pressure exerted onto a liquid a transmitted undiminished",
     "The pressure exerted onto a liquid is transmitted undiminished"),
    ("Consist of wall, or face", "Consists of a wall, or face"),
    ("Used only the force of gravity", "Uses only the force of gravity"),
    ("Anybody immersed in a fluid", "Any body immersed in a fluid"),
    ("the center gravity of the body", "the center of gravity of the body"),
    ("Structural member ha the ratio", "Structural member that has the ratio"),
    ("is used primarily support axial load", "is used primarily to support axial load"),
    ("in all direction.", "in all directions."),
    ("but the elastic may not be the same", "but the elastic properties may not be the same"),
    ("Retarding force acting opposite in motion.", "Retarding force acting opposite to motion."),
    ("which in turn converted into electrical energy", "which in turn is converted into electrical energy"),
    ("Extract flow energy", "Extracts flow energy"),
    ("built across are open channel", "built across an open channel"),
    ("all turbulence are damped out", "all turbulence is damped out"),
    ("usually measure in vehicles", "usually measured in vehicles"),
    ("These includes cost estimates", "These include cost estimates"),
    ("used too evaluate", "used to evaluate"),
    ("at major intersection.", "at major intersections."),
    ("usually located within park.", "usually located within a park."),
    ("unreasonable delay hazard or restrictions", "unreasonable delay, hazard or restrictions"),
    ("over a particular stretched of road", "over a particular stretch of road"),
    ("between the passage of successive vehicle is moving", "between the passage of successive vehicles moving"),
    ("at given instant.", "at a given instant."),
    ("The time taking a decision to produce action", "The time taken to make a decision to act"),
    ("to the instant he arrives a decision", "to the instant he arrives at a decision"),
    ("under normal circumstance.", "under normal circumstances."),
    ("These traffic solutions eliminates", "These traffic solutions eliminate"),
    ("These traffic solution involve", "These traffic solutions involve"),
    ("These traffic occurs when vehicles enter", "This traffic conflict occurs when vehicles enter"),
    ("by first merging and the diverging", "by first merging and then diverging"),
    ("surface if the roadway", "surface of the roadway"),
    ("channelization o traffic", "channelization of traffic"),
    ("pre cast concrete", "precast concrete"),
    ("Warning devices use to supplement", "Warning devices used to supplement"),
    ("alert motorist of", "alert motorists of"),
    ("activities of obstruction in roadway", "activities or obstruction in the roadway"),
    ("Light retro reflecting devices", "Light retro-reflecting devices"),
    ("(the lower pavements),the base layer", "(the lower pavement), the base layer"),
    ("receives the traffic load and transfer it", "receives the traffic load and transfers it"),
    ("over a soil sub grade", "over a soil subgrade"),
    ("shall be clean free dram injurious amounts", "shall be clean and free from injurious amounts"),
    ("up to the point of Rupture.", "up to the point of rupture."),
    ("on the diagonals surface", "on the diagonal surface"),
    ("above the through of the wave", "above the trough of the wave"),
    ("travels over thee water surface", "travels over the water surface"),
    ("change in the dissection of travel", "change in the direction of travel"),
    ("distributes wave along energy the seashore unevenly",
     "distributes wave energy along the seashore unevenly"),
    ("merges in to a second stream", "merges into a second stream"),
    ("to berth vessel.", "to berth vessels."),
    ("on either one or both sided of the structure", "on either one or both sides of the structure"),
    ("Tides that occur twice its lunar day.", "Tides that occur twice in a lunar day."),
    ("Tide which occurs only one high tide a day.", "Tide which has only one high tide a day."),
    ("If one of the two daily tide is incomplete that is it does not reach",
     "If one of the two daily tides is incomplete, that is, it does not reach"),
    ("The higher of the two high waters if any diurnal tide day.",
     "The higher of the two high waters on any diurnal tide day."),
    ("over a 19 year period", "over a 19-year period"),
    ("a 19 year period", "a 19-year period"),
    ("average of 24 hour traffic counts", "average of 24-hour traffic counts"),
    ("the highest, one -third of the waves", "the highest one-third of the waves"),
    ("generating are in the direction of the wind", "generating area in the direction of the wind"),
    ("Created in the deep ocean distance from the port site",
     "Created in the deep ocean at some distance from the port site"),
    ("that ends up in ocean", "that ends up in the ocean"),
    ("associated severe, shallow focus earthquake", "associated with severe, shallow-focus earthquakes"),
    ("projects out inti the water", "projects out into the water"),
    ("geometric cross section super elevation.", "geometric cross section, superelevation."),
    ("taxi ways", "taxiways"),
    ("Super elevation run off", "Superelevation runoff"),
    ("superelevation run off", "superelevation runoff"),
    ("Super elevation", "Superelevation"),
    ("super elevation", "superelevation"),
    ("This involve modification", "This involves modification"),
    ("Sub grade", "Subgrade"),
    ("Sub base", "Subbase"),
    ("sub grade", "subgrade"),
    ("A type of line that used where", "A type of line that is used where"),
    ("any level crossroad, junction, including open areas formed by such crossroad.",
     "any level crossroad or junction, including open areas formed by such crossroads."),
    ("except heavy construction equipments", "except heavy construction equipment"),
    ("Tum lines", "Turn lines"),
    ("edge of the road Way", "edge of the roadway"),
    ("to stimulate or supplement painted pavement markings",
     "to supplement or complement painted pavement markings"),
    ("to make the surface water proof conditions", "to make the surface waterproof"),
    ("to make it impervious The time for mixing of ingredient",
     "to make it impervious. The time for mixing of ingredients"),
    ("The number of days final curing for a concrete cement pavement.",
     "The number of days for final curing of a concrete cement pavement."),
    ("Desirably. a guide sign", "Desirably, a guide sign"),
    ("erected:; in advance", "erected: in advance"),
    ("or,; in advance", "or, in advance"),
    (";;", ";"),
    ("can not adequately indicate", "cannot adequately indicate"),
    ("General SantosZamboanga", "General Santos - Zamboanga"),
    ("LaoagManila", "Laoag - Manila"),
    ("white retro reflective letters", "white retro-reflective letters"),
    ("sign is used to instruct drivers", "Sign is used to instruct drivers"),
    ("The drop curb I mountable type", "The drop curb / mountable type"),
    ("one of the safest type of intersection treatments", "one of the safest types of intersection treatment"),
    ("Semi Rigid Systems", "Semi-Rigid Systems"),
    ("Guide sign(Informative Signs)", "Guide signs (Informative Signs)"),
    ("Not used on signs which, have to be used", "Not used on signs which have to be used"),
    ("Used as a supplement other signs", "Used as a supplement to other signs"),
    ("which shall be used are as follows:.", "which shall be used are as follows:"),
    ("kilometer posts;.", "kilometer posts."),
    ("Roundabout Holding Lines;.", "Roundabout Holding Lines."),
    ("and, Transition Line;.", "and, Transition Line."),
    ("'No\u00adPassing' Zone Markings", "'No-Passing' Zone Markings"),
    ("A berth structure for mooring the ship on the open sea; An isolated",
     "A berth structure for mooring the ship on the open sea; an isolated"),
    ("to absorbed the impact", "to absorb the impact"),
    ("as they located in back of the face", "as they are located in back of the face"),
    ("The structure that protects harbor from stormy waves",
     "The structure that protects the harbor from stormy waves"),
    ("This term can be substituted to wharf", "This term can be substituted for wharf"),
    ("facing the direction from which the wind.", "facing the direction from which the wind comes."),
    ("This interval which may amount to as much as", "This interval may amount to as much as"),
    ("The average of the high water over", "The average of the high waters over"),
    ("Average of the low water a", "Average of the low waters over a"),
    ("Obstructions in the roadway, if not illuminated shall be marked",
     "Obstructions in the roadway, if not illuminated, shall be marked"),
    ("that cab be attained", "that can be attained"),
    ("traffic steam", "traffic stream"),
    ("traverse", "transverse"),
    ("Traverse", "Transverse"),
    ("Swells Waves", "Swell waves"),
    ("Tides Tide", "Tide"),
    ("Waves Seiche", "Seiche"),
    ("Pavements Flexible Pavements", "Flexible Pavements"),
    ("Markings Chevron markings", "Chevron markings"),
    ("Cracking Alligator cracking", "Alligator cracking"),
    ("Traffic Signs", "Traffic signs"),
]

DEF = {
    81: "Soil derives its strength from its capacity to resist.",
    105: "Consisting of a small slab for transmitting the load to the underlying soil.",
    106: "One in which the ratio of the embedment depth to the minimum plan dimension, "
         "which is usually the width, is Df/B \u2264 2.5.",
    113: "He was the first to present a comprehensive theory for evaluating the ultimate "
         "bearing capacity of rough shallow foundation. According to his theory the depth of "
         "the foundation is shallow if the depth of the foundation is less than or equal to "
         "the width of the foundation.",
    124: "The most common cantilever wall. For this type of wall, the weight of the earth in "
         "the back of the stem (the backfill) contributes to its stability.",
    125: "Used when property line restrictions forbid the use of a T-shaped wall. On the other "
         "hand, when it is not feasible (due to construction limitation) to excavate for a heel, "
         "a reversed L-shape may serve the need.",
    128: "Short and typically accompanied by wing walls.",
    136: "An excavation in which the active earth pressure from one bulkhead is used to support "
         "the facing bulkhead.",
    141: "In a slope stability analysis, the slip circle that corresponds to the lowest factor of safety.",
    143: "The height of a slope that corresponds to a factor of safety of 1.0 relative to slope failure.",
    145: "It is a type of failure that occurs in such a way that the surface of sliding passes at "
         "a distance below the toe of the slope.",
    146: "It is a type of failure that occurs in such a way that the surface of sliding intersects "
         "the slope or above its toe.",
    166: "Imposed on a fluid, they move in waves. The velocity or celerity of a pressure wave is "
         "known as acoustical or sonic velocity.",
    194: "The volume of liquid passing a cross section of a stream. Fluid may be: steady or unsteady; "
         "uniform or non-uniform; continuous; laminar or turbulent; one dimensional, two dimensional "
         "or three dimensional; and rotational or irrotational.",
    209: "These represent elementary portions of a flowing fluid bounded by a group of streamlines "
         "which confine the flow.",
    335: "The ratio of the ultimate or tensile strength to specific weight, that is the weight per "
         "unit volume.",
    380: "Joints provided in a concrete cement pavement where the placing of concrete is suspended.",
    611: "It is a soil whose present effective overburden pressure is less than that which the soil "
         "experienced in the past.",
    613: "Stress induced by water pressure.",
    617: "One in which the ratio of the embedment depth to the minimum plan dimension, which is "
         "usually the width, is Df/B \u2264 2.5.",
    645: "One in which the lateral stiffness is less than 70 percent of the stiffness of the story above.",
    657: "On through streets or boulevards clear of traffic, with no blind corners, when so "
         "designated, the maximum speed for passenger cars and motorcycles.",
    659: "Through crowded streets, approaching intersections at \"blind corners\", passing school "
         "zones, passing other vehicles which are stationary, or for similar dangerous circumstances, "
         "the maximum speed for passenger cars, motorcycles, motor trucks and buses.",
    701: "The octagon is reserved exclusively for the STOP sign; the equilateral triangle, with one "
         "point vertically down, is reserved for the GIVE WAY sign; the circle symbol is mainly used "
         "for regulatory signs; the circle symbol may sometimes be mounted on a rectangular base "
         "either for easy recognition or for emphasis.",
    816: "A flexible pavement is constructed with asphaltic cement and aggregates and usually consists "
         "of several layers. The lower layer is called the subgrade.",
    1009: "This determines the length of the superelevation runoff of transitional curves.",
}

changes = collections.Counter()
for it in items:
    for field in ("t", "d"):
        old = it[field]
        s = old
        for a, b in GLOBAL:
            if a in s:
                changes[a] += s.count(a)
                s = s.replace(a, b)
        if it["i"] in DEF and field == "d":
            s = DEF[it["i"]]
        if s != old:
            it[field] = s

print("=== replacement counts ===")
for a, b in GLOBAL:
    if changes[a]:
        print(f"{changes[a]:4d}  {a!r} -> {b!r}")
print("\nDEF overrides:", len(DEF))

if "--apply" in sys.argv:
    out = head + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(SRC, "w", encoding="utf-8").write(out)
    print("written", len(out))
