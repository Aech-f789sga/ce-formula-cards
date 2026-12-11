"""Third sweep: alias leaks and single-word giveaways."""
import json, sys

PATH = "../terms.js"
HEAD = "window.TERMS = "

FIX = {
    11: "A measure of how compact a granular soil is relative to its loosest and densest possible states, computed from the void ratios at those extremes.",
    41: "A measure of the shape of a grain-size distribution curve, computed as CD = (D30)2/(D10 D60).",
    64: "The height to which water climbs above the water table because of negative pore pressure and surface tension in the soil voids.",
    70: "An expression used to determine the increase in vertical stress at a particular depth caused by a point load applied at the surface.",
    89: "A strain parameter used in interpreting laboratory compression tests run under a controlled all-round confining pressure.",
    95: "Normal stresses acting along the axes on which the shear stress is zero.",
    114: "An isolated or spread footing round in plan, usually a shallow footing.",
    131: "For a given pile in a group, the ratio of the average ultimate load per pile in the group to the ultimate load of that pile standing alone.",
    144: "For a given soil, the curve drawn through the shear stress and normal effective stress points at which rupture occurs.",
    157: "The mass of a fluid per unit of its volume.",
    163: "The tension in the skin of a liquid, caused by intermolecular cohesive forces, that makes the free boundary behave like an elastic membrane.",
    166: "Sudden changes imposed on a fluid, which travel through it as waves; the speed of such a wave is the acoustical (sonic) velocity.",
    168: "Fluids that evaporate readily at ordinary temperatures or sit close to their boiling point.",
    191: "The condition in which the metacenter lies below the center of gravity, so the upsetting moment increases the angle of heel and the vessel never returns upright.",
    298: "The stress beyond which strain no longer keeps a constant ratio to stress.",
    328: "The tensile stress that develops across a plane inclined to the axis of a beam, caused by shear.",
    336: "The ratio of the Young's modulus of a material to its weight per unit volume.",
    344: "A yielded zone of a beam section that can rotate at constant moment, behaving like a hinge.",
    345: "A kinematic arrangement of hinges that lets a structure deform without limit, used to find its ultimate load.",
    349: "A design method in which the criterion is the ultimate load a structure can carry rather than first yield.",
    362: "A 20 mm thick premixed asphalt layer with a seal coat laid over it.",
    364: "Cracks that form large interconnected polygons with sharp corners, generally caused by hardening and shrinkage of the asphalt or by reflection from cement-treated layers beneath.",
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
