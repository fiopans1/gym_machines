# -*- coding: utf-8 -*-
"""
LR-60 / L7YX Linear T-Bar Row - parametric FreeCAD builder (all dimensions in mm).
Run: /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_l7yx.py
"""
import os, sys, math, json, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App
import Part
from FreeCAD import Vector

import l7yx_helpers as H
from l7yx_helpers import (make_box, make_cyl, make_cyl_dir, make_ring, make_hex_prism, make_hex_bolt,
                          make_button_bolt, rounded_plate, fillet_edges, chamfer_edges, rhs_along,
                          plate_local_xz, capsule_slot_tool, sweep_tube, make_spring, text_solid,
                          fuse_all, cut_safe, basis_from_z, local_to_world)

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
OUT_FCSTD = os.path.join(PROJECT, "TBarLinearRow_LR60.FCStd")
OUT_STEP = os.path.join(PROJECT, "TBarLinearRow_LR60.step")
OUT_JSON = os.path.join(HERE, "model_data.json")

# ============================================================================
# 0. PARAMETERS (mm / degrees)
# ============================================================================
P = dict(
    overall_length=1654.0, overall_width=1100.0, overall_height=1241.0, frame_width=550.0,
    rail_angle_deg=60.0,
    # ladder
    s_beam_build0=-20.0, s_beam_build1=1040.0, s_top_cut=946.0,
    z_top_frame=820.0, z_foot_top=20.0,
    top_cross_s0=896.0, top_cross_s1=946.0, top_cross_y0=72.0,
    hub_s0=884.0, hub_s1=938.0, hub_bore=78.0,
    beam_y=225.0, beam_w=50.0, beam_h=100.0, beam_t=3.0,
    # guide system / carriage
    shaft_y=105.0, shaft_r=20.0, shaft_s0=50.0, shaft_s1=913.0,
    s_c_rest=420.0, stroke=360.0, box_half_s=100.0,
    box_m0=-65.0, box_m1=65.0, box_half_y=165.0,
    lower_cross_s=50.0, upper_cross_s=950.0,
    bumper_s0=885.0, bumper_s1=896.0, carriage_hole=84.0,
    spring_s0=95.0, spring_s1=300.0,
    # handles (carriage local)
    handle_h=150.0, handle_d=120.0, arch_apex_h=370.0,
    # pad
    pad_center_x=475.0, pad_top_z=1241.0, pad_len=330.0, pad_w_bot=300.0, pad_w_top=240.0,
    pad_th=90.0, pad_angle_deg=49.0, pad_radius=38.0, pad_relief_w=42.0, pad_relief_d=12.0,
    pad_slide_step=20.0, pad_slide_kmin=-6, pad_slide_kmax=2,
    s_post_nom=1100.0, post_len=230.0, crown_len=34.0, s_lock=912.0,
    # base
    base_x0=140.0, base_x1=1300.0, base_y=225.0, base_z0=108.0, base_z1=208.0, base_w=50.0,
    # platform
    platform_x0=760.0, platform_top_z=250.0, ramp_top_z=510.0, ramp_angle_deg=45.0,
    plate_w=326.0, plate_gap=84.0, plate_t=5.0,
    platform_frame_z0=214.0, platform_frame_z1=244.0,
    front_leg_x=1235.0, front_leg_y=220.0,
    # horn
    horn_m_root=-87.0, horn_len=366.0, horn_od=49.8, horn_load_len=285.0,
)

ALPHA = math.radians(P["rail_angle_deg"])
CA, SA = math.cos(ALPHA), math.sin(ALPHA)
U = Vector(CA, 0.0, SA)
MV = Vector(SA, 0.0, -CA)
EY = Vector(0.0, 1.0, 0.0)
H.ALPHA_DEG, H.ALPHA, H.CA, H.SA, H.U, H.MV, H.EY = P["rail_angle_deg"], ALPHA, CA, SA, U, MV, EY
H.R_LOCAL = App.Matrix(
    U.x, MV.x, 0.0, 0.0,
    U.y, MV.y, 1.0, 0.0,
    U.z, MV.z, 0.0, 0.0,
    0.0, 0.0, 0.0, 1.0,
)

def rp(s, m=0.0, y=0.0):
    """Rail coordinates (s along rail, m normal towards user, y lateral) in mm -> world Vector."""
    return Vector(CA * s + SA * m, y, SA * s - CA * m)

def rxf(shape):
    """Transform a rail-local shape (x=s, y=m, z=lateral) in mm to world."""
    return shape.transformGeometry(H.R_LOCAL)

RAIL_TO_WORLD = lambda x, z: (x * CA + z * SA, x * SA - z * CA)
WORLD_TO_RAIL = lambda X, Z: (X * CA + Z * SA, X * SA - Z * CA)

# pad geometry (world)
PAD_ANGLE = math.radians(P["pad_angle_deg"])
PAD_N = Vector(math.cos(PAD_ANGLE), 0.0, math.sin(PAD_ANGLE))     # face normal
PAD_T = Vector(-math.sin(PAD_ANGLE), 0.0, math.cos(PAD_ANGLE))    # up along torso
PAD_DATUM_OFFSET = 5.9   # rounded top edge of the cushion sits ~5.9 mm below the un-filleted corner
PAD_NOM = Vector(P["pad_center_x"], 0.0, P["pad_top_z"] + PAD_DATUM_OFFSET - (P["pad_len"] / 2.0) * PAD_T.z)
P["pad_top_actual"] = PAD_NOM.z + (P["pad_len"] / 2.0) * PAD_T.z
# horn extents
_horn_root_w = rp(P["s_c_rest"], P["horn_m_root"])
_horn_tip_w = _horn_root_w + (-MV) * P["horn_len"]
# cap Ø54 at the tip: its outermost X = tip axis X - R * CA (because the axis is inclined 30 deg from +X)
P["horn_tip_x"] = _horn_tip_w.x - 27.0 * CA
P["horn_tip_z"] = _horn_tip_w.z
P["horn_root_x"], P["horn_root_z"] = _horn_root_w.x, _horn_root_w.z
P["front_extent_x"] = P["horn_tip_x"] + P["overall_length"]

# pad slide range
PAD_SHIFTS = [k * P["pad_slide_step"] for k in range(P["pad_slide_kmin"], P["pad_slide_kmax"] + 1)]
# platform ramp geometry
_ra = math.radians(P["ramp_angle_deg"])
_ramp_dz = P["ramp_top_z"] - P["platform_top_z"]
_ramp_dx = _ramp_dz / math.tan(_ra)
P["ramp_tip_surface_x"] = P["front_extent_x"] - P["plate_t"] * math.sin(_ra)
P["platform_hinge_x"] = P["ramp_tip_surface_x"] - _ramp_dx
P["platform_ramp_len"] = math.hypot(_ramp_dx, _ramp_dz)
P["s_c_top"] = P["s_c_rest"] + P["stroke"]

# ============================================================================
# 1. DOCUMENT / STYLE / CONTAINERS
# ============================================================================
doc = App.newDocument("LR60_Linear_Row")
doc.Label = "LR-60 · T-Bar Linear Row"

# key: (diffuse, specular, shininess, density kg/mm3, material description)
PALETTE = {
    "frame":        ((0.110, 0.120, 0.140), (0.38, 0.38, 0.42), 0.35, 7.85e-6, "Acero S355 · pintura epoxi negra (RHS 100×50×3)"),
    "frame_edge":   ((0.145, 0.160, 0.185), (0.42, 0.42, 0.46), 0.40, 7.85e-6, "Acero S355 · pintura epoxi negra"),
    "graphite":     ((0.175, 0.190, 0.215), (0.48, 0.49, 0.53), 0.45, 7.85e-6, "Acero S355 · grafito texturizado"),
    "graphite_lt":  ((0.250, 0.270, 0.305), (0.55, 0.57, 0.62), 0.50, 7.85e-6, "Acero mecanizado · grafito"),
    "steel":        ((0.660, 0.690, 0.730), (0.95, 0.95, 0.98), 0.80, 7.85e-6, "Acero aleado · niquelado"),
    "stainless":    ((0.740, 0.760, 0.790), (1.0, 1.0, 1.0), 0.85, 7.90e-6, "Acero inoxidable 304 · cepillado"),
    "stainless_kn": ((0.640, 0.660, 0.700), (0.95, 0.95, 0.98), 0.72, 7.90e-6, "Acero inoxidable 304 · moleteado"),
    "chrome":       ((0.820, 0.850, 0.890), (1.0, 1.0, 1.0), 0.95, 7.85e-6, "Eje 42CrMo4 · cromado duro"),
    "black_oxide":  ((0.055, 0.058, 0.065), (0.45, 0.45, 0.48), 0.55, 7.85e-6, "Acero 8.8 · óxido negro"),
    "bolt":         ((0.550, 0.570, 0.610), (0.85, 0.85, 0.90), 0.75, 7.85e-6, "Acero inox A4-70 · tornillería"),
    "aluminum":     ((0.720, 0.740, 0.770), (0.85, 0.86, 0.90), 0.70, 2.70e-6, "Aluminio 6061-T6 · anodizado natural"),
    "alu_dark":     ((0.220, 0.240, 0.270), (0.55, 0.57, 0.62), 0.60, 2.70e-6, "Aluminio 6061-T6 · anodizado negro"),
    "bronze":       ((0.660, 0.480, 0.250), (0.95, 0.80, 0.52), 0.78, 2.70e-6, "Aluminio 5052 · anodizado bronce titanio"),
    "bronze_dk":    ((0.460, 0.330, 0.175), (0.84, 0.66, 0.38), 0.68, 2.70e-6, "Aluminio 5052 · anodizado bronce oscuro"),
    "pad":          ((0.078, 0.075, 0.080), (0.26, 0.26, 0.29), 0.22, 0.16e-6, "Espuma HR 55 kg/m³ + piel PU negra"),
    "pad_seam":     ((0.205, 0.195, 0.200), (0.30, 0.30, 0.32), 0.25, 0.30e-6, "Piel PU · fondo de canal"),
    "rubber":       ((0.042, 0.042, 0.047), (0.18, 0.18, 0.20), 0.20, 1.15e-6, "Caucho EPDM 70 Shore A"),
    "spring":       ((0.860, 0.300, 0.045), (0.80, 0.55, 0.30), 0.45, 7.85e-6, "Resorte SiCr Ø4.2 · epoxi naranja"),
    "pu_orange":    ((0.930, 0.360, 0.035), (0.50, 0.42, 0.30), 0.30, 1.20e-6, "Poliuretano 92 Shore A · naranja"),
    "pu_red":       ((0.800, 0.075, 0.030), (0.50, 0.30, 0.28), 0.35, 1.20e-6, "Poliuretano 60 Shore D · rojo"),
    "accent":       ((0.920, 0.240, 0.035), (0.85, 0.62, 0.42), 0.60, 2.70e-6, "Aluminio 6061 · anodizado naranja intenso"),
    "uhmw":         ((0.780, 0.760, 0.690), (0.30, 0.30, 0.28), 0.30, 0.94e-6, "UHMW-PE · patines de deslizamiento"),
    "plate":        ((0.042, 0.042, 0.048), (0.20, 0.20, 0.22), 0.22, 1.15e-6, "Disco bumper 20 kg · caucho + núcleo acero"),
    "white":        ((0.880, 0.880, 0.870), (0.65, 0.65, 0.65), 0.35, 1.20e-6, "Vinilo / rotulación técnica"),
}

PALETTE.update({
    "alu_graphite":    ((0.155, 0.170, 0.195), (0.48, 0.49, 0.53), 0.45, 2.70e-6, "Aluminio 6061-T6 · anodizado grafito"),
    "alu_graphite_lt": ((0.240, 0.260, 0.295), (0.54, 0.56, 0.61), 0.50, 2.70e-6, "Aluminio 6061-T6 · mecanizado grafito"),
})

def set_appearance(obj, key):
    diff, spec, shin, dens, matname = PALETTE[key]
    try:
        m = App.Material()
        m.DiffuseColor = diff
        m.SpecularColor = spec
        m.Shininess = shin
        m.Transparency = 0.0
        m.AmbientColor = tuple(c * 0.35 for c in diff)
        obj.ViewObject.ShapeAppearance = [m]
    except Exception:
        try:
            obj.ViewObject.ShapeColor = diff + (1.0,)
        except Exception:
            pass
    try:
        obj.ViewObject.LineColor = tuple(max(0.0, c * 0.6) for c in diff) + (1.0,)
        obj.ViewObject.LineWidth = 0.6
        obj.ViewObject.DisplayMode = "Flat Lines"
    except Exception:
        pass

