"""Second sweep: the last phrase leaks plus alias leaks."""
import json, sys

PATH = "../terms.js"
HEAD = "window.TERMS = "

FIX = {
    86: "The shear resistance of a saturated soil at a given water content (or void ratio, or specific volume) when loading is fast enough that no drainage of pore water can occur. It is independent of the applied stresses, so it can be measured at any stress level provided the void ratio stays constant; the Mohr-Coulomb envelope is therefore horizontal.",
    100: "A theory of lateral earth pressure that allows for friction between the soil and the retaining structure and assumes failure along a plane behind the wall whose inclination is derived partly from the soil's friction angle.",
    139: "The inclination to the horizontal of the surface along which a discontinuous rupture may occur.",
    681: "Auxiliary lanes for vehicles making a turn at an intersection, which raise both safety and capacity; they matter most where turning volumes are high or where through and opposing flows are heavy.",
    680: "Priority-control signs facing the minor-road approaches at an intersection to assign right of way to the major road. The mandatory-halt type is installed on the minor road where visibility to traffic on the major road falls below the specified distance for its operating speed; the yield type is used otherwise (Highway Safety Design Standards Part 2, Sections 2.6.1 and 2.6.2).",
    719: "Grouped into horizontal alignment, intersection and junction, advance warning of traffic control devices, road width, road obstacle, pedestrian and school, railway level crossing, supplementary, and other miscellaneous types.",
    726: "A supplementary plate used with signs such as FLOOD or RAIL CROSSING to warn that the hazard lies on an intersecting minor road close to the through road.",
    746: "The Philippines, one of the 32 UN-ESCAP member countries, marks its part of the regional highway network with route and directional signs; its assigned route number is AH26, running Laoag - Manila - Legaspi - Matnog - (ferry) - Allen - Tacloban - Ormoc - (ferry) - Cebu - Liloan - (ferry) - Surigao - Davao - Cagayan de Oro - General Santos - Zamboanga, about 3,517 km in all. The route is identified by shield G10-1: white retro-reflective letters, numerals and border on a blue retro-reflective background.",
    772: "Solid and broken lines run from 100 mm to 150 mm across, depending on the class of road.",
}


def main(apply=False):
    raw = open(PATH, encoding="utf-8").read()
    d = json.loads(raw[len(HEAD):].rstrip(";\n"))
    items = d["items"]
    for i, new in FIX.items():
        if not apply:
            print("#%d %s\n  - %s\n  + %s\n" % (i, items[i]["t"], items[i]["d"], new))
        items[i]["d"] = new
    if apply:
        open(PATH, "w", encoding="utf-8").write(
            HEAD + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";")
        print("written", len(FIX))


if __name__ == "__main__":
    main("--apply" in sys.argv)
