"""Rewrite definitions that give away their own term."""
import json, sys

PATH = "../terms.js"
HEAD = "window.TERMS = "

FIX = {
    # ---- geotech ----
    6: "The total (bulk) weight per unit volume of a soil whose voids are completely filled with water.",
    7: "Also called total, wet or moist: the total weight of a soil mass divided by its total volume.",
    8: "The value of the seepage gradient at which effective stress in a coarse-grained soil falls to zero, so the soil loses its shear resistance (static liquefaction).",
    50: "The densification of a soil by expelling air from its voids while the water content stays constant. It may come about through vibration or self-weight; in construction it is produced by rolling, tamping or vibrating the fill.",
    51: "The water content at which a soil attains its greatest dry density under a given compactive effort — the peak of the Proctor compaction curve.",
    61: "The pressure developed by the water filling the voids of a soil, transmitted through the pore fluid.",
    82: "The oldest and simplest shear apparatus: a specimen is confined in a split metal box and one half is pushed horizontally relative to the other until failure.",
    85: "A laboratory test of the unconsolidated-undrained type, run on plastic soils (usually clay) with no confining pressure. The undrained shear strength is taken as one-half of the peak axial stress measured.",
    86: "(Also called undrained strength.) The shear resistance of a saturated soil at a given water content (or void ratio, or specific volume) when loading is fast enough that no drainage of pore water can occur. It is independent of the applied stresses, so it can be measured at any stress level provided the void ratio stays constant; the Mohr-Coulomb envelope is therefore horizontal.",
    100: "A lateral pressure theory that allows for friction between the soil and the retaining structure and assumes failure along a plane behind the wall whose inclination is derived partly from the soil's friction angle.",
    102: "The vertical distance from the ground surface down to the level where the horizontal effective stress falls to zero in a cohesive backfill.",
    103: "A failure mode in which excessive lateral earth pressure overcomes the wall's resisting moment, so the whole system topples or rotates about its toe.",
    123: "Essentially a massive wall widened at the base (with a toe, a heel, or both) to gain stability; a small amount of reinforcement is usually added.",
    125: "A cantilever wall with the stem at one edge of the base slab, used where a property line forbids a T shape; where a heel cannot be excavated, the reversed form is used instead.",
    137: "For a given soil, the slope of the shear stress versus normal effective stress plot at failure — the friction component of shear strength.",
    140: "A failure mode in which lateral earth pressure overcomes the base resistance, so the whole wall translates away from the soil it retains.",
    142: "The inclination of a slope at which the factor of safety against instability is exactly 1.0.",
    147: "Also called a raft foundation: a structural slab acting as a footing and usually covering the whole building footprint. It suits compressible soils because the loads spread over a large area, and it can add resistance to uplift.",
    54: "The constant in Darcy's law expressing how readily water moves through a soil — whether the flow volume will be large or small for a given gradient.",
    87: "The expression relating the shear strength of a soil to the normal effective stress on the failure plane, through a cohesion intercept and a friction angle.",
    120: "Also called skin resistance or side resistance: the load carried by the shaft of one member of a deep foundation system.",
    131: "Also called pile efficiency: for a given pile in a group, the ratio of the average ultimate load per pile in the group to the ultimate load of that pile standing alone.",
    132: "A pile that takes the majority of its load-bearing ability from the shearing resistance developed along its shaft.",
    335: "The ratio of the ultimate (or tensile) strength of a material to its weight per unit volume.",

    # ---- hydraulics ----
    189: "The condition of a floating body when the buoyant force and the weight act along the same vertical line, through the center of buoyancy and the center of gravity respectively.",
    192: "The condition in which the metacenter and the center of gravity coincide, so no righting or upsetting moment arises and the vessel stays at whatever angle it is left.",
    206: "Flow in which the fluid particles spin about their own axes as they travel along the streamlines.",
    211: "The capacity of a fluid to do work, made up of kinetic and potential components.",
    221: "Also called the pressure gradient line: a plot of the piezometric head (pressure head plus elevation head) along a pipe or channel.",
    237: "The average tangential force per unit area exerted by the flowing water on the wetted perimeter of the channel.",
    239: "Also called the economical section: the channel shape that, for a given slope, area and roughness, passes the greatest discharge.",
    242: "The bed gradient that produces uniform flow exactly at critical depth; denoted Sb.",
    162: "The ratio of a fluid's dynamic viscosity to its mass density.",

    # ---- structural ----
    258: "The ability of a member to resist deformation while it remains elastic; the reciprocal of flexibility.",
    262: "Materials that show little or no yielding before they fracture.",
    267: "The slow, time-dependent permanent deformation of a material held under a sustained load, which may end in sudden fracture or in loss of serviceability.",
    268: "The progressive breakdown of a material under repeated cycles of stress or strain, ending in fracture at a stress below the static strength.",
    270: "The behaviour just beyond the elastic limit, when a small rise in stress produces a permanent (plastic) deformation of the material.",
    274: "The granular filler in concrete — sand and gravel or crushed rock — graded as fine or coarse.",

    # ---- transport / highway ----
    384: "The transverse fall given to a carriageway or track, expressed in m/m or in percent; on railways it may be quoted as the height of the high rail above the low rail over the standard gauge.",
    999: "The transverse fall given to a carriageway or track, expressed in m/m or in percent; on railways it may be quoted as the height of the high rail above the low rail over the standard gauge.",
    406: "Cost projections for the various parts of a project, used to judge the acceptability of bids and the financial feasibility of the work.",
    989: "Cost projections for the various parts of a project, used to judge the acceptability of bids and the financial feasibility of the work.",
    456: "The shortest visibility needed on a two-lane two-way highway for a driver to overtake and return to the lane without meeting an opposing vehicle and without cutting off the overtaken one.",
    876: "The shortest visibility needed on a two-lane two-way highway for a driver to overtake and return to the lane without meeting an opposing vehicle and without cutting off the overtaken one.",
    491: "A local dip in the pavement surface caused by uneven compression, consolidation or movement of the underlying soil.",
    853: "A local dip in the pavement surface caused by uneven compression, consolidation or movement of the underlying soil.",
    1042: "A local dip in the pavement surface caused by uneven compression, consolidation or movement of the underlying soil.",
    510: "The shortest visibility needed for a driver to bring the vehicle to rest after spotting an object in its path, without striking it.",
    875: "The shortest visibility needed for a driver to bring the vehicle to rest after spotting an object in its path, without striking it.",
    613: "The pressure developed by the water filling the voids of a soil, transmitted through the pore fluid.",
    653: "Continuous roads forming part of the main trunk-line system: those leading to national ports, seaports and parks, and the coast-to-coast routes. By function they fall into three groups — north-south backbone, east-west laterals, and other strategic roads.",
    654: "Streets within a city (designated by the Sangguniang Panglungsod) or within the poblacion of a municipality (designated by the Sangguniang Bayan). They feed traffic to and from the main network and carry local traffic only: through movements should be made awkward, speeds kept low, long straight stretches avoided, and non-motorized users given equal treatment.",
    662: "Parked vehicles near an intersection obstruct turning traffic, so parking is banned within set distances of the intersecting road boundaries: parallel parking 6 m on both the approach and exit sides; angle parking 12 m on the approach side and 9 m on the exit side.",
    663: "The human element in visibility: alertness, recognition of the hazard, and the actions available — stopping or changing direction.",
    664: "The machine element in visibility: whether car or truck, tyre-to-road friction, eye height of its operator, and its speed.",
    666: "Three elements govern it: eye height of the driver, height of a possible obstruction in the path, and the visibility itself, which depends on design speed and vehicle type and is a major safety control in fixing horizontal and vertical alignment.",
    671: "Two families: barrier and mountable (drop). Barrier types suit the edge of the travelled way where drivers should not mount the curb or sidewalk, generally at operating speeds below 60 kph with parking allowed. Mountable types cause less vaulting on impact, less loss of control and less damage, and are required at all traffic islands, medians and on the right side where speeds exceed 60 kph.",
    675: "A special overtaking facility provided only on grades, where slow vehicles lose speed; it forms part of the network of overtaking opportunities and therefore affects where the other such facilities are placed.",
    677: "The marking out of the alignment with edge lines, posts and similar devices so road users can read the path ahead; upgrading it is a common remedy on sections with an accident record.",
    680: "Signs facing the minor-road approaches at an intersection to assign priority to the major road. A Stop sign goes on the minor road where visibility to traffic on the major road is below the specified distance for its operating speed; otherwise a Give Way sign is used (Highway Safety Design Standards Part 2, Sections 2.6.1 and 2.6.2).",
    681: "Auxiliary lanes for vehicles turning right or left, which raise both safety and capacity at an intersection; they matter most where turning volumes are high or where through and opposing flows are heavy.",
    682: "Two arrangements: the high entry angle type and the free flow type.",
    686: "Grouped as flexible (wire rope), semi-rigid, rigid and road-work systems; the position of any curb next to a barrier is also considered.",
    719: "Grouped into horizontal alignment, intersection and junction, advance warning of traffic control devices, road width, road obstacle, pedestrian and school, railway level crossing, supplementary, and other warning signs.",
    726: "A supplementary plate used with signs such as FLOOD or RAIL CROSSING to warn that the hazard lies on a side road close to the through road.",
    732: "The background hue must let motorists recognize at once which category of guide sign they are reading; the permitted combinations are as follows:",
    737: "Erected ahead of intersections where two arterial roads meet or cross, where an arterial crosses a feeder road, where the arterial turns, where a feeder meets an arterial, or where the arterial might be confused with another road.",
    743: "Signs giving the name of a town, or of a local geographical feature such as a river, erected on the right side of the road at the boundary or entrance to the place.",
    746: "The Philippines, one of the 32 UN-ESCAP member countries, marks the Asian Highway with route and directional signs; the country's route number is AH26, running Laoag - Manila - Legaspi - Matnog - (ferry) - Allen - Tacloban - Ormoc - (ferry) - Cebu - Liloan - (ferry) - Surigao - Davao - Cagayan de Oro - General Santos - Zamboanga, about 3,517 km in all. The route is identified by shield G10-1: white retro-reflective letters, numerals and border on a blue retro-reflective background.",
    747: "Two groups: supplementary and movement instruction. An instruction sign must not carry a long message — no more than five lines where possible.",
    750: "A plate used near flashing signals at railway level crossings, or wherever a vehicle must halt on a red indication and the stopping point is not obvious.",
    752: "A plate used only at signalized intersections, reminding drivers turning right or left that even though the signals control them they must still yield to people on foot.",
    753: "A plate for signalized locations where turning right during the red would conflict with through vehicles or with pedestrians.",
    762: "Short posts marking the edge of the road formation; they show the alignment ahead, especially through horizontal and vertical curves. They stand at a uniform distance from the pavement edge, nominally 150 m apart on straight sections, in pairs one on each side.",
    772: "Solid and broken lines range from 100 mm to 150 mm in width, depending on the class of road.",
    773: "Any traffic control device painted or applied on the carriageway surface to regulate, warn or guide road users, used alone or with signs and signals to reinforce their meaning. Painted median islands are not classed as such.",
    782: "The state of a vehicle halted only for as long as it takes to pick up or set down passengers or to load or unload goods.",
    783: "The state of a vehicle left stationary for longer than the time needed to pick up or set down passengers or goods.",
    786: "For line-marking purposes, roads with a speed limit above 60 kph — even high-speed roads inside an urban area count as such.",
    788: "On a two-lane two-way road outside urban areas, or any road with an 85th percentile speed (or limit) above 60 kph, the centreline is broken: at least 150 mm wide, 3 m long with 9 m gaps. A solid white line 200 mm wide may be used in the cases specified for urban roads.",
    789: "A broken line separating adjacent lanes carrying traffic in the same direction. Where the 85th percentile speed (or limit) is 60 kph or less it is at least 150 mm wide, 3 m long with 6 m gaps; above 60 kph, 150 mm wide, 3 m long with 9 m gaps.",
    790: "May be either two unbroken yellow lines, a single unbroken yellow line, or a single yellow line paired with a broken white line.",
    791: "Used only where overtaking from both directions and all crossing movements are prohibited; vehicles must keep to the right of the pair.",
    792: "Used where overtaking from both directions is prohibited but crossing movements are allowed; vehicles keep to the right of it.",
    793: "Marked as follows: vertical and horizontal curves on a two-lane sealed road are zoned in accordance with Table 11.2; a barrier line is marked only where available sight distance falls below the minimum for at least the length tabulated; if the deficient length is shorter than the minimum barrier length, the extra length is added at the beginning of the zone; and where two barrier lines restricting the same direction are separated by less than the tabulated distance they are joined into one continuous line.",
    795: "The curb along such a zone is painted yellow.",
    796: "The curb along such a zone is painted red.",
    799: "Two kinds are marked: the zebra (broad longitudinal bars) and the transverse line type.",
    802: "A line guiding vehicles through a turning movement at an intersection; where used it must show the proper course without confusing through traffic or traffic making other turns.",
    803: "Bays are laid out either parallel to the curb or at an angle to it.",
    804: "Used on wide roads where light traffic cannot justify a curbed median; the painted outline is at least 100 mm wide with a minimum island width of 2 m, and none is installed on roads less than 10 m wide.",
    805: "An unbroken yellow line 150-300 mm wide separating other vehicles from buses and PUJs; it may be supplemented by raised pavement markers on concrete, and it tapers at the approach to a signalized intersection, the taper-to-stop-line distance depending on intersection capacity and generally kept short.",
    807: "Bars painted on sealed shoulders or other sealed areas where traffic is not wanted; they match other diagonal bars in width, spaced generally 6 m apart.",
    810: "Arrows painted for lane-use control, generally 5 m long on urban roads and 7.5 m on rural roads.",
    817: "Pavement built of Portland cement concrete with aggregates; as with flexible pavement there is a subgrade, while the base layer is optional.",

    # ---- ports ----
    896: "An artificial landing place where ships are loaded and unloaded.",
    938: "The average, over a 19-year period, of the higher of the two daily high tides.",
    939: "The average of all daily high tides over a 19-year period.",
    940: "The average of all daily low tides over a 19-year period.",
    941: "The average, over a 19-year period, of the lower of the two daily low tides.",
    943: "The higher of the two daily high tides on any tidal day.",
}


def main(apply=False):
    raw = open(PATH, encoding="utf-8").read()
    d = json.loads(raw[len(HEAD):].rstrip(";\n"))
    items = d["items"]
    changed = 0
    for i, new in FIX.items():
        old = items[i]["d"]
        if old == new:
            continue
        changed += 1
        if not apply:
            print("#%d %s" % (i, items[i]["t"]))
            print("  -", old)
            print("  +", new)
            print()
    print("would change", changed, "of", len(items))
    if apply:
        for i, new in FIX.items():
            items[i]["d"] = new
        open(PATH, "w", encoding="utf-8").write(
            HEAD + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";")
        print("written")


if __name__ == "__main__":
    main("--apply" in sys.argv)