ROOT = doc.addObject("App::Part", "LR60_Linear_Row")
ROOT.Label = "LR-60 · T-Bar Linear Row"

def add_part(name, label, parent=ROOT):
    p = doc.addObject("App::Part", name)
    p.Label = label
    if parent is not None:
        parent.addObject(p)
    return p

A00 = add_part("A00_Estructura", "A00 · Estructura fija")
E01 = add_part("E01_Chasis_Inclinado", "E01 · Chasis inclinado 100×50×3", A00)
E02 = add_part("E02_Base_Fijacion", "E02 · Base, patas y anclajes", A00)
E03 = add_part("E03_Viga_Base_y_Gusset", "E03 · Vigas base laterales y cartelas", A00)
E04 = add_part("E04_Guias_Lineales", "E04 · Guías lineales Ø40", A00)
E05 = add_part("E05_Resortes_y_Topes", "E05 · Resortes y topes", A00)
E06 = add_part("E06_Bancada_Soporte", "E06 · Subchasis de bancada", A00)
E07 = add_part("E07_Placas_Antideslizantes", "E07 · Placas antideslizantes (bronce)", A00)
E08 = add_part("E08_Herramientas_y_Marcas", "E08 · Tornillería y rotulación", A00)
E09 = add_part("E09_Mastil_y_Bloqueo", "E09 · Mástil fijo: bloqueo de altura", A00)

A20 = add_part("A20_Carrito_Movil", "A20 · Carrito móvil (desliza +U)")
A21 = add_part("A21_Cuerpo_Carrito", "A21 · Cuerpo del carrito", A20)
A22 = add_part("A22_Sistema_Asas", "A22 · Sistema de asas (3 pares)", A20)
A23 = add_part("A23_Cuerno_Carga", "A23 · Cuerno de carga central", A20)
A24 = add_part("A24_Peso_Demo", "A24 · Disco demo 20 kg (ocultable)", A20)

A30 = add_part("A30_Pala_Altura", "A30 · Pala regulable en altura (desliza +U)")
A31 = add_part("A31_Poste_Telescopico", "A31 · Poste telescópico de altura", A30)
A32 = add_part("A32_Yugo_Lateral", "A32 · Yugo lateral de pala (corona, brazos y 2 barras laterales)", A30)
A33 = add_part("A33_Pala_ACOLCHADO", "A33 · Pala acolchada", A30)

REGISTRY = []

def _bake_any(shape):
    """Return a copy of shape with every Placement/Location baked into the geometry (identity Placement)."""
    sh = shape.copy()
    loc = sh.Placement
    if not loc.isIdentity():
        sh.Placement = App.Placement()
        sh = sh.transformGeometry(loc.toMatrix())
    if sh.ShapeType == "Compound":
        subs = [_bake_any(s) for s in sh.SubShapes]
        return Part.makeCompound(subs)
    return sh


def add(part, name, label, shape, color, visible=True, mat_override=None):
    if shape is None:
        print("!! null shape:", name)
        return None
    shape = _bake_any(shape)
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    part.addObject(obj)
    set_appearance(obj, color)
    vol = 0.0
    try:
        vol = float(shape.Volume)
    except Exception:
        pass
    dens = PALETTE[color][3]
    matname = mat_override if mat_override else PALETTE[color][4]
    try:
        bb = shape.optimalBoundingBox()
        bbox = [bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax]
    except Exception:
        bbox = [0.0] * 6
    REGISTRY.append(dict(module=part.Label, name=name, label=label, color=color, material=matname,
                         volume_mm3=vol, mass_kg=vol * dens, visible=visible, bbox=bbox))
    if not visible:
        try:
            obj.ViewObject.Visibility = False
        except Exception:
            pass
    return obj

def add_compound(part, name, label, shapes, color, visible=True):
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        return None
    return add(part, name, label, Part.makeCompound(shapes), color, visible)

