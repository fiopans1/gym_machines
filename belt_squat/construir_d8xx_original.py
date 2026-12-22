# -*- coding: utf-8 -*-
"""
D8XX Belt Squat Machine — reconstruccion fiel al modelo original (Gym Factory)
=============================================================================
Generador parametrico para FreeCAD 26.3. Unidades: mm.
Ejes: X lateral (0 = centro), Y fondo (0 = extremo trasero, 1580 = usuario), Z altura.

Mecanismo de 4 barras:
  A = (62, 540)   pivote de la palanca en los postes traseros
  B = (668, 601)  articulacion mastil-palanca (oculta bajo el cubo portadiscos)
  D = (761, 137)  articulacion inferior del mastil con el balancin
  E = (900, 260)  pivote fijo del balancin en el soporte de la base
La pose guardada en el FCStd es la pose de catalogo (dtheta = 0).
"""
import math
from pathlib import Path

import FreeCAD as App
import Part
from FreeCAD import Vector, Placement, Rotation

try:
    import FreeCADGui as Gui
    GUI = True
except Exception:
    Gui = None
    GUI = False

ROOT = Path("/Users/fiopans1/gym_machines/belt_squat")
DOC_NAME = "D8XX_Belt_Squat_Original"
OUT_FCSTD = ROOT / "D8XX_Belt_Squat_Original.FCStd"

# ---------------------------------------------------------------------------
# Cotas maestras (mm) tomadas del plano tecnico D8XX 120x80x3
# ---------------------------------------------------------------------------
WIDTH, DEPTH, HEIGHT = 1210.0, 1580.0, 1175.0
FLOOR_PAD = 14.0
BASE_Z0, BASE_Z1 = 14.0, 134.0       # perfil base 120x80x3 sobre patas de goma de 14 mm
PLAT_Y0, PLAT_Y1 = 1020.0, 1580.0    # plataforma de 560 mm
PLAT_Z0, PLAT_Z1 = 134.0, 256.0      # cara superior acero inox
PLAT_TOP_PAD = 258.0                 # goma de 2 mm sobre chapa
PLAT_X_IN, PLAT_X_OUT = 75.0, 575.0  # plataforma derecha (500 mm); izquierda espejo
PLAT_BASE_OUT = 605.0                # zocalo exterior de plataforma -> ancho total 1210

# Pedestal trasero
UPRIGHT_X_IN, UPRIGHT_X_OUT = 82.0, 162.0
UPRIGHT_Y0, UPRIGHT_Y1 = 10.0, 130.0
UPRIGHT_TOP = 612.0
UPRIGHT_CAP_TOP = 620.0
A = Vector(0.0, 62.0, 540.0)                 # pivote palanca (y,z)
B0 = Vector(0.0, 668.0, 601.0)               # pin mastil-palanca
D0 = Vector(0.0, 761.0, 137.0)               # pin inferior mastil-balancin
E = Vector(0.0, 900.0, 260.0)                # pivote fijo balancin
THETA0 = math.atan2(B0.z - A.z, B0.y - A.y)  # 5.75 deg (pose de catalogo)
U_B = math.hypot(B0.y - A.y, B0.z - A.z)     # radio del pin B (609.06 mm)

# Palanca en horquilla: DOS brazos RHS 120x40x3 con el mastil (40 mm) entre ellos
LEVER_X = 40.0                                # semi-ancho exterior total de la horquilla
ARM_X_IN, ARM_X_OUT = 30.0, 70.0             # hueco central libre = 60 mm
ARM_W = ARM_X_OUT - ARM_X_IN                 # 40 mm por brazo
LEVER_H = 60.0
LEVER_U0, LEVER_U1 = -40.0, 940.0
HORN_U = 500.0                               # estacion del portadiscos (detras del pin B)
HORN_ROOT_X = 86.0
HORN_END_X = 560.0
HORN_R = 25.0
COMB_T = 8.0
HOOK_STARTS = [1012.0, 1072.0, 1132.0, 1192.0]   # 4 ganchos en G, paso 60 mm

# Mastil (coordenadas locales respecto a B0; planos YZ)
MAST_D = (D0.y - B0.y, D0.z - B0.z)          # (93, -464)
MAST_K = (-13.0, 159.0)                      # quiebro intermedio
MAST_T = (19.0, 570.1)                       # extremo superior (bbox Z max = 1175)
TBAR_LOCAL = (17.5, 555.0)                   # centro de la barra en T (global y=685.5, z=1156)
TBAR_HALF = 425.0

# ---------------------------------------------------------------------------
# Colores (acabado original: negro, inox, goma, mangos marfil)
# ---------------------------------------------------------------------------
COL = {
    "black": (0.035, 0.037, 0.041),
    "black_soft": (0.065, 0.068, 0.074),
    "graphite": (0.12, 0.13, 0.145),
    "steel": (0.90, 0.91, 0.93),
    "steel_bright": (0.96, 0.97, 0.98),
    "steel_dark": (0.34, 0.36, 0.39),
    "rubber": (0.050, 0.052, 0.056),
    "ivory": (0.95, 0.94, 0.91),
    "zinc": (0.66, 0.68, 0.71),
    "green": (0.16, 0.55, 0.25),
    "bronze": (0.62, 0.40, 0.16),
}
LINE_COL = (0.015, 0.015, 0.02)


# ---------------------------------------------------------------------------
# Helpers geometricos
# ---------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def cyl(r, h, base, axis=(0, 0, 1)):
    return Part.makeCylinder(r, h, Vector(*base), Vector(*axis))


