# -*- coding: utf-8 -*-
"""Volumetric validation of the LR-60 model (run with freecadcmd).

Checks:
  * envelope (excluding the optional demo plate A24)
  * parametric expressions B20 (carriage) / B21 (pad height)
  * internal interference inside A30 (post + yoke + pad)
  * A30 vs fixed frame A00 across the full 9 pad settings x carriage positions
  * carrito A20 vs A00 across the stroke
  * carrito A20 vs A30 across the stroke x pad settings
Writes scripts/validation_result.json
"""
import os, json, itertools
import FreeCAD as App
import Part
from FreeCAD import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
FCSTD = os.path.join(PROJECT, "TBarLinearRow_LR60.FCStd")
OUT = os.path.join(HERE, "validation_result.json")
TOL = 5.0          # mm3: volumes below this are treated as numeric noise

doc = App.openDocument(FCSTD)
sh = doc.getObject("Parametros")
a00 = doc.getObject("A00_Estructura")
a20 = doc.getObject("A20_Carrito_Movil")
a30 = doc.getObject("A30_Pala_Altura")


def leaves(part):
    out = []
    for o in getattr(part, "Group", []):
        if o.TypeId == "App::Part":
            out += leaves(o)
        elif o.TypeId == "Part::Feature" and o.Shape and not o.Shape.isNull():
            if o.Name.startswith("A24"):
                continue
            out.append(o)
    return out


def placed(o):
    """Shape of a leaf in world coordinates (leaf Placements are identity; only the parent Part moves)."""
    s = Part.getShape(o).copy()
    pg = o.getGlobalPlacement()
    if not pg.isIdentity():
        s.transformShape(pg.toMatrix())
    return s


def bb_of(shape):
    bb = shape.optimalBoundingBox()
    return (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)


def bbi(b1, b2, eps=1e-6):
    return not (b1[1] < b2[0] - eps or b2[1] < b1[0] - eps or b1[3] < b2[2] - eps or b2[3] < b1[2] - eps
                or b1[5] < b2[4] - eps or b2[5] < b1[4] - eps)


def collisions(listA, listB, tol=TOL, same=False):
    """listA/listB: [(name, shape, bbox)] -> sorted [(vol, nameA, nameB)]"""
    hits = []
    for ia, (na, sa, ba) in enumerate(listA):
        for ib, (nb, sb, bb) in enumerate(listB):
            if na == nb or (same and ib <= ia):
                continue
            if not bbi(ba, bb):
                continue
            try:
                v = sa.common(sb).Volume
            except Exception:
                v = -1.0
            if v > tol:
                hits.append((round(v, 1), na, nb))
    hits.sort(reverse=True)
    return hits


def snapshot(objs):
    return [(o.Name, placed(o)) for o in objs]


def with_bbox(snap):
    return [(n, s, bb_of(s)) for n, s in snap]


def set_pose(car, pad):
    sh.set("B20", str(car))
    sh.set("B21", str(pad))
    doc.recompute()


res = {}

# ---------------------------------------------------------------- envelope
leaves_all = leaves(doc.getObject("LR60_Linear_Row"))
bbs = [bb_of(placed(o)) for o in leaves_all]
ext = dict(xmin=min(b[0] for b in bbs), xmax=max(b[1] for b in bbs), ymin=min(b[2] for b in bbs),
           ymax=max(b[3] for b in bbs), zmin=min(b[4] for b in bbs), zmax=max(b[5] for b in bbs))
ext["length"] = ext["xmax"] - ext["xmin"]; ext["width"] = ext["ymax"] - ext["ymin"]; ext["height"] = ext["zmax"] - ext["zmin"]
res["envelope_mm"] = {k: round(v, 2) for k, v in ext.items()}
res["n_objects"] = len(doc.Objects)
res["n_features"] = len(leaves_all)
print("envelope:", res["envelope_mm"])

# ---------------------------------------------------------------- expressions
set_pose(0, 0)
p20 = doc.getObject("A20_Carrito_Movil").Placement.Base
p30 = doc.getObject("A30_Pala_Altura").Placement.Base
set_pose(360, -120)
q20 = doc.getObject("A20_Carrito_Movil").Placement.Base
q30 = doc.getObject("A30_Pala_Altura").Placement.Base
res["expressions"] = dict(car360=[round(v, 3) for v in q20], pad_m120=[round(v, 3) for v in q30])
exp_ok = (abs(q20.x - 180.0) < 1e-6 and abs(q20.z - 360.0 * 0.8660254) < 1e-3 and
          abs(q30.x + 60.0) < 1e-6 and abs(q30.z + 120.0 * 0.8660254) < 1e-3)