def rhs_local_box(s0, s1, m0, m1, y0, y1, wall=0.0, fillet=0.0):
    """Rectangular tube/box in rail-local mm coordinates (s, m, y_lat); local solid."""
    outer = Part.makeBox(s1 - s0, m1 - m0, y1 - y0)
    outer.translate(Vector(s0, m0, y0))
    if wall > 0:
        inner = Part.makeBox(s1 - s0 - 2 * wall, m1 - m0 - 2 * wall, y1 - y0 - 2 * wall)
        inner.translate(Vector(s0 + wall, m0 + wall, y0 + wall))
        outer = outer.cut(inner)
    if fillet > 0:
        ledges = [e for e in outer.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        try:
            outer = outer.makeFillet(fillet, ledges)
        except Exception:
            pass
    return outer

def rail_plate_ui(shape_xy, s_left, y_bottom, m_front, thickness):
    """Place a local-XY plate (extruded +Z by thickness) into rail UI orientation:
       local X -> +s, local Y -> +y(lateral), local Z -> +m."""
    M = App.Matrix(1, 0, 0, s_left, 0, 0, 1, m_front, 0, 1, 0, y_bottom, 0, 0, 0, 1)
    return rxf(shape_xy.transformGeometry(M))

def rail_xz_plate(points_sm, thickness, y_center=0.0):
    """Extrude polygon in rail (s,m) mm along lateral Y."""
    return rxf(plate_local_xz(points_sm, thickness, y_center=y_center))


def rail_sm_prism(points_sm, thickness, y_center=0.0):
    """Extrude polygon given in rail (s,m) mm along lateral Y (local z), centred at y_center."""
    pts = [Vector(sv, mv, 0.0) for sv, mv in points_sm]
    face = Part.Face(Part.makePolygon(pts + [pts[0]]))
    sol = face.extrude(Vector(0.0, 0.0, thickness))
    sol.translate(Vector(0.0, 0.0, y_center - thickness / 2.0))
    return rxf(sol)


# ============================================================================
# 2. LADDER + FEET + TOP FRAME
# ============================================================================
def build_ladder():
    cut_low = make_box(-3000, 3000, -2000, 2000, -2000, P["z_foot_top"])
    cut_high = make_box(-3000, 3000, -2000, 2000, P["z_top_frame"], 4000)
    cut_mid = make_box(-3000, 3000, -2000, 2000, -2000, P["z_foot_top"] + 0.1)
    for side, ys in (("L", -P["beam_y"]), ("R", P["beam_y"])):
        p0 = rp(P["s_beam_build0"], 0.0, ys)
        p1 = rp(P["s_beam_build1"], 0.0, ys)
        beam = rhs_along(p0, p1, P["beam_w"], P["beam_h"], wall=P["beam_t"], xhint=EY, fillet=2.0, hollow=True)
        beam = beam.cut(make_box(-3000, 3000, -2000, 2000, -2000, P["z_foot_top"]))
        beam = beam.cut(make_box(-3000, 3000, -2000, 2000, P["z_top_frame"], 4000))
        add(E01, f"E01_Larguero_{side}", f"Larguero inclinado {side} · RHS 100×50×3", beam, "frame")
        # small top closing plate (flat, flush with frame top)
        # beam footprint at z=1025 spans X from 534 to 621 (computed from geometry); use rail local slanted clip
        cap_pts = []
        zc = P["z_top_frame"]
        # intersection of beam lines with z=1025 and z=1025-4
        top_poly = []
        for m in (-P["beam_w"] / 2.0, P["beam_w"] / 2.0):
            s_top = (zc + CA * m) / SA
            X = CA * s_top + SA * m
            top_poly.append((X, zc))
        # simple 4-corner slanted parallelogram top plate inside beam footprint
        def XZ_of_sm(s, m):
            return (CA * s + SA * m, SA * s - CA * m)
        s_a = (zc + CA * (-25.0)) / SA
        s_b = (zc + CA * (-25.0) - 4.0) / SA
        s_c = (zc + CA * (25.0) - 4.0) / SA
        s_d = (zc + CA * (25.0)) / SA
        poly = [XZ_of_sm(s_a, -25.0), XZ_of_sm(s_d, 25.0), XZ_of_sm(s_c, 25.0), XZ_of_sm(s_b, -25.0)]
        # cap is a thin XZ plate; but plate_local_xz extrudes along Y, whereas cap lies in XY.
        # use a simple plate in XY covering beam top footprint (approx 94 x 52 rectangle)
        cxp = (XZ_of_sm(s_a, -25.0)[0] + XZ_of_sm(s_d, 25.0)[0]) / 2.0
        cap = make_box(cxp - 50.0, cxp + 50.0, ys - 25.0, ys + 25.0, zc - 3.0, zc + 0.5)
        add(E01, f"E01_Tapa_Sup_{side}", f"Tapa superior larguero {side}", cap, "frame_edge")

    # top crossbeam: two RHS halves + central guide hub (the telescopic post slides through the hub bore)
    wedge = make_box(-3000, 3000, -2000, 2000, P["z_top_frame"], 4000)
    s0, s1 = P["top_cross_s0"], P["top_cross_s1"]
    yh = P["top_cross_y0"]
    for side_tag, y0, y1 in (("L", -200.0, -yh), ("R", yh, 200.0)):
        outer = Part.makeBox(s1 - s0, 100.0, y1 - y0); outer.translate(Vector(s0, -50.0, y0))
        inner = Part.makeBox(s1 - s0 - 6.0, 94.0, (y1 - y0) - 4.0); inner.translate(Vector(s0 + 3.0, -47.0, y0 + 2.0))
        ledges = [e for e in outer.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        try:
            outer = outer.makeFillet(2.0, ledges)
        except Exception:
            pass
        half = rxf(outer.cut(inner))
        # clearance bores in the rear wall for the guide shafts (shafts end inside the hollow crossbeam)
        for ys in (-P["shaft_y"], P["shaft_y"]):
            p_a, p_b = rp(s0 - 4.0, 0.0, ys), rp(s0 + 8.0, 0.0, ys)
            half = half.cut(make_cyl(p_a, p_b, P["shaft_r"] + 1.25, segs=48))
        half = half.cut(wedge)
        add(E01, f"E01_Travesano_Superior_{side_tag}", f"Semi-travesaño superior {side_tag} · RHS 100×50×3 con paso de eje Ø42,5", half, "frame")
    # central guide hub: block 54(s) x 100(m) x 144(Y) with a 78x78 through bore for the sliding post
    h0, h1 = P["hub_s0"], P["hub_s1"]
    hb = P["hub_bore"] / 2.0
    hub_o = Part.makeBox(h1 - h0, 100.0, 144.0); hub_o.translate(Vector(h0, -50.0, -72.0))
    try:
        ledges = [e for e in hub_o.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        hub_o = hub_o.makeFillet(3.0, ledges)
    except Exception:
        pass
    hub_i = Part.makeBox((h1 - h0) + 20.0, 2.0 * hb, 2.0 * hb); hub_i.translate(Vector(h0 - 10.0, -hb, -hb))
    hub = rxf(hub_o.cut(hub_i)).cut(wedge)
    add(E01, "E01_Nodo_Central_Mastil", "Nodo central guía del mástil · bloque 144×100×54 con alojamiento 78×78", hub, "frame")

    # --- rear foot plates, rubber pads, anchor bolts, gussets
    for side, ys in (("L", -P["beam_y"]), ("R", P["beam_y"])):
        plate = rounded_plate(230.0, 100.0, 6.0, r=14.0)
        cutters = [make_cyl(Vector(hx, 0, -2), Vector(hx, 0, 10), 7.0) for hx in (-72.0, 88.0)]
        plate = plate.cut(fuse_all(cutters))
        plate = local_to_world(plate, Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1), Vector(10.0, ys, P["z_foot_top"] - 6.0))
        add(E02, f"E02_Piso_Trasero_{side}", f"Pletina de anclaje trasera {side} · 230×100×6", plate, "frame")
        pad = rounded_plate(218.0, 90.0, 12.0, r=12.0)
        pad = local_to_world(pad, Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1), Vector(10.0, ys, 0.0))
        add(E02, f"E02_Goma_Trasera_{side}", f"Base antivibración trasera {side}", pad, "rubber")
        yc = ys + (29.0 if ys > 0 else -29.0)
        tri = plate_local_xz([(-44.0, P["z_foot_top"]), (108.0, P["z_foot_top"]), (92.0, 135.0)], 8.0, y_center=yc)
        add(E02, f"E02_Cartela_Pie_{side}", f"Cartela de pie {side} · 8 mm", tri, "frame")
        for hx, bx in (("A", -62.0), ("B", 78.0)):
            b = make_hex_bolt(Vector(bx, ys, P["z_foot_top"]), Vector(0, 0, 1), 14.0)
            add(E08, f"E08_Perno_Anclaje_{side}_{hx}", f"Perno de anclaje M12 {side}-{hx}", b, "black_oxide")


# ============================================================================
# 3. SHAFTS, CROSSBARS, SPRINGS, STOPPERS
# ============================================================================
def build_shafts_and_springs():
    # --- lower crossbar across ladder (springs / shaft lower support)
    s0, s1 = P["lower_cross_s"] - 25.0, P["lower_cross_s"] + 25.0
    outer = Part.makeBox(s1 - s0, 80.0, 402.0); outer.translate(Vector(s0, -40.0, -201.0))
    inner = Part.makeBox(s1 - s0 - 6.0, 74.0, 404.0); inner.translate(Vector(s0 + 3.0, -37.0, -202.0))
    add(E04, "E04_Travesano_Inferior", "Travesaño inferior de guías · RHS 80×50×3", rxf(outer.cut(inner)), "frame")

    for side, ys in (("L", -P["shaft_y"]), ("R", P["shaft_y"])):
        p0, p1 = rp(P["shaft_s0"], 0.0, ys), rp(P["shaft_s1"], 0.0, ys)
        shaft = make_cyl(p0, p1, P["shaft_r"], segs=64)
        # chamfer both end rims
        try:
            ends = [e for e in shaft.Edges if (e.CenterOfMass - p0).Length < 1.0 or (e.CenterOfMass - p1).Length < 1.0]
            shaft = shaft.makeChamfer(1.5, ends)
        except Exception:
            pass
        add(E04, f"E04_Eje_{side}", f"Eje guía {side} · Ø40×{int(P['shaft_s1']-P['shaft_s0'])} cromado duro", shaft, "chrome")

        # lower shaft clamp collar at the lower crossbar
        sc = 60.0
        ring = make_ring(rp(sc, 0, ys), U, 32.0, 20.15, 28.0)
        add(E04, f"E04_Collar_{side}_Inf", f"Collar de fijación de eje {side} Inf · Ø64", ring, "black_oxide")
        outdir = EY if ys > 0 else -EY
        b = make_hex_bolt(rp(sc + 14.0, 0.0, ys + (32.0 if ys > 0 else -32.0)), outdir, 8.0)
        add(E04, f"E04_Prisonero_{side}_Inf", f"Prisionero M8 collar {side} Inf", b, "bolt")
        # upper retainer collar, seated inside the hollow top crossbeam (axial stop of the shaft)
        ring = make_ring(rp(P["top_cross_s0"] + 14.0, 0, ys), U, 32.0, 20.15, 18.0)
        add(E04, f"E04_Collar_{side}_Sup", f"Collar de retención superior {side} · Ø64 (alojado en travesaño)", ring, "black_oxide")

        # spring seat washer
        add(E05, f"E05_Asiento_Resorte_{side}", f"Arandela asiento resorte {side}", make_ring(rp(P["spring_s0"] - 5.0, 0, ys), U, 34.0, 20.2, 5.0), "steel")
        # spring
        sp0, sp1 = rp(P["spring_s0"], 0.0, ys), rp(P["spring_s1"], 0.0, ys)
        spring = make_spring(sp0, sp1, mean_r=27.0, wire_r=4.2, coils=11.0, end_rings=True)
        add(E05, f"E05_Resorte_{side}", f"Resorte helicoidal {side} · Ø62×Ø4.2 naranja", spring, "spring")
        # upper bump stop: PU ring around the shaft, against the rear face of the top crossbeam
        b0, b1 = P["bumper_s0"], P["bumper_s1"]
        bump = make_ring(rp(b0, 0, ys), U, 31.0, 20.25, b1 - b0)
        add(E05, f"E05_Tope_Superior_{side}", f"Tope superior PU {side} · {b1-b0:.0f} mm (92 Shore A)", bump, "pu_orange")


# ============================================================================
# 4. BASE SPINE, GUSSET, FRONT LEGS
# ============================================================================
def build_base_spine():
    # ---- two lateral base beams (one per side, in the vertical planes of the ladder beams) ----
    x1, z0, z1 = P["base_x1"], P["base_z0"], P["base_z1"]
    yb, hw = P["base_y"], P["base_w"] / 2.0          # 225 mm, 25 mm
    zc = 0.5 * (z0 + z1)
    # half-space behind the ladder front face (rail m < 50): copes the rear end of both beams so they butt
    # cleanly against the front faces of the ladder beams (same lateral planes, y in [200, 250])
    rear_cope = rxf(make_box(-500.0, 2000.0, -400.0, 50.0, -300.0, 300.0))
    for side, ys in (("L", -yb), ("R", yb)):
        beam = rhs_along(Vector(80.0, ys, zc), Vector(x1, ys, zc), P["base_w"], z1 - z0, wall=3.0, xhint=EY, fillet=2.0, hollow=True)
        beam = beam.cut(rear_cope)
        add(E03, f"E03_Viga_Base_{side}", f"Viga base lateral {side} · RHS 100×50×3 (sin viga central)", beam, "frame")
        add(E03, f"E03_Tapa_Frontal_{side}", f"Tapa frontal viga base {side} · 6 mm", make_box(x1 - 2.0, x1 + 4.0, ys - hw, ys + hw, z0, z1), "frame_edge")

    # ---- rear lower crossmember of the ladder (between the ladder beams, y = +-200) ----
    s0, s1 = 235.0, 285.0
    outer = Part.makeBox(s1 - s0, 100.0, 400.0); outer.translate(Vector(s0, -50.0, -200.0))
    inner = Part.makeBox(s1 - s0 - 6.0, 94.0, 404.0); inner.translate(Vector(s0 + 3.0, -47.0, -202.0))
    add(E03, "E03_Travesano_Trasero", "Travesaño trasero inferior del chasis · RHS 100×50×3", rxf(outer.cut(inner)), "frame")

    # ---- two lateral laser-cut webs (6 mm, with window) welded on the outer face of each side frame ----
    #      bottom edge rests on the lateral base beam (z=208); upper-left edge follows the ladder front face
    outer_pts = [(166.3, 208.0), (724.0, 208.0), (618.0, 304.0), (430.0, 386.0), (294.5, 430.0)]
    window_pts = [(332.0, 246.0), (654.0, 246.0), (566.0, 308.0), (440.0, 360.0), (396.0, 342.0)]
    for side, yw in (("L", -yb - hw - 3.0), ("R", yb + hw + 3.0)):
        web = plate_local_xz(outer_pts, 6.0, y_center=yw)
        try:
            web = web.cut(plate_local_xz(window_pts, 50.0, y_center=yw))
        except Exception as exc:
            print("web window cut failed:", exc)
        add(E03, f"E03_Cartela_Lateral_{side}", f"Cartela lateral calada {side} · 6 mm", web, "frame")

    # ---- front legs: 60x60x3 from the anchor plate up to the underside of the lateral base beams ----
    fx, fy = P["front_leg_x"], P["front_leg_y"]
    cross = rhs_along(Vector(fx, -190.0, 73.0), Vector(fx, 190.0, 73.0), 30.0, 30.0, wall=2.0, xhint=Vector(1, 0, 0), fillet=1.2, hollow=True)
    add(E06, "E06_Travesano_Patas", "Travesaño de patas delanteras · 30×30×2", cross, "frame")
    for side, ys in (("L", -fy), ("R", fy)):
        leg = rhs_along(Vector(fx, ys, 20.0), Vector(fx, ys, z0), 60.0, 60.0, wall=3.0, xhint=EY, fillet=1.5, hollow=True)
        add(E02, f"E02_Pata_Delantera_{side}", f"Pata delantera {side} · 60×60×3 (88 mm)", leg, "frame")
        plate = rounded_plate(140.0, 110.0, 8.0, r=10.0)
        cutters = [make_cyl(Vector(hx, 0, -2), Vector(hx, 0, 10), 7.0) for hx in (-42.0, 42.0)]
        plate = plate.cut(fuse_all(cutters))
        plate = local_to_world(plate, Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1), Vector(fx, ys, 12.0))
        add(E02, f"E02_Piso_Delantero_{side}", f"Pletina de anclaje delantera {side} · 140×110×8", plate, "frame")
        pad = rounded_plate(130.0, 100.0, 12.0, r=9.0)
        pad = local_to_world(pad, Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1), Vector(fx, ys, 0.0))
        add(E02, f"E02_Goma_Delantera_{side}", f"Base antivibración delantera {side}", pad, "rubber")
        for hx, bx in (("A", -32.0), ("B", 32.0)):
            add(E08, f"E08_Perno_Anclaje_Del_{side}_{hx}", f"Perno de anclaje M12 del. {side}-{hx}", make_hex_bolt(Vector(fx + bx, ys, 20.0), Vector(0, 0, 1), 12.0), "black_oxide")