def cyl_x(r, x0, x1, y, z):
    return cyl(r, x1 - x0, (x0, y, z), (1, 0, 0))


def ring_x(ro, ri, x0, x1, y, z):
    return cyl_x(ro, x0, x1, y, z).cut(cyl_x(ri, x0 - 1, x1 + 1, y, z))


def prism_yz(points, x0, thick):
    pts = [Vector(x0, y, z) for (y, z) in points]
    pts.append(pts[0])
    face = Part.Face(Part.makePolygon(pts))
    return face.extrude(Vector(thick, 0, 0))


def hex_prism_x(af, x0, thick, y, z):
    r = af / math.sqrt(3.0)
    pts = [(y + r * math.cos(math.radians(30 + 60 * k)), z + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    return prism_yz(pts, x0, thick)


def fuse_all(shapes, clean=True):
    shapes = [s for s in shapes if s is not None]
    base = shapes[0] if len(shapes) == 1 else shapes[0].multiFuse(shapes[1:])
    if clean:
        try:
            base = base.removeSplitter()
        except Exception:
            pass
    return base


def compound(shapes):
    return Part.makeCompound(shapes)


def oriented_box(p1, p2, sx, sz, up_hint=(1, 0, 0), extend=0.0):
    """Caja de seccion sx (perpendicular en el plano YZ) x sz (a lo largo de X),
    desde p1 hasta p2. Para piezas en el plano YZ (mastil, balancin, cartelas)."""
    p1 = Vector(*p1) if not isinstance(p1, Vector) else p1
    p2 = Vector(*p2) if not isinstance(p2, Vector) else p2
    d = p2 - p1
    L = d.Length + 2 * extend
    ydir = d.normalize()
    if ydir.Length < 1e-9:
        raise ValueError("zero length")
    hint = Vector(*up_hint)
    xdir = ydir.cross(hint)
    if xdir.Length < 1e-6:
        xdir = Vector(0, 1, 0)
    xdir.normalize()
    zdir = xdir.cross(ydir)
    zdir.normalize()
    shape = Part.makeBox(sx, L, sz, Vector(-sx / 2.0, -extend, -sz / 2.0))
    m = App.Matrix()
    m.A11, m.A12, m.A13, m.A14 = xdir.x, ydir.x, zdir.x, p1.x
    m.A21, m.A22, m.A23, m.A24 = xdir.y, ydir.y, zdir.y, p1.y
    m.A31, m.A32, m.A33, m.A34 = xdir.z, ydir.z, zdir.z, p1.z
    m.A41, m.A42, m.A43, m.A44 = 0, 0, 0, 1
    shape.transformShape(m, True)
    return shape


def pie_slice(r, y_center, z_center, x0, x1, axis_keep="+x"):
    """Semiesfera para tapones redondeados de manguito (eje X)."""
    sh = Part.makeSphere(r, Vector(0, y_center, z_center))
    if axis_keep == "+x":
        cut = box(-1000, 0, y_center - r - 10, y_center + r + 10, z_center - r - 10, z_center + r + 10)
        sh = sh.cut(cut)
        sh.translate(Vector(x0, 0, 0))
    else:
        cut = box(0, 1000, y_center - r - 10, y_center + r + 10, z_center - r - 10, z_center + r + 10)
        sh = sh.cut(cut)
        sh.translate(Vector(x1, 0, 0))
    return sh


# ---------------------------------------------------------------------------
# Documento
# ---------------------------------------------------------------------------
for d in list(App.listDocuments().keys()):
    if d == DOC_NAME:
        App.closeDocument(d)

doc = App.newDocument(DOC_NAME)
doc.Label = "D8XX Belt Squat Machine | Reconstrucción fiel"
doc.Comment = "D8XX Belt Squat original (Gym Factory). 1210 x 1580 x 1175 mm. Mecanismo de 4 barras con mastil central en T y 4 ganchos en G."

groups = {}
for key, label in [
    ("estructura", "01_Estructura_Base_y_Pedestal"),
    ("plataformas", "02_Plataformas_Gemelas"),
    ("palanca", "03_Palanca_Portadiscos_y_Peine"),
    ("mastil", "04_Mastil_Central_y_Asidero_T"),
    ("balancin", "05_Balancin_Inferior"),
]:
    g = doc.addObject("App::Part", key)
    g.Label = label
    groups[key] = g


def add_part(group_key, name, label, shape, color, line=LINE_COL, transparency=0):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    groups[group_key].addObject(obj)
    if GUI and getattr(obj, "ViewObject", None) is not None:
        vo = obj.ViewObject
        vo.ShapeColor = color
        vo.LineColor = line
        vo.LineWidth = 1.0
        vo.Transparency = transparency
        try:
            vo.DisplayMode = "Flat Lines"
            vo.Deviation = 0.12
            vo.AngularDeflection = 10.0
        except Exception:
            pass
    return obj


# ===========================================================================
# 01. ESTRUCTURA: patas, viga central, postes traseros, pivote, soporte D/E
# ===========================================================================
# Patas traseras transversales (2 perfiles RHS 120x70x3, de x=0 a +/-350)
for sign, tag, lab in ((1, "Der", "derecha"), (-1, "Izq", "izquierda")):
    x0, x1 = (0.0, 350.0) if sign > 0 else (-350.0, 0.0)
    add_part("estructura", f"Base_Pata_Trasera_{tag}", f"Base - Pata trasera {lab} RHS 120x70x3 (L=350)",
             box(x0, x1, 0.0, 70.0, BASE_Z0, BASE_Z1), COL["black"])

# Patas de goma bajo las patas traseras (4)
pads = []
for sx in (-285, -85, 85, 285):
    pads.append(box(sx - 40, sx + 40, 4, 66, 0.0, FLOOR_PAD))
add_part("estructura", "Base_Apoyos_Traseros", "Base - Apoyos de goma traseros (4 uds, 80x62x14)", compound(pads), COL["rubber"])

# Viga central RHS 120x80x3 (de y=40 a y=1020)
add_part("estructura", "Base_Viga_Central", "Base - Viga central RHS 120x80x3 (L=980)",
         box(-40, 40, 40.0, 1020.0, BASE_Z0, BASE_Z1), COL["black"])

# Travesano frontal entre plataformas (bajo el borde de ataque)
add_part("estructura", "Base_Travesano_Plataformas", "Base - Travesano de union de plataformas RHS 120x80x3",
         box(-540, 540, 1020.0, 1095.0, BASE_Z0, BASE_Z1), COL["black"])
# Dos pernos visibles en la ranura central (como en la foto)
for i, (bx, by) in enumerate([(-34, 1058), (34, 1058)], start=1):
    bg = cyl(8.0, 5.0, (bx, by, BASE_Z1), (0, 0, 1))
    add_part("estructura", f"Base_Perno_Union_{i}", f"Base - Perno hexagonal de union #{i}", bg, COL["zinc"])

# Postes traseros RHS 120x80x3 (x=+/-82..162, y=10..130, z=134..612)
for sign, tag, lab in ((1, "Der", "derecho"), (-1, "Izq", "izquierdo")):
    x0, x1 = (UPRIGHT_X_IN, UPRIGHT_X_OUT) if sign > 0 else (-UPRIGHT_X_OUT, -UPRIGHT_X_IN)
    add_part("estructura", f"Pedestal_Poste_{tag}", f"Pedestal - Poste trasero {lab} RHS 120x80x3 (H=478)",
             box(x0, x1, UPRIGHT_Y0, UPRIGHT_Y1, BASE_Z1, UPRIGHT_TOP), COL["black"])
    # Tapa superior con dos pernos
    c0, c1 = (UPRIGHT_X_IN - 8, UPRIGHT_X_OUT + 8) if sign > 0 else (-UPRIGHT_X_OUT - 8, -UPRIGHT_X_IN + 8)
    add_part("estructura", f"Pedestal_Tapa_{tag}", f"Pedestal - Tapa superior {lab} (8 mm)",
             box(c0, c1, 4.0, 136.0, UPRIGHT_TOP, UPRIGHT_CAP_TOP), COL["graphite"])
    for j, by in enumerate((38.0, 96.0), start=1):
        hx = (UPRIGHT_X_OUT + 8.0) if sign > 0 else (-UPRIGHT_X_OUT - 8.0)
        add_part("estructura", f"Pedestal_Tapa_Perno_{tag}_{j}", f"Pedestal - Perno tapa {lab} #{j}",
                 cyl(7.5, 6.0, (hx if sign > 0 else hx - 6.0, by, UPRIGHT_CAP_TOP), (1, 0, 0)), COL["zinc"])

# Placas de anclaje exteriores 12 mm con 4 pernos y eje pivote
for sign, tag, lab in ((1, "Der", "derecha"), (-1, "Izq", "izquierda")):
    x0 = UPRIGHT_X_OUT if sign > 0 else -(UPRIGHT_X_OUT + 12.0)
    plate = box(x0, x0 + 12.0, 2.0, 122.0, 478.0, 602.0)
    plate = plate.cut(cyl_x(17.0, x0 - 1, x0 + 13.0, A.y, A.z))
    add_part("estructura", f"Pedestal_Placa_Anclaje_{tag}", f"Pedestal - Placa de anclaje {lab} 12 mm (124x124)",
             plate, COL["black_soft"])
    # 4 pernos de placa (cabezas hexagonales hacia fuera)
    for j, (by, bz) in enumerate([(28, 574), (96, 574), (28, 506), (96, 506)], start=1):
        hxp = (UPRIGHT_X_OUT + 12.0) if sign > 0 else -(UPRIGHT_X_OUT + 22.0)
        sh = hex_prism_x(17, hxp, 10.0, by, bz)
        add_part("estructura", f"Pedestal_Perno_Placa_{tag}_{j}", f"Pedestal - Perno M10 placa {lab} #{j}", sh, COL["zinc"])
    # Pivote: arandela y tapa embellecedora
    wx0 = (UPRIGHT_X_OUT + 12.0) if sign > 0 else -(UPRIGHT_X_OUT + 18.0)
    add_part("estructura", f"Pedestal_Arandela_Pivote_{tag}", f"Pedestal - Arandela pivote {lab}",
             ring_x(28, 15.2, wx0, wx0 + 6.0, A.y, A.z), COL["steel_dark"])
    cap0 = (UPRIGHT_X_OUT + 18.0) if sign > 0 else -(UPRIGHT_X_OUT + 28.0)
    add_part("estructura", f"Pedestal_Tapa_Pivote_{tag}", f"Pedestal - Tapa pivote {lab} Ø44",
             cyl_x(22, cap0, cap0 + 10.0, A.y, A.z), COL["graphite"])

# Eje pivote Ø30 (atraviesa postes, cubos de los dos brazos y horquilla)
add_part("estructura", "Pedestal_Eje_Pivote", "Pedestal - Eje pivote Ø30 inox (L=400)",
         cyl_x(15.0, -200.0, 200.0, A.y, A.z), COL["steel_bright"])

# Cartelas diagonales de refuerzo (2 barras planas de 58x8)
for sign, tag, lab in ((1, "Der", "derecha"), (-1, "Izq", "izquierda")):
    p1 = Vector(sign * 100.0, 128.0, 352.0)
    p2 = Vector(sign * 28.0, 432.0, 140.0)
    add_part("estructura", f"Pedestal_Cartela_{tag}", f"Pedestal - Cartela diagonal {lab} (58x8)",
             oriented_box(p1, p2, 58.0, 8.0, up_hint=(1, 0, 0)), COL["black_soft"])

# Soporte inferior del balancin (pivote fijo E sobre la viga central)
add_part("estructura", "Soporte_Base_Placa", "Soporte balancin - Placa base 116x105x12",
         box(-58, 58, 842.0, 952.0, BASE_Z1, BASE_Z1 + 12.0), COL["black_soft"])
for sign, tag, lab in ((1, "Der", "derecha"), (-1, "Izq", "izquierda")):
    x0 = 34.0 if sign > 0 else -46.0
    body = prism_yz([(846, BASE_Z1), (948, BASE_Z1), (948, E.z), (846, E.z)], x0, 12.0)
    top = cyl_x(46, x0, x0 + 12.0, E.y, E.z)
    ear = fuse_all([body, top]).cut(cyl_x(10.5, x0 - 1, x0 + 13.0, E.y, E.z))
    add_part("estructura", f"Soporte_Oreja_{tag}", f"Soporte balancin - Oreja {lab} 12 mm (Ø21)",
             ear, COL["black_soft"])
# Perno de fijacion de la placa base del soporte
add_part("estructura", "Soporte_Perno_Fijacion", "Soporte balancin - Perno de fijacion M10",
         hex_prism_x(17, -50, 8.0, 862.0, BASE_Z1 + 12.0), COL["zinc"])

# ===========================================================================
# 02. PLATAFORMAS GEMELAS (500 x 560, cota 256, 3x5 bandas de goma)
#     Caja superior de 116 mm sobre 4 patas, con hueco abierto debajo (como la foto)
# ===========================================================================
PAD_COLS, PAD_ROWS = 3, 5
pad_w = 132.0
pad_l = 80.0
pad_gap_x = 17.0
pad_gap_y = 22.0
pad_margin_x = (PLAT_X_OUT - PLAT_X_IN - (PAD_COLS * pad_w + (PAD_COLS - 1) * pad_gap_x)) / 2.0
pad_margin_y = (PLAT_Y1 - PLAT_Y0 - (PAD_ROWS * pad_l + (PAD_ROWS - 1) * pad_gap_y)) / 2.0
PLAT_BOX_Z0 = 150.0   # cara inferior de la caja superior (hueco de 56 mm sobre el zocalo)
PLAT_BOX_Z1 = PLAT_Z1 - 3.0
PLAT_BASE_Z0 = FLOOR_PAD
PLAT_BASE_Z1 = FLOOR_PAD + 80.0   # zocalo perimetral RHS 80x50x3 -> z=94

for sign, tag, lab in ((1, "Der", "derecha"), (-1, "Izq", "izquierda")):
    if sign > 0:
        xa, xb = PLAT_X_IN, PLAT_X_OUT
        bxa, bxb = PLAT_X_IN, PLAT_BASE_OUT
        leg_outer = (505.0, 575.0)
        leg_inner = (75.0, 145.0)
    else:
        xa, xb = -PLAT_X_OUT, -PLAT_X_IN
        bxa, bxb = -PLAT_BASE_OUT, -PLAT_X_IN
        leg_outer = (-575.0, -505.0)
        leg_inner = (-145.0, -75.0)

    # --- Zocalo perimetral inferior RHS 80x50x3 (z=14..94, huella 530x560) con ventana en larguero exterior
    rail = 50.0
    if sign > 0:
        outer = box(bxb - rail, bxb, PLAT_Y0, PLAT_Y1, PLAT_BASE_Z0, PLAT_BASE_Z1)
    else:
        outer = box(bxa, bxa + rail, PLAT_Y0, PLAT_Y1, PLAT_BASE_Z0, PLAT_BASE_Z1)
    inner = box(bxa, bxa + rail, PLAT_Y0, PLAT_Y1, PLAT_BASE_Z0, PLAT_BASE_Z1) if sign > 0 else box(bxb - rail, bxb, PLAT_Y0, PLAT_Y1, PLAT_BASE_Z0, PLAT_BASE_Z1)
    front = box(bxa, bxb, PLAT_Y0, PLAT_Y0 + rail, PLAT_BASE_Z0, PLAT_BASE_Z1)
    rear = box(bxa, bxb, PLAT_Y1 - rail, PLAT_Y1, PLAT_BASE_Z0, PLAT_BASE_Z1)
    base_frame = fuse_all([outer, inner, front, rear])
    base_frame = base_frame.cut(box(bxa - 10, bxb + 10, 1185.0, 1415.0, 38.0, 74.0))
    add_part("plataformas", f"Plataforma_{tag}_Zocalo", f"Plataforma {lab} - Zocalo perimetral RHS 80x50x3 (z=14..94)",
             base_frame, COL["black"])

    # --- Caja superior: marco perimetral de 45 mm x 83 mm de alto, z=170..253
    wall = 45.0
    box_frame = fuse_all([
        box(xa, xb, PLAT_Y0, PLAT_Y0 + wall, PLAT_BOX_Z0, PLAT_BOX_Z1),
        box(xa, xb, PLAT_Y1 - wall, PLAT_Y1, PLAT_BOX_Z0, PLAT_BOX_Z1),
        box(xa, xa + wall, PLAT_Y0 + wall, PLAT_Y1 - wall, PLAT_BOX_Z0, PLAT_BOX_Z1),
        box(xb - wall, xb, PLAT_Y0 + wall, PLAT_Y1 - wall, PLAT_BOX_Z0, PLAT_BOX_Z1),
        box((xa + xb) / 2.0 - 20.0, (xa + xb) / 2.0 + 20.0, PLAT_Y0 + wall, PLAT_Y1 - wall, PLAT_BOX_Z0, PLAT_BOX_Z1),
    ])
    add_part("plataformas", f"Plataforma_{tag}_Caja", f"Plataforma {lab} - Caja superior 500x560x100 (marco 45 mm + nervio)",
             box_frame, COL["black"])

    # --- 4 patas (56 mm de alto) entre el zocalo y la caja superior
    legs = []
    for (lx0, lx1) in (leg_inner, leg_outer):
        legs.append(box(lx0, lx1, PLAT_Y0 + 5.0, PLAT_Y0 + 65.0, PLAT_BASE_Z1, PLAT_BOX_Z0))
        legs.append(box(lx0, lx1, PLAT_Y1 - 85.0, PLAT_Y1 - 5.0, PLAT_BASE_Z1, PLAT_BOX_Z0))
    add_part("plataformas", f"Plataforma_{tag}_Patas", f"Plataforma {lab} - 4 patas (70 mm, z=94..150)",
             fuse_all(legs), COL["black"])

    # Patas de goma bajo el zocalo (4 por plataforma)
    pads_feet = []
    for (lx0, lx1) in (leg_inner, leg_outer):
        for (ly0, ly1) in ((PLAT_Y0 + 8.0, PLAT_Y0 + 68.0), (PLAT_Y1 - 88.0, PLAT_Y1 - 8.0)):
            pads_feet.append(box(lx0 + 4.0, lx1 - 4.0, ly0, ly1, 0.0, FLOOR_PAD))
    add_part("plataformas", f"Plataforma_{tag}_Apoyos_Goma", f"Plataforma {lab} - Apoyos de goma (4 uds, 14 mm)",
             compound(pads_feet), COL["rubber"])

    # --- Tapa inox 3 mm (z=253..256)
    add_part("plataformas", f"Plataforma_{tag}_Tapa_Inox", f"Plataforma {lab} - Tapa inox AISI 304 3 mm (500x560)",
             box(xa, xb, PLAT_Y0, PLAT_Y1, PLAT_Z1 - 3.0, PLAT_Z1), COL["steel"])

    # --- 15 bandas de goma (3 columnas x 5 filas, 2 mm)
    pads = []
    for c in range(PAD_COLS):
        px0 = xa + pad_margin_x + c * (pad_w + pad_gap_x)
        for r in range(PAD_ROWS):
            py0 = PLAT_Y0 + pad_margin_y + r * (pad_l + pad_gap_y)
            pads.append(box(px0, px0 + pad_w, py0, py0 + pad_l, PLAT_Z1, PLAT_TOP_PAD))
    add_part("plataformas", f"Plataforma_{tag}_Bandas_Goma", f"Plataforma {lab} - 15 bandas de goma 132x80x2 (3x5)",
             compound(pads), COL["rubber"])

    # --- Tornillos de la tapa (pequeñas cabezas inox, 16 uds, en los bordes y cruces de la retícula)
    riv = []
    gap_x1 = xa + pad_margin_x + pad_w + pad_gap_x / 2.0
    gap_x2 = xa + pad_margin_x + 2 * pad_w + pad_gap_x + pad_gap_x / 2.0
    gap_ys = [PLAT_Y0 + pad_margin_y + pad_l + pad_gap_y / 2.0 + k * (pad_l + pad_gap_y) for k in range(PAD_ROWS - 1)]
    for yy in (PLAT_Y0 + 20.0, PLAT_Y1 - 20.0):
        for xx in (xa + 20.0, gap_x1, gap_x2, xb - 20.0):
            riv.append(cyl(5.0, 1.2, (xx, yy, PLAT_Z1), (0, 0, 1)))
    for xx in (xa + 20.0, xb - 20.0):
        for yy in gap_ys:
            riv.append(cyl(5.0, 1.2, (xx, yy, PLAT_Z1), (0, 0, 1)))
    add_part("plataformas", f"Plataforma_{tag}_Remaches", f"Plataforma {lab} - Tornillos de tapa inox (16 uds)",
             compound(riv), COL["steel_dark"])

# ===========================================================================
# 03. PALANCA EN HORQUILLA (locales: origen A; +u a lo largo de los brazos, +v arriba)
#     Dos brazos RHS 120x40x3 (x=+/-30..70) con el mastil (40 mm) pasando por el hueco central
# ===========================================================================
arm_r = box(ARM_X_IN, ARM_X_OUT, LEVER_U0, 860.0, -LEVER_H, LEVER_H)
arm_l = box(-ARM_X_OUT, -ARM_X_IN, LEVER_U0, 860.0, -LEVER_H, LEVER_H)
# Travesano trasero que arriostra ambos brazos por detras del pivote A
rear_tie = box(-ARM_X_OUT, ARM_X_OUT, LEVER_U0, LEVER_U0 + 22.0, -LEVER_H, LEVER_H)
# Yugo de punta: bloque central (entre brazos) + puentes superior/inferior + placas laterales
center_block = box(-ARM_X_IN, ARM_X_IN, 860.0, LEVER_U1, -LEVER_H, LEVER_H)
bridge_top = box(-ARM_X_OUT, ARM_X_OUT, 860.0, LEVER_U1, LEVER_H - 8.0, LEVER_H)
bridge_bot = box(-ARM_X_OUT, ARM_X_OUT, 860.0, LEVER_U1, -LEVER_H, -LEVER_H + 8.0)
cheek_r = box(ARM_X_OUT, ARM_X_OUT + 8.0, 852.0, LEVER_U1, -LEVER_H, LEVER_H)
cheek_l = box(-ARM_X_OUT - 8.0, -ARM_X_OUT, 852.0, LEVER_U1, -LEVER_H, LEVER_H)
# Cubos de pivote A (caras exteriores de los brazos, x=70..78) y refuerzos del pin B (x=70..79)
pivot_bosses = [ring_x(42.0, 15.3, ARM_X_OUT, ARM_X_OUT + 8.0, 0, 0),
                ring_x(42.0, 15.3, -ARM_X_OUT - 8.0, -ARM_X_OUT, 0, 0)]
pinb_bosses = [ring_x(35.0, 10.6, ARM_X_OUT, ARM_X_OUT + 9.0, U_B, 0),
               ring_x(35.0, 10.6, -ARM_X_OUT - 9.0, -ARM_X_OUT, U_B, 0)]
arms = fuse_all([arm_r, arm_l, rear_tie, center_block, bridge_top, bridge_bot, cheek_r, cheek_l] + pivot_bosses + pinb_bosses)
# Ranura central para la placa del peine, taladro de pivote A y taladro del pin B
arms = arms.cut(box(-COMB_T / 2 - 0.5, COMB_T / 2 + 0.5, 890.0, LEVER_U1 + 1.0, -66.0, 50.0))
arms = arms.cut(cyl_x(15.3, -90.0, 90.0, 0, 0))
arms = arms.cut(cyl_x(10.4, -90.0, 90.0, U_B, 0))
for vv in (-28.0, 28.0):
    arms = arms.cut(cyl_x(5.6, -45.0, 45.0, 910.0, vv))
add_part("palanca", "Palanca_Horquilla", "Palanca - Horquilla de 2 brazos RHS 120x40x3 + yugo de punta (hueco central 60)",
         arms, COL["black"])

# Arandelas de empuje (bronce) del pin B entre el mastil y la cara interior de cada brazo
add_part("palanca", "Palanca_Arandelas_Pin_B", "Palanca - Arandelas de bronce del pin B (x2, 10 mm)",
         fuse_all([ring_x(18.0, 10.6, ARM_X_IN, ARM_X_IN + 10.0, U_B, 0),
                   ring_x(18.0, 10.6, -ARM_X_IN - 10.0, -ARM_X_IN, U_B, 0)]), COL["bronze"])

# Placa de ganchos inox 8 mm con 4 ganchos en G (alojada en el bloque central del yugo)
comb = prism_yz([(890, -50), (940, -70), (1248, -70), (1278, -41), (1278, 6), (1000, 6), (1000, 46), (890, 46)],
                -COMB_T / 2, COMB_T)
hook_shapes = []
for a in HOOK_STARTS:
    hook_shapes.append(box(-COMB_T / 2, COMB_T / 2, a, a + 13, 6, 52))           # vástago
    hook_shapes.append(box(-COMB_T / 2, COMB_T / 2, a + 13, a + 49, 33, 52))     # brazo superior
    hook_shapes.append(box(-COMB_T / 2, COMB_T / 2, a + 36, a + 49, 20, 52))     # labio retenedor
comb = fuse_all([comb] + hook_shapes)
for vv in (-28.0, 28.0):
    comb = comb.cut(cyl_x(5.6, -10.0, 10.0, 910.0, vv))
add_part("palanca", "Palanca_Peine_Ganchos", "Peine - Placa inox AISI 304 8 mm con 4 ganchos en G (paso 60)",
         comb, COL["steel_bright"])

# Dos pernos M10 con tuercas que fijan el peine al bloque central del yugo
for i, vv in enumerate((-28.0, 28.0), start=1):
    add_part("palanca", f"Peine_Perno_{i}", f"Peine - Perno M10x80 #{i}",
             fuse_all([hex_prism_x(17, -44.0, 10.0, 910.0, vv), cyl_x(5.0, -34.0, 44.0, 910.0, vv)]), COL["zinc"])
    add_part("palanca", f"Peine_Tuerca_{i}", f"Peine - Tuerca M10 #{i}",
             hex_prism_x(17, 34.0, 9.0, 910.0, vv).cut(cyl_x(5.1, 32.0, 45.0, 910.0, vv)), COL["zinc"])

# Portadiscos: brida de refuerzo soldada a la cara exterior de cada brazo (u=500) + manguito inox Ø50
for sign, tag, lab in ((1, "Der", "derecho"), (-1, "Izq", "izquierdo")):
    if sign > 0:
        fx0, fx1 = ARM_X_OUT, HORN_ROOT_X
        xa0, xb0 = HORN_ROOT_X, HORN_END_X + 1.0
        cap0 = 560.5
        cap = Part.makeSphere(HORN_R, Vector(cap0, HORN_U, 0)).cut(box(cap0 - 100, cap0, HORN_U - 40, HORN_U + 40, -40, 40))
    else:
        fx0, fx1 = -HORN_ROOT_X, -ARM_X_OUT
        xa0, xb0 = -(HORN_END_X + 1.0), -HORN_ROOT_X
        cap0 = -560.5
        cap = Part.makeSphere(HORN_R, Vector(cap0, HORN_U, 0)).cut(box(cap0, cap0 + 100, HORN_U - 40, HORN_U + 40, -40, 40))
    # Brida maciza Ø108 soldada a la cara exterior del brazo (no atraviesa el hueco central)
    flange = cyl_x(54.0, fx0, fx1, HORN_U, 0)
    add_part("palanca", f"Cargador_Brida_{tag}", f"Cargador - Brida de refuerzo {lab} Ø108 soldada al brazo",
             flange, COL["black"])
    sleeve = cyl_x(HORN_R, xa0, xb0, HORN_U, 0)
    add_part("palanca", f"Cargador_Manguito_{tag}", f"Cargador - Manguito inox Ø50 {lab} (L=474)",
             sleeve, COL["steel_bright"])
    add_part("palanca", f"Cargador_Tapon_{tag}", f"Cargador - Extremo redondeado {lab} Ø50 (hasta x={585 if sign>0 else -585})",
             cap, COL["steel_dark"])

# Colocacion estatica de la palanca: origen en A, giro theta0 alrededor de X
groups["palanca"].Placement = Placement(A, Rotation(Vector(1, 0, 0), math.degrees(THETA0)))

# ===========================================================================
# 04. MASTIL CENTRAL Y ASIDERO EN T (origen local en B0)
# ===========================================================================
# Cuerpo del mastil: 3 tramos de RHS 50x40x3 (50 en YZ, 40 en X) formando el quiebro original
pD = Vector(0, MAST_D[0], MAST_D[1])
pB = Vector(0, 0, 0)
pK = Vector(0, MAST_K[0], MAST_K[1])
pT = Vector(0, MAST_T[0], MAST_T[1])
mast = fuse_all([
    oriented_box(pD, pB, 50.0, 40.0, up_hint=(1, 0, 0), extend=2.0),
    oriented_box(pB, pK, 50.0, 40.0, up_hint=(1, 0, 0), extend=2.0),
    oriented_box(pK, pT, 50.0, 40.0, up_hint=(1, 0, 0), extend=2.0),
])
# Alojamientos reales de los pasadores: pin B (union con la horquilla) y pin D (union con el balancin)
mast = mast.cut(cyl_x(10.2, -30.0, 30.0, 0.0, 0.0))
mast = mast.cut(cyl_x(11.2, -30.0, 30.0, MAST_D[0], MAST_D[1]))
add_part("mastil", "Mastil_Cuerpo", "Mástil - Cuerpo acodado RHS 50x40x3 (D-B-K-T) con alojamientos de pines",
         mast, COL["black"])

# Refuerzo/cabezal en la base del mastil (zona del pin D) con su taladro pasante
head_d = cyl_x(24.0, -20.0, 20.0, MAST_D[0], MAST_D[1]).cut(cyl_x(11.2, -28.0, 28.0, MAST_D[0], MAST_D[1]))
add_part("mastil", "Mastil_Cabeza_Inferior", "Mástil - Cabezal inferior Ø48 con alojamiento del pin D",
         head_d, COL["black_soft"])

# Asidero en T: barra Ø31 x 850, mangos marfil Ø37 y tapones negros
ty, tz = TBAR_LOCAL
add_part("mastil", "Asidero_Barra_T", "Asidero - Barra en T Ø31 acero negro (L=850)",
         cyl_x(15.5, -TBAR_HALF, TBAR_HALF, ty, tz), COL["black"])
for sign, tag, lab in ((1, "Der", "derecho"), (-1, "Izq", "izquierdo")):
    gx0, gx1 = (205.0, 410.0) if sign > 0 else (-410.0, -205.0)
    # mango ligeramente abombado (cilindro + anillos en los extremos)
    grip = cyl_x(18.5, gx0, gx1, ty, tz)
    grip = grip.cut(cyl_x(18.8, gx0 - 1, gx0 + 2.0, ty, tz)).cut(cyl_x(18.8, gx1 - 2.0, gx1 + 1, ty, tz))
    add_part("mastil", f"Asidero_Mango_{tag}", f"Asidero - Mango moleteado marfil {lab} Ø37 (L=205)",
             grip, COL["ivory"])
    ex0, ex1 = (410.0, 425.0) if sign > 0 else (-425.0, -410.0)
    add_part("mastil", f"Asidero_Tapon_{tag}", f"Asidero - Tapón extremo {lab} Ø37 goma",
             cyl_x(18.5, ex0, ex1, ty, tz), COL["rubber"])
    # collar separador negro en el extremo interior del mango
    cx0 = 197.0 if sign > 0 else -205.0
    add_part("mastil", f"Asidero_Collar_{tag}", f"Asidero - Collar separador {lab}",
             cyl_x(17.0, cx0, cx0 + 8.0, ty, tz), COL["graphite"])

# Pin B funcional (eje Ø20) que articula el mastil dentro de la horquilla de dos brazos
# Atraviesa brazo derecho, arandela de bronce, mastil, arandela de bronce y brazo izquierdo.
add_part("mastil", "Mastil_Pin_B", "Mástil - Pin B Ø20 con cabezas (une mastil y horquilla)",
         fuse_all([cyl_x(10.0, -80.0, 80.0, 0.0, 0.0),
                   cyl_x(15.0, 80.0, 90.0, 0.0, 0.0),
                   cyl_x(15.0, -90.0, -80.0, 0.0, 0.0)]), COL["steel_dark"])

# Colocacion estatica del mastil: origen en B0, sin giro
groups["mastil"].Placement = Placement(B0, Rotation(Vector(1, 0, 0), 0.0))

# ===========================================================================
# 05. BALANCIN INFERIOR (origen local en E)
# ===========================================================================
dyD, dzD = D0.y - E.y, D0.z - E.z
for sign, tag, lab in ((1, "Der", "derecho"), (-1, "Izq", "izquierdo")):
    xc = sign * 26.0
    bar = oriented_box(Vector(xc, 0, 0), Vector(xc, dyD, dzD), 40.0, 10.0, up_hint=(1, 0, 0))
    bar = fuse_all([bar, cyl_x(20.0, xc - 5, xc + 5, 0, 0), cyl_x(20.0, xc - 5, xc + 5, dyD, dzD)])
    bar = bar.cut(cyl_x(10.4, xc - 8, xc + 8, 0, 0)).cut(cyl_x(11.5, xc - 8, xc + 8, dyD, dzD))
    add_part("balancin", f"Balancin_Brazo_{tag}", f"Balancín - Brazo {lab} (10 mm)",
             bar, COL["black_soft"])

# Perno fijo E (pivote del balancin en el soporte)
add_part("balancin", "Balancin_Perno_E", "Balancín - Perno E Ø20 con tuercas",
         fuse_all([cyl_x(10.0, -58.0, 58.0, 0, 0), hex_prism_x(17, -68.0, 10.0, 0, 0), hex_prism_x(17, 58.0, 10.0, 0, 0)]), COL["zinc"])
# Perno D (une mastil y balancin; sus extremos son los ejes que se ven en la foto)
add_part("balancin", "Balancin_Perno_D", "Balancín - Perno D Ø22 con topes Ø34",
         fuse_all([cyl_x(11.0, -58.0, 58.0, dyD, dzD), cyl_x(17.0, -68.0, -58.0, dyD, dzD), cyl_x(17.0, 58.0, 68.0, dyD, dzD)]), COL["steel_dark"])
# Arandelas de bronce en los extremos del perno D (detalle verde de la foto original)
for j, xx in enumerate((-66.0, 66.0), start=1):
    add_part("balancin", f"Balancin_Tope_D_{j}", f"Balancín - Tope de goma perno D #{j}",
             cyl_x(8.0, xx - 2, xx + 2, dyD, dzD), COL["green"])

groups["balancin"].Placement = Placement(E, Rotation(Vector(1, 0, 0), 0.0))

# ===========================================================================
# Hoja de parametros
# ===========================================================================
sheet = doc.addObject("Spreadsheet::Sheet", "Parametros")
sheet.Label = "00_Parámetros_D8XX"
rows = [
    ("D8XX Belt Squat Machine - reconstruccion fiel", ""),
    ("Envolvente X x Y x Z (mm)", "1210 x 1580 x 1175"),
    ("Perfil estructural principal", "RHS 120x80x3 S235JR"),
    ("Plataformas (mm)", "2 x 500 x 560, cota superior 256 (goma 258)"),
    ("Bandas de goma por plataforma", "15 (3 columnas x 5 filas)"),
    ("Palanca", "Horquilla de 2 brazos RHS 120x40x3; hueco central 60 mm; yugo de punta"),
    ("Pivote palanca A (y,z)", "(62, 540)"),
    ("Pin mastil-palanca B", "(668, 601), eje Ø20 a traves de ambos brazos"),
    ("Pin inferior mastil D", "(761, 137)"),
    ("Pivote fijo balancin E", "(900, 260)"),
    ("Angulo de la palanca en pose de catalogo", "5.75 deg"),
    ("Portadiscos", "Bridas Ø108 soldadas a cada brazo en u=500; manguitos inox Ø50; span 1170"),
    ("Ganchos del peine", "4 ganchos en G, paso 60 mm, radio 1035-1215 mm"),
    ("Manguitos portadiscos", "Inox Ø50, L=476 por lado, span total 1170 mm"),
    ("Asidero en T", "Barra Ø31, longitud 850 mm; mangos marfil Ø37"),
    ("Carga maxima (version 120x80x3)", "500 kg en discos de 50 mm"),
]
for i, (k, v) in enumerate(rows, start=1):
    sheet.set(f"A{i}", k)
    sheet.set(f"B{i}", v)
sheet.setColumnWidth("A", 360)
sheet.setColumnWidth("B", 520)

# ===========================================================================
# Verificacion, guardado y salida
# ===========================================================================
doc.recompute()
parts = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
bad = [o.Name for o in parts if not o.Shape.isValid() or len(o.Shape.Solids) == 0]


def world_shape(obj):
    sh = obj.Shape.copy()
    for g in doc.Objects:
        if g.TypeId == "App::Part" and obj in g.Group:
            sh.transformShape(g.Placement.toMatrix(), True)
            break
    return sh


bb = App.BoundBox()
for o in parts:
    bb.add(world_shape(o).BoundBox)

print("Piezas:", len(parts), "| invalidas:", bad)
print("BBox: X[%.1f, %.1f] Y[%.1f, %.1f] Z[%.1f, %.1f] -> %.1f x %.1f x %.1f" % (
    bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax, bb.XLength, bb.YLength, bb.ZLength))
for g in groups.values():
    print(" ", g.Label, "->", len([o for o in g.Group if o.TypeId == "Part::Feature"]), "piezas")

doc.saveAs(str(OUT_FCSTD))
print("Guardado:", OUT_FCSTD)

if GUI:
    v = Gui.activeDocument().activeView()
    App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("showNaviCube", False)
    try:
        v.setCornerCrossVisible(False)
    except Exception:
        pass
    v.viewAxonometric()
    v.fitAll()
    v.redraw()