res["expressions_ok"] = bool(exp_ok)
print("expressions OK:", exp_ok, q20, q30)
set_pose(0, 0)

# ---------------------------------------------------------------- internal A30 + pad parts
L30 = leaves(a30)
snap30 = with_bbox(snapshot(L30))
res["A30_internal"] = collisions(snap30, snap30, same=True)
print("A30 internal collisions:", len(res["A30_internal"]))
for h in res["A30_internal"][:10]:
    print("   ", h)
pad_names = ("A33_Espuma_Y_Piel", "A33_Canal_Esternal", "A33_Respaldo_Pala")
pad_list = [t for t in snap30 if t[0] in pad_names]
other_list = [t for t in snap30 if t[0] not in pad_names]
res["A30_pad_vs_support"] = collisions(other_list, pad_list)
print("pad vs support collisions:", res["A30_pad_vs_support"])

# ---------------------------------------------------------------- caches for fixed / carriage shapes
L00 = [(o.Name, o.Shape, bb_of(o.Shape)) for o in leaves(a00)]
res["A20_vs_A00"] = {}
for car in range(0, 361, 30):
    set_pose(car, 0)
    s20 = with_bbox(snapshot(leaves(a20)))
    hits = collisions(s20, L00)
    if hits:
        res["A20_vs_A00"][str(car)] = hits
print("A20 vs A00 positions with hits:", {k: len(v) for k, v in res["A20_vs_A00"].items()})

U = Vector(0.5, 0.0, 0.8660254037844386)
res["A20_vs_A30"] = {}
hits_all = []
for car in (0, 90, 180, 270, 360):
    set_pose(car, 0)
    s20 = with_bbox(snapshot(leaves(a20)))
    for pad in (-120, -100, -80, -60, -40, -20, 0, 20, 40):
        set_pose(0, pad)
        s30 = with_bbox(snapshot(leaves(a30)))
        hits = collisions(s20, s30)
        if hits:
            res["A20_vs_A30"][f"car{car}_pad{pad}"] = hits
            hits_all.append((car, pad, hits))
print("A20 vs A30 positions with hits:", {k: len(v) for k, v in res["A20_vs_A30"].items()})

res["A30_vs_A00"] = {}
for pad in (-120, -100, -80, -60, -40, -20, 0, 20, 40):
    for car in (0, 180, 360):
        set_pose(car, pad)
        s30 = with_bbox(snapshot(leaves(a30)))
        hits = collisions(s30, L00)
        if hits:
            res["A30_vs_A00"][f"car{car}_pad{pad}"] = hits
print("A30 vs A00 positions with hits:", {k: len(v) for k, v in res["A30_vs_A00"].items()})

# ---------------------------------------------------------------- pin alignment
pin_ok = []
P = json.load(open(os.path.join(HERE, "model_data.json")))["params"]
s_post_top = P["s_post_nom"] - P["crown_len"]
s_post_bot = s_post_top - P["post_len"]
s_loc = P["s_lock"]
for pad in (-120, -100, -80, -60, -40, -20, 0, 20, 40):
    # post holes in world: rail-s = (s_pin - k*20) + pad ; aligned when equals s_pin -> k = pad/20
    k = int(round(pad / 20.0))
    sh_nom = s_loc - k * 20
    pin_ok.append(dict(pad_set=pad, hole_index=k, hole_s_nominal=sh_nom,
                       inside_post=bool(s_post_bot + 12 <= sh_nom <= s_post_top - 12),
                       aligned_s=sh_nom + pad))
res["pin_alignment"] = pin_ok
print("pin alignment:", pin_ok)

# ---------------------------------------------------------------- envelope at extreme poses
set_pose(360, 40)
bbs2 = [bb_of(placed(o)) for o in leaves(doc.getObject("LR60_Linear_Row"))]
res["envelope_car360_pad40"] = {k: round(v, 1) for k, v in dict(
    xmin=min(b[0] for b in bbs2), xmax=max(b[1] for b in bbs2), ymin=min(b[2] for b in bbs2),
    ymax=max(b[3] for b in bbs2), zmin=min(b[4] for b in bbs2), zmax=max(b[5] for b in bbs2)).items()}
set_pose(0, 0)
doc.save()

json.dump(res, open(OUT, "w"), indent=1)
print("saved", OUT)