# ============================================================================
# 5. PLATFORM SUBFRAME + FOOTPLATES
# ============================================================================
def build_platform_frame():
    xh = P["platform_hinge_x"]
    zf0, zf1 = P["platform_frame_z0"], P["platform_frame_z1"]
    zc = 0.5 * (zf0 + zf1)
    sx0, sx1 = P["platform_x0"] - 25.0, xh + 125.0
    y_side = P["plate_gap"] / 2.0 + P["plate_w"] + 25.0
    for side, ys in (("L", -y_side), ("R", y_side)):
        rail = rhs_along(Vector(sx0, ys, zc), Vector(sx1, ys, zc), 30.0, 30.0, wall=2.0, xhint=Vector(0, 0, 1), fillet=1.2, hollow=True)
        add(E06, f"E06_Larguero_Bancada_{side}", f"Larguero de bancada {side} · RHS 30×30×2", rail, "frame")
    for i, cx in enumerate((P["platform_x0"] + 15.0, 1030.0, 1235.0, xh + 85.0)):
        cr = rhs_along(Vector(cx, -y_side + 15.0, zc), Vector(cx, y_side - 15.0, zc), 30.0, 30.0, wall=2.0, xhint=Vector(0, 0, 1), fillet=1.0, hollow=True)
        add(E06, f"E06_Travesano_{i+1}", f"Travesaño bancada #{i+1} · RHS 30×30×2", cr, "frame")
    yc = P["plate_gap"] / 2.0 + P["plate_w"] / 2.0
    # ramp support gussets (stay below the ramp underside)
    for side, ys in (("L", -(yc - 20.0)), ("R", (yc - 20.0))):
        pts = [(xh - 10.0, zf1), (xh + 122.0, zf1), (xh + 156.0, 393.0), (xh + 130.0, 393.0), (xh + 68.0, 305.0)]
        add(E06, f"E06_Cartela_Rampa_{side}", f"Cartela soporte rampa {side} · 6 mm", plate_local_xz(pts, 6.0, y_center=ys), "frame")
    # hollow hinge barrel Ø40 / Ø32
    hinge_len = 2.0 * (P["plate_w"] + P["plate_gap"] / 2.0 + 6.0)
    hinge = make_ring(Vector(xh, -(P["plate_w"] + P["plate_gap"] / 2.0 + 6.0), 240.0), Vector(0, 1, 0), 20.0, 16.0, hinge_len)
    add(E06, "E06_Bisagra_Rampa", "Tubo bisagra de rampa · Ø40×4", hinge, "frame")
    # ramp side stringers (black RHS 30x30x2) and aluminium back covers
    ra = math.radians(P["ramp_angle_deg"])
    xdir_r = Vector(math.cos(ra), 0.0, math.sin(ra))
    ydir_r = Vector(0.0, 1.0, 0.0)
    zdir_r = Vector(-math.sin(ra), 0.0, math.cos(ra))
    L_out = P["platform_ramp_len"]
    yc = P["plate_gap"] / 2.0 + P["plate_w"] / 2.0
    y_edge = P["plate_gap"] / 2.0 + P["plate_w"] + 8.0
    for side, sg in (("L", -1.0), ("R", 1.0)):
        # stringers along slope, slightly below plate underside
        o = Vector(xh, sg * y_edge, P["platform_top_z"]) - zdir_r * (P["plate_t"] + 15.0) - xdir_r * 2.0
        p0 = o
        p1 = o + xdir_r * (L_out - 26.0)
        strg = rhs_along(p0, p1, 30.0, 28.0, wall=2.0, xhint=ydir_r, fillet=1.0, hollow=True)
        strg = strg.cut(make_box(P["front_extent_x"], P["front_extent_x"] + 300.0, -700.0, 700.0, -100.0, 900.0))
        add(E06, f"E06_Zanca_Rampa_{side}", f"Zanca lateral de rampa {side} · RHS 30×28×2", strg, "frame")
        # back cover (3 mm alu dark) clipped roughly to plate footprint minus 4 mm
        cover = rounded_plate(L_out - 18.0, P["plate_w"] - 6.0, 3.0, r=10.0).translate(Vector(L_out / 2.0 - 3.0, 0, -(P["plate_t"] + 3.0)))
        cover = local_to_world(cover, xdir_r, ydir_r, zdir_r, Vector(xh, P["plate_gap"] / 2.0 + P["plate_w"] / 2.0 * sg, P["platform_top_z"]))
        cover = cover.cut(make_box(P["front_extent_x"], P["front_extent_x"] + 300.0, -700.0, 700.0, -100.0, 900.0))
        add(E06, f"E06_Tapa_Trasera_Rampa_{side}", f"Tapa trasera de rampa {side} · aluminio 3 mm", cover, "alu_graphite")
    # front cross stringer at ramp tip
    tip_o = Vector(xh, 0.0, P["platform_top_z"]) + xdir_r * (L_out - 32.0) - zdir_r * (P["plate_t"] + 16.0)
    cr = rhs_along(tip_o - ydir_r * (y_edge - 12.0), tip_o + ydir_r * (y_edge - 12.0), 26.0, 28.0, wall=2.0, xhint=xdir_r, fillet=1.0, hollow=True)
    cr = cr.cut(make_box(P["front_extent_x"], P["front_extent_x"] + 300.0, -700.0, 700.0, -100.0, 900.0))
    add(E06, "E06_Travesano_Rampa", "Travesaño frontal de rampa · RHS 30×28×2", cr, "frame")

    # UHMW pads between the two lateral base beams and the four subframe crossbars (8 pads, 6 mm)
    pads = []
    yb = P["base_y"]
    zt = P["base_z1"]
    for cx in (P["platform_x0"] + 15.0, 1030.0, 1235.0, xh + 85.0):
        x0p = min(cx - 45.0, P["base_x1"] - 90.0)
        for sg in (-1.0, 1.0):
            pads.append(make_box(x0p, x0p + 90.0, sg * yb - 25.0, sg * yb + 25.0, zt, zf0))
    add_compound(E06, "E06_Patines_UHMW", "Patines UHMW sobre vigas base laterales (×8)", pads, "uhmw")


def build_footplates():
    xh = P["platform_hinge_x"]
    z_top = P["platform_top_z"]
    p_t = P["plate_t"]
    gap, pw = P["plate_gap"], P["plate_w"]
    yc = gap / 2.0 + pw / 2.0
    x0_flat = P["platform_x0"]
    x1_flat = xh - 4.0
    Lf = x1_flat - x0_flat
    th = math.radians(P["ramp_angle_deg"])
    xdir_r = Vector(math.cos(th), 0.0, math.sin(th))
    zdir_r = Vector(-math.sin(th), 0.0, math.cos(th))
    ydir_r = Vector(0.0, 1.0, 0.0)
    L_out = P["platform_ramp_len"]
    strips_flat, strips_ramp, bolts = [], [], []
    sw = 58.0
    gap_s = (pw - 44.0 - 4 * sw) / 3.0

    for side, ys in (("L", -yc), ("R", yc)):
        # flat plate
        base = rounded_plate(Lf, pw, p_t, r=10.0).translate(Vector(0, 0, -p_t))
        plate = local_to_world(base, Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1), Vector((x0_flat + x1_flat) / 2.0, ys, z_top))
        add(E07, f"E07_Placa_Plana_{side}", f"Placa antideslizante plana {side} · 5052 bronce", plate, "bronze")
        for k in range(4):
            sy = -pw / 2.0 + 22.0 + sw / 2.0 + k * (sw + gap_s)
            strip = rounded_plate(Lf - 96.0, sw, 2.6, r=8.0)
            strip = local_to_world(strip, Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1), Vector((x0_flat + x1_flat) / 2.0, ys + sy, z_top))
            strips_flat.append(strip)
        for rx in (x0_flat + 20.0, x1_flat - 20.0):
            for ry in (-pw / 2.0 + 15.0, 0.0, pw / 2.0 - 15.0):
                bolts.append(make_button_bolt(Vector(rx, ys + ry, z_top), Vector(0, 0, 1), 10.0, 3.2))
        # ramp plate
        base_r = rounded_plate(L_out, pw, p_t, r=10.0).translate(Vector(L_out / 2.0, 0, -p_t))
        plate_r = local_to_world(base_r, xdir_r, ydir_r, zdir_r, Vector(xh, ys, z_top))
        add(E07, f"E07_Placa_Rampa_{side}", f"Placa antideslizante inclinada {side} · 45°", plate_r, "bronze")
        for k in range(4):
            sy = -pw / 2.0 + 22.0 + sw / 2.0 + k * (sw + gap_s)
            strip = rounded_plate(L_out - 80.0, sw, 2.6, r=8.0).translate(Vector(L_out / 2.0, sy, 0.0))
            strips_ramp.append(local_to_world(strip, xdir_r, ydir_r, zdir_r, Vector(xh, ys, z_top)))
        for rx in (20.0, L_out - 20.0):
            for ry in (-pw / 2.0 + 15.0, 0.0, pw / 2.0 - 15.0):
                p = Vector(xh, ys, z_top) + xdir_r * rx + Vector(0, ry, 0)
                bolts.append(make_button_bolt(p + zdir_r * 0.2, zdir_r, 10.0, 3.2))

    add_compound(E07, "E07_Bandas_Goma_Plana", "Bandas de goma antideslizante · placas planas", strips_flat, "rubber")
    add_compound(E07, "E07_Bandas_Goma_Rampa", "Bandas de goma antideslizante · rampa", strips_ramp, "rubber")
    add_compound(E08, "E08_Remaches_Placas", "Remaches embutidos placas antideslizantes", bolts, "stainless")

    # front lip / rubber bumper at ramp tip
    tip_center = Vector(xh, 0, z_top) + xdir_r * (L_out - 4.0) + zdir_r * (-p_t * 0.5)
    lip = make_box(-5.0, 5.0, -(gap / 2.0 + pw + 6.0), gap / 2.0 + pw + 6.0, -5.0, 5.0)
    lip = local_to_world(lip, xdir_r, ydir_r, zdir_r, tip_center)
    lip = lip.cut(make_box(P["front_extent_x"], P["front_extent_x"] + 300.0, -700.0, 700.0, -200.0, 900.0))
    add(E07, "E07_Cantonera_Rampa", "Cantonera protectora de rampa · goma", lip, "rubber")

    # central ribbed tab/lever in the gap
    x_tab = xh - 165.0
    z_tab = 262.0
    tab_ang = math.radians(14.0)
    xd = Vector(math.cos(tab_ang), 0, math.sin(tab_ang))
    zd = Vector(-math.sin(tab_ang), 0, math.cos(tab_ang))
    tab = rounded_plate(150.0, 74.0, 10.0, r=10.0).translate(Vector(0, 0, -10.0))
    add(E07, "E07_Pisadera_Central", "Pisadera / asidero central estriado", local_to_world(tab, xd, Vector(0, 1, 0), zd, Vector(x_tab, 0, z_tab + 14.0)), "bronze_dk")
    ribs = []
    for k in range(-3, 4):
        rib = rounded_plate(112.0, 6.0, 3.0, r=2.5)
        ribs.append(local_to_world(rib, xd, Vector(0, 1, 0), zd, Vector(x_tab - 4.0, k * 10.0, z_tab + 14.0)))
    add_compound(E07, "E07_Nervios_Pisadera", "Nervios de la pisadera central", ribs, "bronze")
    cheeks = []
    for sg in (-1.0, 1.0):
        yc0 = sg * (gap / 2.0 + 6.0)
        cheeks.append(make_box(x_tab - 78.0, x_tab + 78.0, yc0 - 5.0, yc0 + 5.0, 214.0, 248.0))
    add_compound(E06, "E06_Soporte_Pisadera", "Soporte de la pisadera central · 2 placas 10 mm", cheeks, "frame")


# ============================================================================
# 5b. BRANDING / TECHNICAL LABELS
# ============================================================================
def _label_from_xy(part, name, label, text, size, thick, origin, xaxis, yaxis, color, tracking=1.2):
    try:
        txt = text_solid(text, size, thick, font=H.FONT_BOLD, tracking=tracking)
        xa = Vector(xaxis); ya = Vector(yaxis)
        za = xa.cross(ya)
        sh = local_to_world(txt, xa, ya, za, Vector(origin))
        add(part, name, label, sh, color)
        return sh
    except Exception as exc:
        print("label failed:", name, exc)
        return None


def build_branding():
    # ---- ladder outer faces: LR-60 wordmark + orange speed bar
    _label_from_xy(E08, "E08_Marca_Larguero_L", "Marca «LR-60» · larguero lado L", "LR-60", 64.0, 2.4,
                   rp(612.0, 25.0, -P["beam_y"] - P["beam_w"] / 2.0 - 0.6), U, -MV, "white", 1.5)
    barL = rounded_plate(16.0, 64.0, 2.4, r=5.0).translate(Vector(-8.0, 0.0, 0.0))
    # local x along U, local y along -MV, local z along -EY
    barL = local_to_world(barL, U, -MV, -U.cross(MV), rp(586.0, -7.0, -P["beam_y"] - P["beam_w"] / 2.0 - 0.6))
    add(E08, "E08_Barra_Acento_L", "Barra de acento naranja · larguero L", barL, "accent")
    _label_from_xy(E08, "E08_Marca_Larguero_R", "Marca «LR-60» · larguero lado R", "LR-60", 64.0, 2.4,
                   rp(838.0, 25.0, P["beam_y"] + P["beam_w"] / 2.0 + 0.6), -U, -MV, "white", 1.5)
    # simple accent plate on right beam: local x -> -U, y -> -MV, normal -> +EY
    barR = rounded_plate(16.0, 64.0, 2.4, r=5.0).translate(Vector(-8.0, 0.0, 0.0))
    xr, yr = -U, -MV
    zr = xr.cross(yr)
    barR = local_to_world(barR, xr, yr, zr, rp(864.0, -7.0, P["beam_y"] + P["beam_w"] / 2.0 + 0.6))
    add(E08, "E08_Barra_Acento_R", "Barra de acento naranja · larguero R", barR, "accent")

    # ---- base spine sides: LINEAR ROW · 250 kg
    y_ext_b = P["base_y"] + P["base_w"] / 2.0 + 0.6
    _label_from_xy(E08, "E08_Rotulo_Base_L", "Rotulación «LINEAR ROW · 250 kg» · viga base lateral L", "LINEAR ROW  ·  250 kg", 25.0, 1.8,
                   Vector(872.0, -y_ext_b, 148.0), Vector(1, 0, 0), Vector(0, 0, 1), "white", 1.2)
    _label_from_xy(E08, "E08_Rotulo_Base_R", "Rotulación «LINEAR ROW · 250 kg» · viga base lateral R", "LINEAR ROW  ·  250 kg", 25.0, 1.8,
                   Vector(1190.0, y_ext_b, 148.0), Vector(-1, 0, 0), Vector(0, 0, 1), "white", 1.2)

    # ---- triangular gusset small badge on both faces (lower solid chord)
    y_web = P["base_y"] + P["base_w"] / 2.0 + 6.7
    _label_from_xy(E08, "E08_Marca_Cartela_L", "Marca «LR-60» · cartela lateral L", "LR-60", 24.0, 1.8,
                   Vector(450.0, -y_web, 215.0), Vector(1, 0, 0), Vector(0, 0, 1), "white", 1.2)
    _label_from_xy(E08, "E08_Marca_Cartela_R", "Marca «LR-60» · cartela lateral R", "LR-60", 24.0, 1.8,
                   Vector(590.0, y_web, 215.0), Vector(-1, 0, 0), Vector(0, 0, 1), "white", 1.2)


# ============================================================================
# 6. CARRIAGE, HANDLES, WEIGHT HORN
# ============================================================================
def build_carriage():
    sc, hs = P["s_c_rest"], P["box_half_s"]
    m0, m1, hy = P["box_m0"], P["box_m1"], P["box_half_y"]
    # --- hollow aluminium monocoque shell (8 mm walls, 6061-T6)
    outer = Part.makeBox(2 * hs, m1 - m0, 2 * hy)
    outer.translate(Vector(sc - hs, m0, -hy))
    wall = 6.0
    inner = Part.makeBox(2 * hs - 2 * wall, (m1 - m0) - 2 * wall, 2 * hy - 2 * wall)
    inner.translate(Vector(sc - hs + wall, m0 + wall, -hy + wall))
    shell = outer.cut(inner)
    # lightening / assembly openings hidden behind face plates; round vertical edges after transform
    shell_w = rxf(shell)
    shell_w = fillet_edges(shell_w, 9.0, lambda e: abs(e.tangentAt(e.FirstParameter).z) > 0.95 and e.CenterOfMass.z > 100.0)  # vertical (lateral?) skip if fails
    # safer: fillet in rail-local before transform on edges along lateral Y (local z)
    shell_l = outer.cut(inner)
    try:
        led = [e for e in shell_l.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        shell_l = shell_l.makeFillet(9.0, led)
    except Exception as exc:
        print("carriage shell fillet skipped:", exc)
    # central opening in the upper end wall: lets the telescopic post enter the hollow shell when the pad
    # is set to its lowest position and the carriage reaches the top of the stroke
    hw_hole = P["carriage_hole"] / 2.0
    hole_tool = rounded_plate(2.0 * hw_hole, 2.0 * hw_hole, 16.0, r=10.0)
    # rounded_plate is centred in local XY (-> rail m, lateral) and extrudes +Z (-> rail s)
    hole_tool = hole_tool.transformGeometry(App.Matrix(0, 0, 1, sc + hs - 8.0, 1, 0, 0, 0.0, 0, 1, 0, 0.0, 0, 0, 0, 1))
    try:
        shell_l = shell_l.cut(hole_tool)
    except Exception as exc:
        print("carriage post opening cut failed:", exc)
    # clearance bores for the two guide shafts through both s-end walls (LM40UU seats at the retainer rings)
    bores = [make_cyl(Vector(sc - hs - 4.0, 0.0, ys), Vector(sc - hs + 12.0, 0.0, ys), P["shaft_r"] + 1.25, segs=48) for ys in (-P["shaft_y"], P["shaft_y"])]
    bores += [make_cyl(Vector(sc + hs - 12.0, 0.0, ys), Vector(sc + hs + 4.0, 0.0, ys), P["shaft_r"] + 1.25, segs=48) for ys in (-P["shaft_y"], P["shaft_y"])]
    try:
        shell_l = shell_l.cut(fuse_all(bores))
    except Exception as exc:
        print("carriage shaft bores failed:", exc)
    add(A21, "A21_Caja_Carrito", "Caja portaejes del carrito · aluminio 6061-T6 (6 mm) anodizado grafito", rxf(shell_l), "alu_graphite")

    # --- front face plate 8 mm
    face = rounded_plate(184.0, 310.0, 8.0, r=14.0)
    face_w = rail_plate_ui(face, sc, 0.0, m0 - 8.0, 8.0)
    add(A21, "A21_Placa_Frontal", "Placa frontal 184×310×8 · aluminio grafito", face_w, "alu_graphite_lt")
    # bolts on front plate
    fb = []
    for bs in (-74.0, 74.0):
        for by in (-136.0, -68.0, 68.0, 136.0):
            fb.append(make_button_bolt(rp(sc + bs, m0 - 8.0, by), -MV, 10.0, 5.0))
    for bs in (-30.0, 30.0):
        for by in (-136.0, 136.0):
            fb.append(make_button_bolt(rp(sc + bs, m0 - 8.0, by), -MV, 10.0, 5.0))
    add_compound(A21, "A21_Tornillos_Frontal", "Tornillos M10 placa frontal (×12)", fb, "black_oxide")

    # --- 3 dark rear windows (inset look) on +m face
    insets = []
    for k in (-1.0, 0.0, 1.0):
        ins = rounded_plate(150.0, 50.0, 4.0, r=10.0)
        ins_w = rail_plate_ui(ins, sc, k * 84.0, m1 - 1.0, 4.0)
        insets.append(ins_w)
    add_compound(A21, "A21_Ventanas_Traseras", "Paneles traseros del carrito (3 ventanas)", insets, "black_oxide")
    # bolts around rear face
    rb = []
    for bs in (-80.0, 80.0):
        for by in (-142.0, -52.0, 52.0, 142.0):
            rb.append(make_button_bolt(rp(sc + bs, m1 + 0.0, by), MV, 8.0, 4.0))
    add_compound(A21, "A21_Tornillos_Traseros", "Tornillos M8 tapa trasera", rb, "black_oxide")

    # --- bearing seal collars around shafts on bottom/top faces
    collars, sbolts = [], []
    for tag, ds, outdir in (("Inf", -hs, -U), ("Sup", hs, U)):
        for ys in (-P["shaft_y"], P["shaft_y"]):
            sp = sc + ds
            base_p = rp(sp - 6.0, 0.0, ys)
            collars.append(make_ring(base_p, U, 33.0, 20.3, 10.0))
            if ds < 0:   # small M4 screws only on the lower collars (top collars sit next to the bump stops)
                pface = rp(sp - 6.0, 0.0, ys)
                for ang in (0.0, 90.0, 180.0, 270.0):
                    a = math.radians(ang)
                    off = MV * (28.0 * math.cos(a)) + EY * (28.0 * math.sin(a))
                    sbolts.append(make_button_bolt(pface + off, outdir, 5.0, 2.6))
    add_compound(A21, "A21_Retenes_Eje", "Cojinetes / retenes de eje del carrito (×4)", collars, "alu_dark")
    add_compound(A21, "A21_Tornillos_Retenes", "Tornillos M4 retenes de eje (×16)", sbolts, "bolt")

    # --- lateral cover plates (5 mm) on ±Y faces
    for sy in (-1.0, 1.0):
        raw = rounded_plate(164.0, 86.0, 4.0, r=12.0)
        zpos = (hy + 1.0) if sy > 0 else (-hy - 5.0)
        raw.translate(Vector(sc, 0.0, zpos))
        add(A21, f"A21_Tapa_Lateral_{'R' if sy > 0 else 'L'}", f"Tapa lateral del carrito {'R' if sy > 0 else 'L'} · 4 mm", rxf(raw), "alu_dark")
        bs = []
        for ss in (-62.0, 62.0):
            for mm in (-24.0, 24.0):
                bs.append(make_button_bolt(rp(sc + ss, mm, sy * (hy + 7.0)), EY * sy, 6.0, 3.0))
        add_compound(A21, f"A21_Tornillos_Lat_{'R' if sy > 0 else 'L'}", "Tornillos M6 tapa lateral del carrito", bs, "black_oxide")
    # central badge plate on +Y side? small orange accent line on both sides
    accents = []
    for sy in (-1.0, 1.0):
        acc = rounded_plate(72.0, 9.0, 2.0, r=4.5)
        zpos = (hy + 7.0) if sy > 0 else (-hy - 9.0)
        acc.translate(Vector(sc, 27.0, zpos))
        accents.append(rxf(acc))
    add_compound(A21, "A21_Acentos_Naranja", "Línea de acento naranja · tapas del carrito", accents, "accent")


def _rings_along(p_start, axis, r_out, r_in, bands, band_len, gap_len, start_off=0.0):
    """Build hollow cylindrical bands along an axis (cycle of bands separated by grooves)."""
    axis = Vector(axis); axis.normalize()
    parts = []
    pos = start_off
    for k in range(bands):
        p0 = Vector(p_start) + axis * pos
        p1 = p0 + axis * band_len
        parts.append(make_ring(p0, axis, r_out, r_in, band_len))
        pos += band_len + gap_len
    return parts, pos


def build_handles():
    sc = P["s_c_rest"]
    hw, dw = P["handle_h"], P["handle_d"]
    m_front = P["box_m0"]

    H_SHIFT = -100.0   # handle coordinates were laid out for a carriage at s=320; the carriage box now rides at s=420

    def hp(h, d, y):
        return rp(sc + h + H_SHIFT, m_front - d, y)

    # ---------- curved support posts from front plate to the wide bar
    for side, sg in (("R", 1.0), ("L", -1.0)):
        pts = [hp(68.0, -4.0, sg * 116.0), hp(212.0, -4.0, sg * 116.0),
               hp(242.0, 36.0, sg * 124.0), hp(250.0, 92.0, sg * 142.0), hp(250.0, 122.0, sg * 154.0)]
        post = sweep_tube(pts, 55.0, tube_r=16.0)
        add(A22, f"A22_Poste_Soporte_{side}", f"Poste tubular de asas {side} · Ø32 negro", post, "frame")
        # flange pads where posts meet carriage front plate
        for hh in (86.0, 196.0):
            add(A22, f"A22_Brida_Poste_{side}_{int(hh)}", "Brida de anclaje de poste al carrito", make_ring(hp(hh, 5.0, sg * 116.0), -MV, 23.0, 15.5, 8.0), "black_oxide")

    # ---------- wide pronated bar, 1100 mm overall
    s_w = sc + hw
    m_w = m_front - dw
    # centre black tube (hollow) |y|<=350
    add(A22, "A22_Barra_Ancha_Alma", "Barra ancha · tubo central Ø32×4 negro (700 mm)", make_ring(rp(s_w, m_w, -350.0), EY, 16.0, 12.0, 700.0), "frame")
    for side, sg in (("R", 1.0), ("L", -1.0)):
        p_in = rp(s_w, m_w, sg * 350.0)
        bands, _ = _rings_along(p_in, EY * sg, 16.5, 14.0, bands=3, band_len=51.0, gap_len=4.0, start_off=0.0)
        add_compound(A22, f"A22_EMP_Ancha_{side}", f"Empuñadura ancha moleteada {side} · Ø33×161", bands, "stainless_kn")
        # end cap 535..550
        p_cap = rp(s_w, m_w, sg * 517.0)
        cap = make_cyl(p_cap, p_cap + EY * (sg * 33.0), 17.5)
        try:
            rim = [e for e in cap.Edges if (e.CenterOfMass - (p_cap + EY * (sg * 33.0))).Length < 1.0]
            cap = cap.makeChamfer(2.0, rim)
        except Exception:
            pass
        add(A22, f"A22_Tapon_Ancho_{side}", f"Tope de barra ancha {side} · Ø35", cap, "black_oxide")
        # black ring between centre tube and grip
        add(A22, f"A22_Anillo_Barra_{side}", f"Anillo separador barra ancha {side}", make_ring(rp(s_w, m_w, sg * 344.0), EY * sg, 17.6, 15.8, 12.0), "black_oxide")

    # ---------- outer U-arches (Ø30) + branch to neutral grip
    arch_pts = [
        (95.0, 10.0, 130.0),
        (285.0, 45.0, 136.0),
        (362.0, 95.0, 206.0),
        (332.0, 155.0, 284.0),
        (277.0, 185.0, 310.0),
    ]
    # mid grip geometry
    ang_m = math.radians(20.0)
    mid_c = (250.0, 185.0, 385.0)       # h, d, |y|
    mid_half = 80.0
    mid_inner = (mid_c[0] + mid_half * math.sin(ang_m), mid_c[1], mid_c[2] - mid_half * math.cos(ang_m))
    mid_outer = (mid_c[0] - mid_half * math.sin(ang_m), mid_c[1], mid_c[2] + mid_half * math.cos(ang_m))
    arch_pts[-1] = mid_inner
    vert_c = (205.0, 190.0, 245.0)
    vert_len = 135.0
    vert_top = vert_c[0] + vert_len / 2.0
    vert_bot = vert_c[0] - vert_len / 2.0

    for side, sg in (("R", 1.0), ("L", -1.0)):
        pts = [hp(h, d, sg * y) for (h, d, y) in arch_pts]
        arch = sweep_tube(pts, 52.0, tube_r=15.0)
        add(A22, f"A22_Arco_Asa_{side}", f"Arco tubular asa {side} · Ø30 negro", arch, "frame")
        # branch from arch to neutral grip
        br_pts = [hp(345.0, 126.0, sg * 245.0), hp(318.0, 158.0, sg * 245.0), hp(286.0, 186.0, sg * 245.0), hp(vert_top + 9.0, vert_c[1], sg * 245.0)]
        branch = sweep_tube(br_pts, 26.0, tube_r=14.0)
        add(A22, f"A22_Rama_Neutra_{side}", f"Rama de agarre neutro {side} · Ø28 negro", branch, "frame")

        # mid / semi-pronated grip (hollow sleeves, 3 bands)
        p_in = hp(*mid_inner[:2], sg * mid_inner[2])
        p_out = hp(*mid_outer[:2], sg * mid_outer[2])
        axis = p_out - p_in; axis.normalize()
        # black core tube
        add(A22, f"A22_Core_SemiProna_{side}", f"Alma empuñadura semi-pronada {side}", make_ring(p_in, axis, 15.5, 13.6, (p_out - p_in).Length), "frame")
        # bands over 6..112 mm of 160, then cap from 118..160? use total 160: grip bands 3x30.7, gaps 4; outer end cap 22
        g_start = p_in + axis * 4.0
        bands, _ = _rings_along(g_start, axis, 16.5, 14.0, bands=3, band_len=30.5, gap_len=4.0, start_off=0.0)
        add_compound(A22, f"A22_EMP_SemiProna_{side}", f"Empuñadura semi-pronada {side} · Ø33×150", bands, "stainless_kn")
        cap = make_cyl(p_out - axis * 24.0, p_out, 17.5)
        add(A22, f"A22_Tapon_SemiProna_{side}", f"Tope empuñadura semi-pronada {side}", cap, "black_oxide")

        # neutral vertical grip (axis +U)
        p0 = hp(vert_bot, vert_c[1], sg * vert_c[2])
        p1 = hp(vert_top, vert_c[1], sg * vert_c[2])
        axis = p1 - p0; axis.normalize()
        add(A22, f"A22_Core_Neutra_{side}", f"Alma empuñadura neutra {side}", make_ring(p0, axis, 15.5, 13.6, (p1 - p0).Length), "frame")
        bands, _ = _rings_along(p0 + axis * 4.0, axis, 16.5, 14.0, bands=3, band_len=30.0, gap_len=4.0, start_off=0.0)
        add_compound(A22, f"A22_EMP_Neutra_{side}", f"Empuñadura neutra {side} · Ø33×135", bands, "stainless_kn")
        # bottom cap (larger) and top transition ring
        cap = make_cyl(p0 - axis * 10.0, p0 + axis * 14.0, 17.5)
        add(A22, f"A22_Tapon_Neutra_{side}", f"Tope inferior empuñadura neutra {side}", cap, "black_oxide")

        # weld collars at arch junctions (visual)
        add(A22, f"A22_Anillo_Arco_{side}", f"Refuerzo de unión arco-empuñadura {side}", make_ring(p_in - axis * 2.0, axis, 18.0, 15.0, 10.0), "frame")

    # bolts fixing posts to front plate
    hb = []
    for sg in (-1.0, 1.0):
        for hh in (86.0, 196.0):
            hb.append(make_button_bolt(rp(sc + hh - 100.0, m_front - 8.0, sg * 116.0), -MV, 10.0, 5.0))
    add_compound(A22, "A22_Tornillos_Postes", "Tornillos M10 de fijación de postes", hb, "black_oxide")


def build_horn():
    sc = P["s_c_rest"]
    p0 = rp(sc, P["horn_m_root"], 0.0)
    ax = -MV
    # flange 160x160x14
    flange = rounded_plate(160.0, 160.0, 14.0, r=24.0)
    flange_w = rail_plate_ui(flange, sc, 0.0, P["box_m0"] - 8.0 - 14.0, 14.0)
    add(A23, "A23_Brida_Cuerno", "Brida de anclaje del cuerno · 160×160×14", flange_w, "alu_graphite_lt")
    fb = []
    for k in range(6):
        a = math.radians(60.0 * k + 30.0)
        fb.append(make_hex_bolt(rp(sc + 65.0 * math.cos(a), P["box_m0"] - 22.0, 65.0 * math.sin(a)), -MV, 10.0, 6.0))
    add_compound(A23, "A23_Tornillos_Brida", "Tornillos M10 brida de cuerno (×6)", fb, "black_oxide")
    # reinforcement boss (turned cone) from flange face
    boss = make_ring(p0 - ax * 2.0, ax, 41.0, 24.5, 26.0)
    add(A23, "A23_Cubo_Cuerno", "Cubo refuerzo del cuerno Ø82×26", boss, "alu_graphite_lt")
    # main hollow sleeve, OD 49.8, wall 5.0
    Lh = P["horn_len"]
    sleeve = make_ring(p0 + ax * 24.0, ax, P["horn_od"] / 2.0, P["horn_od"] / 2.0 - 5.0, Lh - 24.0 - 4.0)
    add(A23, "A23_Cuerno_OL", f"Cuerno de carga Ø49.8×{int(Lh-28)} hueco · cromado", sleeve, "chrome")
    # root rubber bumper ring (plates seat here)
    add(A23, "A23_Tope_Goma_Raiz", "Tope de goma raíz · Ø95×12 (92 Shore A)", make_ring(p0 + ax * 28.0, ax, 47.5, 25.2, 12.0), "pu_red")
    # outer quick-release collar (orange) at axial 326..356
    c0 = p0 + ax * 326.0
    collar = make_ring(c0, ax, 39.0, 25.2, 30.0)
    x, y, z = basis_from_z(ax)
    slot = local_to_world(Part.makeBox(12.0, 84.0, 36.0).translate(Vector(0.0, -42.0, -4.0)), x, y, z, c0)
    try:
        collar = collar.cut(slot)
    except Exception as exc:
        print("collar slot cut:", exc)
    add(A23, "A23_Collar_Retencion", "Collar de retención rápido · aluminio naranja", collar, "accent")
    # clamp bolt + quick lever
    side_y = EY
    bpos = c0 + ax * 15.0 + side_y * 40.0
    add(A23, "A23_Tornillo_Collar", "Tornillo de apriete M8 del collar", make_hex_bolt(bpos, side_y, 9.0, 6.0), "stainless")
    # compact orange anodised T-knob on the clamp screw (replaces a protruding lever)
    k0 = bpos + side_y * 8.0
    add(A23, "A23_Pomo_Collar", "Pomo de apriete rápido del collar · aluminio naranja", make_cyl(k0, k0 + side_y * 18.0, 9.5), "accent")
    add(A23, "A23_Arandela_Collar", "Arandela del pomo del collar", make_ring(k0, side_y, 14.0, 6.5, 3.0), "stainless")
    # end cap and safety pin
    add(A23, "A23_Tapon_Cuerno", "Remate / tapa del cuerno", make_cyl(p0 + ax * (Lh - 10.0), p0 + ax * Lh, 27.0), "black_oxide")
    pinp = p0 + ax * (Lh - 34.0)
    add(A23, "A23_Pin_Seguridad", "Pasador de seguridad Ø10 del cuerno", make_cyl(pinp - side_y * 32.0, pinp + side_y * 32.0, 5.5), "stainless")
    # depth marks every 51 mm
    marks = []
    for k in range(1, 6):
        pos = p0 + ax * (40.0 + k * 51.0 - 2.5)
        if 40.0 + k * 51.0 < 325.0:
            marks.append(make_ring(pos, ax, 25.2, 24.8, 2.0))
    add_compound(A23, "A23_Marcas_Discos", "Marcas de profundidad de discos (51 mm)", marks, "black_oxide")


def build_demo_plate():
    sc = P["s_c_rest"]
    p0 = rp(sc, P["horn_m_root"], 0.0)
    ax = -MV
    x, y, z = basis_from_z(ax, EY)
    z_in = 40.0 + 0.5       # inner face touching root bumper
    t = 51.0
    R = 225.0
    # revolved profile around axis (local x=radius, z=axial)
    def revolve_profile(pts):
        wp = [Vector(r, 0.0, zz) for r, zz in pts]
        face = Part.Face(Part.makePolygon(wp + [wp[0]]))
        return face.revolve(Vector(0, 0, 0), Vector(0, 0, 1), 360.0)
    body_prof = [(25.3, 0.0), (212.0, 0.0), (225.0, 9.0), (225.0, t - 9.0), (212.0, t), (25.3, t)]
    body = local_to_world(revolve_profile(body_prof), x, y, z, p0 + ax * z_in)
    add(A24, "A24_Disco_20kg_Goma", "Disco bumper 20 kg · Ø450×51 (caucho + acero)", body, "plate", mat_override="Disco bumper 20 kg (caucho + acero)")
    hub_prof = [(25.3, 0.0), (66.0, 0.0), (66.0, 4.0), (61.0, 8.0), (25.3, 8.0)]
    hub_a = local_to_world(revolve_profile(hub_prof), x, y, z, p0 + ax * (z_in - 0.5))
    hub_b = local_to_world(revolve_profile(hub_prof).mirror(Vector(0, 0, 0), Vector(0, 1, 0)), x, y, z, p0 + ax * (z_in + t + 0.5))
    add(A24, "A24_Nucleo_1", "Núcleo de acero inox disco 20 kg · cara interior", hub_a, "stainless")
    add(A24, "A24_Nucleo_2", "Núcleo de acero inox disco 20 kg · cara exterior", hub_b, "stainless")
    # weight marking: raised white arc label strip on outer face (readable, avoids hub/horn)
    try:
        for ang0, ang1, rr, txt in ((200.0, 250.0, 152.0, "20 KG"),):
            pass
    except Exception as exc:
        print("plate label skipped:", exc)

def _sweep_spline(points, tube_r, t0=None, t1=None):
    """Sweep a circular profile along an interpolating B-spline (smooth 3-D tube)."""
    crv = Part.BSplineCurve()
    if t0 is not None and t1 is not None:
        crv.interpolate(points, InitialTangent=t0, FinalTangent=t1)
    elif t0 is not None:
        crv.interpolate(points, InitialTangent=t0)
    else:
        crv.interpolate(points)
    wire = Part.Wire([crv.toShape()])
    start = crv.value(crv.FirstParameter); tan = crv.tangent(crv.FirstParameter)[0]
    prof = Part.Wire([Part.makeCircle(tube_r, start, tan)])
    ps = Part.BRepOffsetAPI.MakePipeShell(wire)
    ps.add(prof, False, False)
    ps.build()
    try:
        ps.makeSolid()
    except Exception:
        pass
    sh = ps.shape()
    if sh.Volume < 0:
        sh.reverse()
    return sh


# ============================================================================
# 7. CHEST PAD + MAST + CARRIER
# ============================================================================
def build_mast_and_pad():
    # =====================================================================================
    # FIXED HEIGHT LOCK (E09): mounted on the front face of the guide hub (does not move)
    # =====================================================================================
    s_pin = P["s_lock"]                    # rail-s of the locking pin (912)
    p_lock = rp(s_pin, 50.0, 0.0)          # centre of the lock on the hub front face (m=+50)
    add(E09, "E09_Carcasa_Perno", "Carcasa del pasador de altura · Ø42×26", make_cyl(p_lock, p_lock + MV * 26.0, 21.0), "alu_dark")
    add(E09, "E09_Brida_Perno", "Brida del pasador Ø58×8", make_cyl(p_lock, p_lock + MV * 8.0, 29.0), "black_oxide")
    add(E09, "E09_Perno_Altura", "Pasador de bloqueo Ø12,6 · acero inox", make_cyl(p_lock - MV * 24.0, p_lock + MV * 55.0, 6.3), "stainless")
    spr = []
    xt, yt, zt = basis_from_z(MV)
    for k in range(5):
        t = Part.makeTorus(10.5, 2.0, Vector(0, 0, 0))
        spr.append(local_to_world(t, xt, yt, zt, p_lock + MV * (29.0 + k * 5.5)))
    add_compound(E09, "E09_Muelle_Perno", "Muelle del pasador de altura", spr, "steel")
    knob0 = p_lock + MV * 54.0
    add(E09, "E09_Pomo_Altura", "Pomo tirador de altura · aluminio naranja Ø46×22", make_cyl(knob0, knob0 + MV * 22.0, 23.0), "accent")
    grooves = []
    for k in range(4):
        t = Part.makeTorus(23.1, 1.2, Vector(0, 0, 0))
        grooves.append(local_to_world(t, xt, yt, zt, knob0 + MV * (5.0 + k * 4.5)))
    add_compound(E09, "E09_Grip_Pomo", "Grip moleteado del pomo de altura", grooves, "accent")
    # position index marks (white inlays) on the hub front face, right of the lock: aligned-hole scale
    marks = []
    for k in (0, 1, 2, 3):
        st = s_pin - 16.0 + k * 8.0
        marks.append(rxf(make_box(st - 1.2, st + 1.2, 49.8, 50.5, 26.0, 38.0)))
    add_compound(E09, "E09_Marcas_Altura", "Escala de posiciones de altura en el nodo (4 marcas)", marks, "white")

    # =====================================================================================
    # MOVING TELESCOPIC POST (A31) 76×76×5 aluminium, 9 holes Ø12.8 along the rail normal
    # =====================================================================================
    s_crown_top = P["s_post_nom"]              # 1104: top of the crown block (= top of the yoke)
    crown_len = P["crown_len"]                 # 30
    crown_s0 = s_crown_top - crown_len         # 1074
    s_post_top = crown_s0                      # 1074: the crown block seats on the post top
    s_post_bot = s_post_top - P["post_len"]    # 840
    post_l = rhs_local_box(s_post_bot, s_post_top, -38.0, 38.0, -38.0, 38.0, wall=5.0)
    hole_tools = []
    for k in range(P["pad_slide_kmin"], P["pad_slide_kmax"] + 1):
        sh_ = s_pin - k * P["pad_slide_step"]  # 872 .. 1032
        hole_tools.append(make_cyl(Vector(sh_, -70.0, 0.0), Vector(sh_, 70.0, 0.0), 6.4))
    try:
        post_l = post_l.cut(fuse_all(hole_tools))
    except Exception as exc:
        print("post holes cut failed:", exc)
    add(A31, "A31_Poste_Interior", "Poste telescópico de altura · aluminio 6061 76×76×5 (9 posiciones Ø12,8)", rxf(post_l), "aluminum")
    # UHMW wear pads on the post faces (silent sliding inside the hub bore)
    pads = []
    for k in range(P["pad_slide_kmin"], P["pad_slide_kmax"] + 3):
        g = s_pin - k * P["pad_slide_step"] + 10.0      # centre of each gap between consecutive holes
        if g - 2.5 < s_post_bot + 4.0 or g + 2.5 > s_post_top - 4.0:
            continue
        pads.append(rxf(make_box(g - 2.5, g + 2.5, 38.0, 38.8, -15.0, 15.0)))
        pads.append(rxf(make_box(g - 2.5, g + 2.5, -38.8, -38.0, -15.0, 15.0)))
    add_compound(A31, "A31_Patines_Poste", "Patines de deslizamiento UHMW del poste (entre taladros)", pads, "uhmw")

    # =====================================================================================
    # LATERAL YOKE (A32): crown block + 2 curved arms + 2 lateral bars (no central bar!)
    # =====================================================================================
    Tp, Np = PAD_T, PAD_N
    def padp(t, y, n):
        return PAD_NOM + Tp * t + EY * y + Np * n
    Lp, th = P["pad_len"], P["pad_th"]
    wb, wt, rad = P["pad_w_bot"], P["pad_w_top"], P["pad_radius"]
    k_taper = (wb / 2.0 - wt / 2.0) / Lp      # half-width taper (30/330)
    w_mid = (wb + wt) / 4.0                    # pad half-width at t=0 (135 mm)
    n_mid, bar_depth, bar_thick = -61.0, 74.0, 10.0

    # lateral bar local frame: x along the pad side edge (tapered), y along PAD_N, z outward (thickness)
    xbar_r = (Tp - EY * k_taper); xbar_r.normalize()
    zbar_r = xbar_r.cross(Np); zbar_r.normalize()
    O_bar = padp(0.0, w_mid + 0.4, n_mid)

    def bar_point(xloc, nloc, thick):
        yloc = nloc - n_mid
        return O_bar + xbar_r * xloc + Np * yloc + zbar_r * thick

    def bar_plate(w_, h_, t_, cx, cn, thick0, r_=16.0):
        pl_ = rounded_plate(w_, h_, t_, r=r_)
        return local_to_world(pl_, xbar_r, Np, zbar_r, bar_point(cx, cn, thick0))

    def mirY(p):
        return Vector(p.x, -p.y, p.z)

    # ---- crown block on top of the post (behind / below the pad's lower-back corner)
    crown_l = rhs_local_box(crown_s0, s_crown_top, -44.0, 44.0, -58.0, 58.0, wall=0.0, fillet=5.0)
    add(A32, "A32_Bloque_Corona", "Bloque de corona del yugo · aluminio 6061-T6 grafito 116×88×30", rxf(crown_l), "alu_graphite")
    add_compound(A32, "A32_Tornillos_Corona", "Tornillos M8 de fijación de la corona al poste (×2)",
                 [make_button_bolt(rp(crown_s0 + 15.0, 44.0, sy * 30.0), MV, 8.0, 4.5) for sy in (-1.0, 1.0)], "black_oxide")

    # ---- lateral bars: 350×88×10 plates hugging each side of the cushion + backplate
    bar_shape = rounded_plate(340.0, bar_depth, bar_thick, r=24.0).translate(Vector(-5.0, 0.0, 0.0))
    pocket = rounded_plate(120.0, 34.0, 5.0, r=12.0).translate(Vector(30.0, -50.0 - n_mid, bar_thick - 4.0))
    try:
        bar_shape = bar_shape.cut(pocket)
    except Exception as exc:
        print("side bar pocket failed:", exc)
    bar_R = local_to_world(bar_shape, xbar_r, Np, zbar_r, O_bar)
    bar_L = bar_R.mirror(Vector(0.0, 0.0, 0.0), EY)
    add(A32, "A32_Barra_Lateral_R", "Barra lateral de unión respaldo-acolchado R · 340×74×10 con rebaje", bar_R, "graphite_lt")
    add(A32, "A32_Barra_Lateral_L", "Barra lateral de unión respaldo-acolchado L · 340×74×10 con rebaje", bar_L, "graphite_lt")

    # ---- mounting shoes on the outer face of each lateral bar (the arms plug into them)
    shoe_R = bar_plate(84.0, 46.0, 6.0, cx=-130.0, cn=-75.0, thick0=bar_thick, r_=16.0)
    shoe_L = shoe_R.mirror(Vector(0.0, 0.0, 0.0), EY)
    add(A32, "A32_Pata_Brazo_R", "Pata de anclaje del brazo R sobre barra lateral · 84×46×6", shoe_R, "graphite")
    add(A32, "A32_Pata_Brazo_L", "Pata de anclaje del brazo L sobre barra lateral · 84×46×6", shoe_L, "graphite")

    # ---- curved tubular arms: from the crown sides around the pad's lower corners to the shoes.
    #      Smooth B-spline sweep Ø30; the ends are coped by the shoe outer-face planes (mitered weld seat).
    E_R = bar_point(-152.0, -75.0, 16.4)        # centre of the tube footprint on the shoe outer face
    _dE = E_R - PAD_NOM
    _e = (-161.0, _dE.dot(Tp), _dE.dot(Np))     # (t, y, n) of E_R in pad-local axes
    # root: centre of the crown's lateral face (rail s = crown centre, m = 0)
    _pr = rp(crown_s0 + crown_len / 2.0, 0.0, 0.0) - PAD_NOM
    _t0, _n0 = _pr.dot(Tp), _pr.dot(Np)
    arm_ctrl_R = [padp(_t0, 58.0, _n0), padp(_t0 - 0.8, 80.0, _n0 - 1.5), padp(_t0 - 5.7, 102.0, _n0 + 1.5),
                  padp(-193.0, 129.0, -99.0), padp(-193.0, 160.0, -95.5), padp(-182.0, 186.0, -90.0),
                  padp(-163.0, 194.5, -85.0), padp(_e[1] + 4.4, 186.0, _e[2] - 0.5), padp(_e[1] + 12.9, 166.0, _e[2] - 1.0)]
    cope_R = local_to_world(make_box(-300.0, 300.0, -200.0, 200.0, -300.0, 0.0), xbar_r, Np, zbar_r, E_R)
    cope_L = cope_R.mirror(Vector(0.0, 0.0, 0.0), EY)
    arm_R = _sweep_spline(arm_ctrl_R, 15.0, t0=EY).cut(cope_R)
    arm_L = _sweep_spline([mirY(p) for p in arm_ctrl_R], 15.0, t0=-EY).cut(cope_L)
    add(A32, "A32_Brazo_Yugo_R", "Brazo lateral curvo del yugo R · tubo Ø30 (extremo ingleteado a la pata)", arm_R, "graphite")
    add(A32, "A32_Brazo_Yugo_L", "Brazo lateral curvo del yugo L · tubo Ø30 (extremo ingleteado a la pata)", arm_L, "graphite")

    # ---- bolts: 2 per shoe (M8 through shoe + bar into backplate) + 2 per bar (M8 into backplate)
    bolts_R = [make_button_bolt(bar_point(-118.0, -85.0, 16.4), zbar_r, 8.0, 4.5),
               make_button_bolt(bar_point(-102.0, -85.0, 16.4), zbar_r, 8.0, 4.5),
               make_button_bolt(bar_point(20.0, -86.0, bar_thick), zbar_r, 8.0, 4.5),
               make_button_bolt(bar_point(130.0, -86.0, bar_thick), zbar_r, 8.0, 4.5)]
    add_compound(A32, "A32_Tornillos_Lateral_R", "Tornillos M8 barra lateral R (pata ×2 + respaldo ×2)", bolts_R, "black_oxide")
    bolts_L = [sh.copy().mirror(Vector(0.0, 0.0, 0.0), EY) for sh in bolts_R]
    add_compound(A32, "A32_Tornillos_Lateral_L", "Tornillos M8 barra lateral L (pata ×2 + respaldo ×2)", bolts_L, "black_oxide")

    # =====================================================================================
    # PAD CUSHION + BACKPLATE (A33), local pad coordinates (t, y, n)
    # =====================================================================================
    def pad_prism(z0, z1, shrink=0.0, x_in=None):
        xb, xt = -Lp / 2.0, Lp / 2.0
        if x_in is not None:
            xb += x_in; xt -= x_in
        yb, yt = wb / 2.0 - shrink, wt / 2.0 - shrink
        pts = [Vector(xb, -yb, 0), Vector(xt, -yt, 0), Vector(xt, yt, 0), Vector(xb, yb, 0)]
        face = Part.Face(Part.makePolygon(pts + [pts[0]]))
        sol = face.extrude(Vector(0, 0, z1 - z0))
        sol.translate(Vector(0, 0, z0))
        return sol

    # foam + upholstery: n from -82 to 0 (front face at n=0)
    foam = pad_prism(-th + 8.0, 0.0)
    try:
        e_z = [e for e in foam.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        foam = foam.makeFillet(rad, e_z)
    except Exception as exc:
        print("pad vertical fillet failed:", exc)
    try:
        e_f = [e for e in foam.Edges if abs(e.BoundBox.ZMin) < 0.05 and abs(e.BoundBox.ZMax) < 0.05]
        foam = foam.makeFillet(14.0, e_f)
    except Exception as exc:
        print("pad front fillet failed:", exc)
    # sternum relief channel (front face, vertical centre)
    rw, rd = P["pad_relief_w"], P["pad_relief_d"]
    cutter = rounded_plate(272.0, rw, rd + 8.0, r=rw / 2.0 - 0.2).translate(Vector(0, 0, -rd))
    try:
        foam = foam.cut(cutter)
    except Exception as exc:
        print("pad channel cut failed:", exc)
    axes = (PAD_T, EY, PAD_N)
    add(A33, "A33_Espuma_Y_Piel", "Pala acolchada · espuma HR 55 + piel PU (canal esternal 42×12)", local_to_world(foam, *axes, PAD_NOM), "pad")
    inlay = rounded_plate(264.0, rw - 9.0, 2.0, r=rw / 2.0 - 4.7).translate(Vector(0, 0, -rd + 0.3))
    add(A33, "A33_Canal_Esternal", "Fondo del canal de descarga esternal", local_to_world(inlay, *axes, PAD_NOM), "pad_seam")

    # backplate: n from -90 to -82; full pad width at the sides (clamped by the two lateral bars)
    back = pad_prism(-th, -th + 8.0, shrink=0.0, x_in=4.0)
    try:
        e_z = [e for e in back.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        back = back.makeFillet(rad - 4.0, e_z)
    except Exception as exc:
        print("backplate fillet failed:", exc)
    add(A33, "A33_Respaldo_Pala", "Respaldo rígido de pala · aluminio 6061-T6 8 mm anodizado negro (mismo ancho que la pala)", local_to_world(back, *axes, PAD_NOM), "alu_dark")


# ============================================================================
# 8. SPREADSHEET / PARAMETERS / FINALISATION
# ============================================================================
def build_spreadsheet():
    sh = doc.addObject("Spreadsheet::Sheet", "Parametros")
    sh.Label = "00 · Parámetros y ajustes"
    rows = [
        ("Parámetro", "Valor", "Unidad", "Notas"),
        ("ENVOLVENTE OFICIAL L7YX", "", "", ""),
        ("Longitud total (mostrada)", P["overall_length"], "mm", "De punta de cuerno a borde de rampa"),
        ("Anchura total (asas)", P["overall_width"], "mm", "Barra pronada ancha, empuñaduras Ø33"),
        ("Altura total (mostrada)", P["overall_height"], "mm", "Parte superior de la pala, ajuste 0"),
        ("Anchura entre patas", P["frame_width"], "mm", "4 placas de anclaje, huella 550 mm"),
        ("Perfil principal", "100×50×3", "mm", "RHS S355, ladder + viga base"),
        ("Carga máxima nominal", 250, "kg", "Carga de discos + usuario (referencia L7YX)"),
        ("Peso oficial L7YX (referencia)", 88, "kg", "Referencia fabricante; el CAD supera este valor por ejes Ø40 y refuerzos"),
        ("CINEMÁTICA Y BIOMECÁNICA", "", "", ""),
        ("Ángulo del riel", P["rail_angle_deg"], "°", "Respecto a horizontal; 60° = perpendicular al torso de 30°"),
        ("Ángulo normal de pala", P["pad_angle_deg"], "°", "Respecto a +X; torso ≈ 41° sobre horizontal"),
        ("Carrera lineal", P["stroke"], "mm", "Guías Ø40, 4 cojinetes LM40UU"),
        ("Carrera del carro (actual)", "=Carro_Set_mm", "mm", "0..360 · editable en fila 20"),
        ("Altura de pala (actual)", "=Pala_Set_mm", "mm", "-120..+40 en pasos de 20 · editable en fila 21"),
        ("Posiciones de altura de pala", 9, "uds", "Pasador Ø12,6 en el nodo guía, paso 20 mm"),
        ("Estatura cubierta", "150–200", "cm", "Verificado por modelo antropométrico"),
        ("Factor de carga (sin 60°)", round(SA, 4), "—", "86.6% del peso de disco como resistencia"),
        ("AJUSTES RÁPIDOS (EDITABLES)", "", "", ""),
        ("Deslizamiento del carro", 0, "mm", "0 = reposo; 360 = fin de recorrido"),
        ("Deslizamiento de la pala", 0, "mm", "-120 (baja) … +40 (alta)"),
    ]
    for i, (a, b, c, d) in enumerate(rows, start=1):
        sh.set(f"A{i}", str(a))
        if isinstance(b, (int, float)):
            sh.set(f"B{i}", f"{b}")
        else:
            sh.set(f"B{i}", str(b))
        sh.set(f"C{i}", str(c))
        sh.set(f"D{i}", str(d))
    # aliases for editable cells and key parameters
    sh.setAlias("B14", "Carrera_Carro_mm")
    sh.setAlias("B15", "Altura_Pala_mm")
    sh.setAlias("B20", "Carro_Set_mm")
    sh.setAlias("B21", "Pala_Set_mm")
    sh.setAlias("B11", "Angulo_Riel_deg")
    try:
        for c in ("A", "B", "C", "D"):
            sh.setColumnWidth(c, 180)
        sh.setStyle("A1:D1", "bold", "add")
        for r in (2, 10, 19):
            sh.setStyle(f"A{r}:D{r}", "bold", "add")
    except Exception:
        pass
    try:
        doc.recompute()
    except Exception:
        pass
    # link placements through expressions (try/except; FreeCAD 1.x supports Part placement expressions)
    ok = True
    try:
        A20.setExpression("Placement.Base.x", "0.5 * 1 mm * Parametros.Carro_Set_mm")
        A20.setExpression("Placement.Base.z", "0.8660254 * 1 mm * Parametros.Carro_Set_mm")
        A30.setExpression("Placement.Base.x", "0.5 * 1 mm * Parametros.Pala_Set_mm")
        A30.setExpression("Placement.Base.z", "0.8660254 * 1 mm * Parametros.Pala_Set_mm")
        doc.recompute()
        print("expressions linked OK; A20 base:", A20.Placement.Base)
    except Exception as exc:
        print("expressions failed:", exc)
        ok = False
    return sh


def finalize():
    doc.recompute()
    for rec in REGISTRY:
        if rec["name"].startswith("A24"):
            rec["visible"] = False
    try:
        A24.ViewObject.Visibility = False
    except Exception:
        pass
    # remove objects with invalid/null shapes?
    total_mass = 0.0
    optional_mass = 0.0
    module_mass = {}
    for rec in REGISTRY:
        if rec["name"].startswith("A24"):
            optional_mass += rec["mass_kg"]
        else:
            total_mass += rec["mass_kg"]
            module_mass[rec["module"]] = module_mass.get(rec["module"], 0.0) + rec["mass_kg"]
    print(">> objects:", len(doc.Objects), "| machine mass: %.1f kg (+ demo plate %.2f kg)" % (total_mass, optional_mass), flush=True)
    bbs = [r["bbox"] for r in REGISTRY if not r["name"].startswith("A24") and r["bbox"][0] > -1e8]
    if bbs:
        ext = [min(b[0] for b in bbs), max(b[1] for b in bbs), min(b[2] for b in bbs), max(b[3] for b in bbs),
               min(b[4] for b in bbs), max(b[5] for b in bbs)]
        P["extents"] = dict(xmin=ext[0], xmax=ext[1], ymin=ext[2], ymax=ext[3], zmin=ext[4], zmax=ext[5],
                            length=ext[1] - ext[0], width=ext[3] - ext[2], height=ext[5] - ext[4])
        print(">> extents: L=%.1f W=%.1f H=%.1f | X[%.1f, %.1f] Y[%.1f, %.1f] Z[%.1f, %.1f]" % (
            ext[1] - ext[0], ext[3] - ext[2], ext[5] - ext[4], ext[0], ext[1], ext[2], ext[3], ext[4], ext[5]), flush=True)
    for k, v in sorted(module_mass.items()):
        print("   %-42s %6.2f kg" % (k, v), flush=True)
    P["machine_mass_kg"] = total_mass
    P["demo_plate_mass_kg"] = optional_mass
    P["module_mass_kg"] = module_mass
    moving_keys = ("A21 · Cuerpo del carrito", "A22 · Sistema de asas (3 pares)", "A23 · Cuerno de carga central")
    moving_mass = sum(module_mass.get(k, 0.0) for k in moving_keys)
    P["moving_mass_kg"] = moving_mass
    P["initial_resistance_kg_eq"] = moving_mass * SA
    # structural pre-checks (used in the report + spreadsheet)
    g = 9.81
    m_plates = 150.0
    normal_150 = (m_plates + moving_mass) * g * 0.5 / 4.0     # per bearing, static
    normal_250 = (250.0) * g * 0.5 / 4.0
    E = 210e3; I = math.pi * 40.0 ** 4 / 64.0; L_span = 846.0  # mm (support centres: lower crossbar s=50, top crossbeam s=896)
    F_shaft_150 = (m_plates + moving_mass) * g * 0.5 / 2.0        # N per shaft (normal component)
    F_shaft_250 = 250.0 * g * 0.5 / 2.0
    defl_150 = F_shaft_150 * L_span ** 3 / (48.0 * E * I)          # mm
    defl_250 = F_shaft_250 * L_span ** 3 / (48.0 * E * I)
    P["calc"] = dict(normal_per_bearing_150kg_N=normal_150, normal_per_bearing_250kg_N=normal_250,
                     shaft_defl_150kg_mm=defl_150, shaft_defl_250kg_mm=defl_250,
                     bearing_dyn_rating_N=2160.0, bearing_static_rating_N=4020.0,
                     bearing_dyn_SF_150kg_2p5g=2160.0 / (normal_150 * 2.5),
                     bearing_static_SF_150kg=4020.0 / normal_150,
                     bearing_dyn_SF_250kg_2p5g=2160.0 / (normal_250 * 2.5),
                     bearing_static_SF_250kg=4020.0 / normal_250)
    try:
        sh = doc.getObject("Parametros")
        sh.set("A22", "MASA Y RESULTADOS DE CÁLCULO")
        sh.set("B22", ""); sh.set("C22", ""); sh.set("D22", "")
        data = [
            (23, "Masa CAD calculada (sin disco demo)", round(total_mass, 1), "kg", "Modelo 3D; incluye ejes Ø40, placas de 5 mm y herrajes"),
            (24, "Masa del disco demo 20 kg", round(optional_mass, 2), "kg", "Elemento opcional A24 (oculto por defecto)"),
            (25, "Masa móvil (carrito + asas + cuerno)", round(moving_mass, 1), "kg", "Masa que desplaza a lo largo del riel"),
            (26, "Resistencia inicial equivalente", round(moving_mass * SA, 1), "kg-eq", "Masa móvil × sin 60° (sin fricción)"),
            (27, "Carga normal por cojinete @ 150 kg placas", round(normal_150, 0), "N", "LM40UU: C=2160 N, C0=4020 N"),
            (28, "Deflexión máx. eje @ 150 kg placas", round(defl_150, 2), "mm", "Eje Ø40, luz 950 mm, carga centrada"),
            (29, "FS dinámico cojinete @ 150 kg (2,5 g)", round(2160.0 / (normal_150 * 2.5), 1), "—", "Frente a C = 2160 N"),
            (30, "FS estático cojinete @ 250 kg", round(4020.0 / normal_250, 1), "—", "Frente a C0 = 4020 N"),
        ]
        for r, a, b, c, d in data:
            sh.set(f"A{r}", a); sh.set(f"B{r}", str(b)); sh.set(f"C{r}", c); sh.set(f"D{r}", d)
        for r in (22,):
            try: sh.setStyle(f"A{r}:D{r}", "bold", "add")
            except Exception: pass
        sh.set("B14", "=Carro_Set_mm")
        sh.set("B15", "=Pala_Set_mm")
        doc.recompute()
    except Exception as exc:
        print("spreadsheet results update failed:", exc)
    doc.saveAs(OUT_FCSTD)
    print(">> saved", OUT_FCSTD, flush=True)
    with open(OUT_JSON, "w") as fh:
        json.dump(dict(params=P, registry=REGISTRY, palette={k: list(v) for k, v in PALETTE.items()}), fh, indent=1, default=str)


def main():
    print(">> static frame", flush=True)
    build_ladder()
    build_shafts_and_springs()
    build_base_spine()
    build_platform_frame()
    build_footplates()
    print(">> carriage / handles / horn", flush=True)
    build_carriage()
    build_handles()
    build_horn()
    build_demo_plate()
    print(">> pad / mast", flush=True)
    build_mast_and_pad()
    print(">> branding", flush=True)
    build_branding()
    print(">> spreadsheet / finalize", flush=True)
    build_spreadsheet()
    finalize()


try:
    main()
except Exception:
    traceback.print_exc()
    raise
