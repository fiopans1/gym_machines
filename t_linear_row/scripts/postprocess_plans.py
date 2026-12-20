# -*- coding: utf-8 -*-
"""Dimensioned plans (side/front/top) + biomechanics infographic for LR-60."""
import os, json, math
from PIL import Image, ImageDraw, ImageFont

PROJECT = "/Users/fiopans1/gym_machines/t_linear_row"
RAW = os.path.join(PROJECT, "entrega", "img", "raw")
PLANOS = os.path.join(PROJECT, "planos")
os.makedirs(PLANOS, exist_ok=True)
FB = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-B.ttf"
FM = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-M.ttf"
FR = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-R.ttf"
def F(p, s): return ImageFont.truetype(p, int(s))
NAVY = (15, 23, 42); SLATE = (71, 85, 105); GRAY = (148, 163, 184); LIGHT = (226, 232, 240)
ORANGE = (234, 88, 12); BLUE = (29, 78, 216); CYAN = (8, 145, 178); RED = (190, 24, 60); WHITE = (255, 255, 255)
DATA = json.load(open(os.path.join(PROJECT, "scripts", "model_data.json")))
EXT = DATA["params"]["extents"]
ERGO = json.load(open(os.path.join(PROJECT, "scripts", "ergonomia_resultados.json")))


def nonwhite_bbox(im, thr=246):
    import numpy as np
    a = np.asarray(im.convert("RGB"))
    mask = a.min(axis=2) < thr
    ys, xs = np.where(mask)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def draw_arrow(d, p0, p1, color=NAVY, width=3, head=13, both=True):
    x0, y0 = p0; x1, y1 = p1
    d.line((x0, y0, x1, y1), fill=color, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    def head_at(x, y, a):
        pts = [(x, y), (x - head * math.cos(a - 0.36), y - head * math.sin(a - 0.36)),
               (x - head * math.cos(a + 0.36), y - head * math.sin(a + 0.36))]
        d.polygon(pts, fill=color)
    head_at(x1, y1, ang)
    if both:
        head_at(x0, y0, ang + math.pi)


def label_box(d, xy, text, font, fg=ORANGE, bg=WHITE, pad=6, anchor="mm"):
    bb = d.textbbox(xy, text, font=font, anchor=anchor)
    d.rectangle((bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad), fill=bg)
    d.text(xy, text, font=font, fill=fg, anchor=anchor)


def dim_h(d, x0, x1, y, text, font, color=ORANGE, ext_from=None, label_dy=-25):
    if ext_from is not None:
        for xx in (x0, x1):
            d.line((xx, ext_from, xx, y), fill=GRAY, width=2)
    draw_arrow(d, (x0 + 2, y), (x1 - 2, y), color=color, width=3, head=14)
    for xx in (x0, x1):
        d.line((xx, y - 9, xx, y + 9), fill=color, width=3)
    label_box(d, ((x0 + x1) / 2, y + label_dy), text, font, fg=color)


def dim_v_rot(img, d, x, y0, y1, text, font, color=ORANGE, ext_from=None, label_side="right"):
    if ext_from is not None:
        for yy in (y0, y1):
            d.line((ext_from, yy, x, yy), fill=GRAY, width=2)
    draw_arrow(d, (x, y0 + 2), (x, y1 - 2), color=color, width=3, head=14)
    for yy in (y0, y1):
        d.line((x - 9, yy, x + 9, yy), fill=color, width=3)
    bb = d.textbbox((0, 0), text, font=font)
    timg = Image.new("RGB", (bb[2] - bb[0] + 16, bb[3] - bb[1] + 14), WHITE)
    ImageDraw.Draw(timg).text((8 - bb[0], 7 - bb[1]), text, font=font, fill=color)
    timg = timg.rotate(90, expand=True)
    px = int(x + 16) if label_side == "right" else int(x - 16 - timg.width)
    img.paste(timg, (px, int((y0 + y1) / 2 - timg.height / 2)))


def make_plan_panel(raw_name, margins, header, footer, title, subtitle, footer_text):
    im = Image.open(os.path.join(RAW, raw_name)).convert("RGB")
    b = nonwhite_bbox(im)
    L, T, R, B = margins
    x0, y0, x1, y1 = b
    cx0, cy0, cx1, cy1 = max(0, x0 - L), max(0, y0 - T), min(im.width, x1 + R), min(im.height, y1 + B)
    crop = im.crop((cx0, cy0, cx1, cy1))
    W, H = crop.width, crop.height + header + footer
    canvas = Image.new("RGB", (W, H), WHITE)
    canvas.paste(crop, (0, header))
    d = ImageDraw.Draw(canvas)
    d.rectangle((44, 34, 54, header - 28), fill=ORANGE)
    d.text((74, 24), title, font=F(FB, 38), fill=NAVY)
    d.text((76, 80), subtitle, font=F(FR, 21), fill=SLATE)
    d.line((44, header - 10, W - 44, header - 10), fill=LIGHT, width=2)
    d.text((46, H - footer + 20), footer_text, font=F(FR, 18), fill=SLATE)
    d.text((W - 300, H - footer + 20), "LR-60 · cotas en mm", font=F(FB, 18), fill=GRAY)
    return dict(im=im, b=b, crop_box=(cx0, cy0, cx1, cy1), canvas=canvas, d=d, header=header, W=W, H=H)

def RX(panel, rawx): return rawx - panel["crop_box"][0]
def RY(panel, rawy): return rawy - panel["crop_box"][1] + panel["header"]


# ===========================================================================
# SIDE PLAN
# ===========================================================================
panel = make_plan_panel("side_ortho.png", margins=(300, 270, 440, 260), header=132, footer=64,
    title="LR-60 · Alzado lateral cotizado",
    subtitle="Envolvente oficial L7YX: 1654 × 1100 × 1241 mm  ·  perfil principal 100×50×3  ·  riel lineal a 60°",
    footer_text="Pala mostrada en el ajuste 0 mm (posición 7 de 9). El poste telescópico recorre −120 … +40 mm en 9 posiciones de 20 mm.")
canvas = panel["canvas"]; d = panel["d"]; b = panel["b"]
Xmin, Xmax, Zmax = EXT["xmin"], EXT["xmax"], EXT["zmax"]
sx = (b[2] - b[0] - 1) / (Xmax - Xmin); sz = (b[3] - b[1] - 1) / Zmax
def PX(X): return RX(panel, b[0] + (X - Xmin) * sx)
def PY(Z): return RY(panel, b[3] - Z * sz)
def rw(s, m):
    a = math.radians(60.0)
    return (s * math.cos(a) + m * math.sin(a), s * math.sin(a) - m * math.cos(a))
# ground line
d.line((PX(-330), PY(0), PX(1560), PY(0)), fill=GRAY, width=2)
# dimensions
dim_h(d, PX(Xmin), PX(Xmax), PY(-215), "1654 mm · longitud total", F(FB, 28), ext_from=PY(0))
dim_v_rot(canvas, d, PX(1680), PY(0), PY(510), "510 mm · rampa", F(FB, 26), ext_from=PX(1452), label_side="right")
dim_v_rot(canvas, d, PX(1850), PY(0), PY(Zmax), "1241 mm · altura total", F(FB, 28), ext_from=PX(850), label_side="right")
# 60 deg angle at rail foot
for deg in range(0, 61, 2):
    a = math.radians(deg)
    x = PX(260 * math.cos(a)); y = PY(260 * math.sin(a))
    if deg == 0:
        d.line((PX(0), PY(0), x, y), fill=BLUE, width=3)
        first = (x, y)
    else:
        d.line((prev[0], prev[1], x, y), fill=BLUE, width=3)
    prev = (x, y)
label_box(d, (PX(330), PY(70)), "60° riel", F(FB, 23), fg=BLUE)
# stroke dimension along rail
pa = rw(570, -330); pb = rw(930, -330)
draw_arrow(d, (PX(pa[0]), PY(pa[1])), (PX(pb[0]), PY(pb[1])), color=CYAN, width=4, head=17)
ha = rw(570, -185); hb = rw(930, -185)
for p0, p1 in ((pa, ha), (pb, hb)):
    d.line((PX(p0[0]), PY(p0[1]), PX(p1[0]) + 14, PY(p1[1]) - 3), fill=CYAN, width=2)
mid_stroke = rw(750, -520)
label_box(d, (PX(mid_stroke[0]), PY(mid_stroke[1])), "Carrera 360 mm", F(FB, 24), fg=CYAN)
# pad / torso geometry
P0 = (475.0, 1138.65)
T = (-math.sin(math.radians(49)), math.cos(math.radians(49)))
N = (math.cos(math.radians(49)), math.sin(math.radians(49)))
def PT(t, n=0.0): return (P0[0] + T[0] * t + N[0] * n, P0[1] + T[1] * t + N[1] * n)
d.line((PX(PT(-150)[0]), PY(PT(-150)[1]), PX(PT(150)[0]), PY(PT(150)[1])), fill=BLUE, width=4)
d.line((PX(P0[0] - 40), PY(P0[1]), PX(P0[0] + 200), PY(P0[1])), fill=GRAY, width=2)
# arc normal
prev = None
for deg in range(0, 50, 2):
    a = math.radians(deg)
    x = PX(P0[0] + 150 * math.cos(a)); y = PY(P0[1] + 150 * math.sin(a))
    if prev: d.line((prev[0], prev[1], x, y), fill=BLUE, width=3)
    prev = (x, y)
label_box(d, (PX(P0[0] + 182 * math.cos(math.radians(25))), PY(P0[1] + 182 * math.sin(math.radians(25)))), "49°", F(FB, 23), fg=BLUE)
draw_arrow(d, (PX(P0[0]), PY(P0[1])), (PX(P0[0] + N[0] * 250), PY(P0[1] + N[1] * 250)), color=BLUE, width=4, head=16, both=False)
label_box(d, (PX(P0[0] + N[0] * 250 + 150), PY(P0[1] + N[1] * 250 + 18)), "Normal pala 49°", F(FB, 24), fg=BLUE)
t_end = PT(245)
draw_arrow(d, (PX(PT(-120)[0]), PY(PT(-120)[1])), (PX(t_end[0]), PY(t_end[1])), color=RED, width=4, head=16, both=False)
label_box(d, (PX(160), PY(1325)), "Eje del torso ≈ 41°", F(FB, 24), fg=RED)

def callout(text, x, z, tx, tz, anchor="lm", f=None, fg=NAVY):
    f = f or F(FM, 21)
    d.line((PX(x), PY(z), PX(tx), PY(tz)), fill=fg, width=2)
    d.ellipse((PX(x) - 5, PY(z) - 5, PX(x) + 5, PY(z) + 5), fill=fg)
    off = 8 if anchor == "lm" else -8
    px = PX(tx) + off
    py = PY(tz)
    bb = d.textbbox((px, py), text, font=f, anchor=anchor)
    d.rectangle((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4), fill=WHITE)
    d.text((px, py), text, font=f, fill=fg, anchor=anchor)

callout("Pala 330 × 90 mm", 392, 1138, 250, 1195, anchor="rm")
callout("Poste telescópico Ø76 · 9 posiciones (20 mm)", 524, 905, 650, 1000, anchor="lm")
callout("Yugo lateral · 2 brazos Ø30 + 2 barras", 560, 942, 650, 860, anchor="lm")
callout("Bloqueo de altura · pomo naranja", 552, 742, 690, 700, anchor="lm")
callout("Cuerno central Ø49.8 · 5×Ø450", -120, 480, -360, 660, anchor="lm")
callout("Resortes Ø62 × 4.2", 48, 180, -270, 310, anchor="rm")
callout("Bancada 736 mm · rampa 45°", 1325, 385, 1030, 640, anchor="lm")
callout("Vigas base laterales RHS 100×50×3", 900, 170, 700, 78, anchor="lm")
side_plan = canvas; side_plan.save(os.path.join(PLANOS, "LR60_01_Alzado_Lateral_Cotizado.png"), optimize=True)
print("side plan", side_plan.size)

# ===========================================================================
# FRONT PLAN
# ===========================================================================
panel = make_plan_panel("front_ortho.png", margins=(320, 140, 420, 240), header=132, footer=64,
    title="LR-60 · Alzado frontal cotizado",
    subtitle="Anchura total entre topes de la barra ancha: 1100 mm  ·  huella de anclaje: 550 mm  ·  altura total: 1241 mm",
    footer_text="Tres pares de agarre: prono ancho (barra de 1100 mm), semi-prono ±20° y neutro vertical. Plataforma de 736 mm de ancho.")
canvas = panel["canvas"]; d = panel["d"]; b = panel["b"]
Wmodel, Hmodel = 1100.0, Zmax
sfx = (b[2] - b[0] - 1) / Wmodel; sfz = (b[3] - b[1] - 1) / Hmodel
def PXF(h): return RX(panel, b[0] + (h + 550.0) * sfx)
def PYF(z): return RY(panel, b[3] - z * sfz)
d.line((PXF(-720), PYF(0), PXF(720), PYF(0)), fill=GRAY, width=2)
dim_h(d, PXF(-550), PXF(550), PYF(-100), "1100 mm · anchura total (barra pronada)", F(FB, 27), ext_from=PYF(0))
dim_h(d, PXF(-275), PXF(275), PYF(-210), "550 mm · huella de anclaje", F(FB, 26), ext_from=PYF(0))
dim_v_rot(canvas, d, PXF(680), PYF(0), PYF(Hmodel), "1241 mm · altura total", F(FB, 28), ext_from=PXF(120), label_side="right")
def fcallout(text, h, z, th, tz, anchor="lm", f=None):
    f = f or F(FM, 21)
    d.line((PXF(h), PYF(z), PXF(th), PYF(tz)), fill=NAVY, width=2)
    d.ellipse((PXF(h) - 5, PYF(z) - 5, PXF(h) + 5, PYF(z) + 5), fill=NAVY)
    off = 8 if anchor == "lm" else -8
    px = PXF(th) + off; py = PYF(tz)
    bb = d.textbbox((px, py), text, font=f, anchor=anchor)
    d.rectangle((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4), fill=WHITE)
    d.text((px, py), text, font=f, fill=NAVY, anchor=anchor)
fcallout("Pala 300–240 mm", 120, 1110, 430, 1195, anchor="lm")
fcallout("Guías Ø40 · separación 210 mm", 105, 760, 260, 905, anchor="lm")
fcallout("Plataforma 736 mm", -330, 310, -420, 470, anchor="rm")
fcallout("Asas: 3 pares de agarre", -500, 650, -430, 760, anchor="rm")
fcallout("Anclajes M12 (×4)", -230, 15, -360, 60, anchor="rm")
front_plan = canvas; front_plan.save(os.path.join(PLANOS, "LR60_02_Alzado_Frontal_Cotizado.png"), optimize=True)
print("front plan", front_plan.size)

# ===========================================================================
# TOP PLAN
# ===========================================================================
panel = make_plan_panel("top_ortho.png", margins=(240, 300, 430, 330), header=132, footer=64,
    title="LR-60 · Vista en planta cotizada",
    subtitle="Longitud total 1654 mm (cuerno a borde de rampa)  ·  anchura total 1100 mm  ·  plataforma 736 mm",
    footer_text="Cuerno centrado en el plano del riel: la carga queda delante del carrito, fuera del recorrido del usuario y de las asas.")
canvas = panel["canvas"]; d = panel["d"]; b = panel["b"]
sxx = (b[2] - b[0] - 1) / (Xmax - Xmin); syy = (b[3] - b[1] - 1) / 1100.0
def PXT(X): return RX(panel, b[0] + (X - Xmin) * sxx)
def PYT(Y): return RY(panel, b[3] - (Y + 550.0) * syy)
dim_h(d, PXT(Xmin), PXT(Xmax), PYT(-685), "1654 mm · longitud total", F(FB, 27), ext_from=PYT(-550))
dim_v_rot(canvas, d, PXT(1820), PYT(550), PYT(-550), "1100 mm · anchura total (asas)", F(FB, 27), ext_from=PXT(1560), label_side="right")
dim_v_rot(canvas, d, PXT(1615), PYT(364), PYT(-364), "736 mm · plataforma", F(FB, 24), ext_from=PXT(1462), label_side="right")
def tcallout(text, X, Y, tx, ty, anchor="mm", f=None):
    f = f or F(FM, 21)
    d.line((PXT(X), PYT(Y), PXT(tx), PYT(ty)), fill=NAVY, width=2)
    d.ellipse((PXT(X) - 5, PYT(Y) - 5, PXT(X) + 5, PYT(Y) + 5), fill=NAVY)
    bb = d.textbbox((PXT(tx), PYT(ty)), text, font=f, anchor=anchor)
    d.rectangle((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4), fill=WHITE)
    d.text((PXT(tx), PYT(ty)), text, font=f, fill=NAVY, anchor=anchor)
tcallout("Cuerno Ø49.8 × 366 mm", 5, 0, -80, 655)
tcallout("Asas (3 pares)", 760, 260, 520, 655)
tcallout("Rampa 45° · 510 mm", 1295, 150, 1330, 655)
tcallout("Pisadera central", 1010, 0, 1010, -620)
tcallout("Pala 300–240 mm", 475, 120, 900, 655)
top_plan = canvas; top_plan.save(os.path.join(PLANOS, "LR60_03_Planta_Cotizada.png"), optimize=True)
print("top plan", top_plan.size)

# combined PDF of dimensioned plans
side_plan.save(os.path.join(PLANOS, "LR60_Planos_Cotizados.pdf"), save_all=True, append_images=[front_plan, top_plan], resolution=150.0)

# ===========================================================================
# BIOMECHANICS INFOGRAPHIC
# ===========================================================================
BW, BH = 2500, 1700
bio = Image.new("RGB", (BW, BH), WHITE)
bd = ImageDraw.Draw(bio)
bd.rectangle((54, 46, 66, 122), fill=ORANGE)
bd.text((92, 34), "LR-60 · Biomecánica y ajuste antropométrico", font=F(FB, 52), fill=NAVY)
bd.text((94, 100), "Riel 60° ≈ perpendicular al torso · pala 49° · 9 posiciones de altura (20 mm) · estatura cubierta 150–200 cm", font=F(FR, 27), fill=SLATE)
# ---------- left panel: schematic side view with overlays
LX0, LX1, LY0, LY1 = 50, 1480, 190, 1640
bd.rounded_rectangle((LX0, LY0, LX1, LY1), radius=26, fill=(248, 250, 252), outline=LIGHT, width=3)
# mapping world -> px inside panel
Xlo, Xhi, Zlo, Zhi = -300.0, 1620.0, -110.0, 1560.0
def BX(X): return LX0 + 30 + (X - Xlo) / (Xhi - Xlo) * (LX1 - LX0 - 60)
def BY(Z): return LY1 - 35 - (Z - Zlo) / (Zhi - Zlo) * (LY1 - LY0 - 70)
# ground
bd.line((BX(-250), BY(0), BX(1580), BY(0)), fill=GRAY, width=3)
# simplified workspace silhouette (soft blue-gray shapes)
bd.line((BX(0), BY(0), BX(520), BY(900)), fill=(203, 213, 225), width=28)        # rail
bd.line((BX(0), BY(0), BX(110), BY(0)), fill=(203, 213, 225), width=16)
bd.rectangle((BX(140), BY(220), BX(1300), BY(120)), fill=(226, 232, 240))          # base beam
bd.polygon([(BX(760), BY(245)), (BX(1150), BY(245)), (BX(1400), BY(500)), (BX(1460), BY(500)), (BX(1460), BY(520)), (BX(760), BY(270))], fill=(226, 232, 240))
# pad (front face)
P0 = (475.0, 1138.65)
T = (-math.sin(math.radians(49)), math.cos(math.radians(49)))
N = (math.cos(math.radians(49)), math.sin(math.radians(49)))
p1 = (P0[0] - T[0] * 165, P0[1] - T[1] * 165); p2 = (P0[0] + T[0] * 165, P0[1] + T[1] * 165)
bd.line((BX(p1[0] - N[0] * 45), BY(p1[1] - N[1] * 45), BX(p2[0] - N[0] * 45), BY(p2[1] - N[1] * 45)), fill=(148, 163, 184), width=36)
bd.line((BX(p1[0]), BY(p1[1]), BX(p2[0]), BY(p2[1])), fill=(100, 116, 139), width=9)
# pad center marker
bd.ellipse((BX(P0[0]) - 7, BY(P0[1]) - 7, BX(P0[0]) + 7, BY(P0[1]) + 7), fill=NAVY)
# rail line & angle
bd.line((BX(0), BY(0), BX(560), BY(970)), fill=ORANGE, width=7)
bd.text((BX(-250), BY(520)), "Riel 60°", font=F(FB, 30), fill=ORANGE)
for deg in range(0, 61, 2):
    a = math.radians(deg)
    x = BX(290 * math.cos(a)); y = BY(290 * math.sin(a))
    if deg == 0:
        bd.line((BX(0), BY(0), x, y), fill=ORANGE, width=3); prev = (x, y)
    else:
        bd.line((prev[0], prev[1], x, y), fill=ORANGE, width=3); prev = (x, y)
bd.text((BX(320), BY(65)), "60°", font=F(FB, 27), fill=ORANGE)
# handle path
u = (math.cos(math.radians(60)), math.sin(math.radians(60))); mv = (math.sin(math.radians(60)), -math.cos(math.radians(60)))
def RW(s, m): return (s * u[0] + m * mv[0], s * u[1] + m * mv[1])
Hb = RW(570, -185); Ht = RW(930, -185)
draw_arrow(bd, (BX(Hb[0]), BY(Hb[1])), (BX(Ht[0]), BY(Ht[1])), color=CYAN, width=7, head=22)
for p, lab in ((Hb, "Inicio"), (Ht, "Final")):
    bd.ellipse((BX(p[0]) - 11, BY(p[1]) - 11, BX(p[0]) + 11, BY(p[1]) + 11), fill=CYAN)
bd.text((BX(Hb[0]) - 20, BY(Hb[1]) + 20), "Inicio", font=F(FB, 23), fill=CYAN, anchor="ra")
bd.text((BX(Ht[0]) + 18, BY(Ht[1]) - 34), "Final", font=F(FB, 23), fill=CYAN)
bd.text((BX(-270), BY(1000)), "Trayectoria de tiradores", font=F(FB, 25), fill=CYAN)
bd.text((BX(-270), BY(930)), "Recorrido = 360 mm (Δs)", font=F(FR, 22), fill=CYAN)
# pad normal, torso axis
draw_arrow(bd, (BX(P0[0]), BY(P0[1])), (BX(P0[0] + N[0] * 300), BY(P0[1] + N[1] * 300)), color=BLUE, width=6, head=20, both=False)
bd.text((BX(P0[0] + N[0] * 300 + 20), BY(P0[1] + N[1] * 300 + 70)), "Normal pala 49°", font=F(FB, 25), fill=BLUE)
draw_arrow(bd, (BX(P0[0] - T[0] * 120), BY(P0[1] - T[1] * 120)), (BX(P0[0] + T[0] * 300), BY(P0[1] + T[1] * 300)), color=RED, width=6, head=20, both=False)
bd.text((BX(P0[0] + T[0] * 300 - 500), BY(P0[1] + T[1] * 300 + 55)), "Eje del torso ≈ 41°", font=F(FB, 25), fill=RED)
# user stick figure 175 cm, pad shift -40 mm
ref = ERGO["reference_175_minus40"]
hip = (ref["hip_x"], ref["hip_z"]); sh = (ref["shoulder_x"], ref["shoulder_z"] - 3.0)  # shoulder from model minus 40mm shift along u
shift = -40.0
sh = (sh[0] + shift * u[0], sh[1] + shift * u[1])
hip = (hip[0] + shift * u[0], hip[1] + shift * u[1])
# head, torso, legs, arms
head_c = (sh[0] + T[0] * 120, sh[1] + T[1] * 120)
bd.ellipse((BX(head_c[0] - 58), BY(head_c[1] + 58), BX(head_c[0] + 58), BY(head_c[1] - 58)), outline=NAVY, width=6, fill=(255, 255, 255))
bd.line((BX(hip[0]), BY(hip[1]), BX(sh[0]), BY(sh[1])), fill=NAVY, width=9)
bd.line((BX(hip[0]), BY(hip[1]), BX(930), BY(640)), fill=NAVY, width=8)     # thigh
bd.line((BX(930), BY(640)), fill=NAVY, width=1) if False else None
bd.line((BX(930), BY(640), BX(900), BY(290)), fill=NAVY, width=8)            # shank
bd.line((BX(900), BY(290), BX(990), BY(270)), fill=NAVY, width=8)            # foot
bd.line((BX(sh[0]), BY(sh[1]), BX(Hb[0]), BY(Hb[1])), fill=NAVY, width=7)    # extended arm
bd.line((BX(sh[0]), BY(sh[1]), BX(Ht[0]), BY(Ht[1])), fill=(100, 116, 139), width=5)
bd.ellipse((BX(Hb[0]) - 8, BY(Hb[1]) - 8, BX(Hb[0]) + 8, BY(Hb[1]) + 8), fill=NAVY)
bd.ellipse((BX(Ht[0]) - 8, BY(Ht[1]) - 8, BX(Ht[0]) + 8, BY(Ht[1]) + 8), fill=NAVY)
# annotations
bd.text((BX(-270), BY(1500)), "Usuario 175 cm · pala −40 mm", font=F(FB, 24), fill=NAVY)
bd.text((BX(-270), BY(1438)), "Brazo casi extendido al inicio · cadera 870 mm", font=F(FR, 20), fill=SLATE)
bd.text((BX(980), BY(1420)), "Resistencia = sin 60° = 86,6% del disco", font=F(FB, 25), fill=ORANGE)
bd.text((BX(980), BY(1358)), "Carga normal sobre guías = cos 60° = 50%", font=F(FR, 22), fill=SLATE)
bd.text((BX(980), BY(1298)), "Ángulo brazo–riel al inicio: 6,3°", font=F(FR, 22), fill=SLATE)
bd.text((BX(950), BY(1238)), "Alcance al inicio: 100,6% del alcance funcional", font=F(FR, 22), fill=SLATE)
# handle shoulder etc labels
bd.text((BX(805), BY(865)), "Cadera", font=F(FR, 20), fill=SLATE)
# ---------- right panel: adjustment map
RX0, RX1, RY0, RY1 = 1520, 2450, 190, 1640
bd.rounded_rectangle((RX0, RY0, RX1, RY1), radius=26, fill=(248, 250, 252), outline=LIGHT, width=3)
bd.text((RX0 + 34, RY0 + 28), "Mapa de ajuste de la pala", font=F(FB, 34), fill=NAVY)
bd.text((RX0 + 34, RY0 + 76), "9 posiciones × 20 mm · desplazamiento −120 … +40 mm", font=F(FR, 22), fill=SLATE)
# chart mapping
c_x0 = RX0 + 150; c_x1 = RX1 - 50
c_y0 = RY0 + 160; c_y1 = RY1 - 250
sh_min, sh_max = -140.0, 60.0
def CHX(v): return c_x0 + (v - sh_min) / (sh_max - sh_min) * (c_x1 - c_x0)
rows = ERGO["rows"]  # 150..200 step5
row_h = (c_y1 - c_y0) / (len(rows) + 1)
# vertical grid and axis ticks
for v in (-120, -100, -80, -60, -40, -20, 0, 20, 40):
    x = CHX(v)
    bd.line((x, c_y0 - 12, x, c_y1), fill=(226, 232, 240), width=2)
    bd.text((x, c_y1 + 16), ("%+d" % v) if v else "0", font=F(FM, 19), fill=SLATE, anchor="ma")
bd.text(((c_x0 + c_x1) / 2, c_y1 + 58), "Desplazamiento de la pala (mm) · 0 = altura mostrada 1241 mm", font=F(FR, 20), fill=SLATE, anchor="ma")
# highlight 175 row
idx175 = [i for i, r in enumerate(rows) if r["H"] == 175][0]
y175 = c_y0 + (idx175 + 0.5) * row_h
bd.rounded_rectangle((c_x0 - 120, y175 - row_h * 0.46, c_x1 + 10, y175 + row_h * 0.46), radius=12, fill=(255, 237, 213))
for i, r in enumerate(rows):
    y = c_y0 + (i + 0.5) * row_h
    bd.text((c_x0 - 34, y), "%d cm" % r["H"], font=F(FM, 22), fill=NAVY, anchor="rm")
    # ideal line marker (hollow diamond) and chosen position (filled circle)
    xi = CHX(r["ideal_shift_mm"]); xc = CHX(r["chosen_shift_mm"])
    bd.line((xi, y, xc, y), fill=(148, 163, 184), width=3)
    s = 9
    bd.polygon([(xi, y - s), (xi + s, y), (xi, y + s), (xi - s, y)], outline=SLATE, fill=WHITE)
    bd.ellipse((xc - 12, y - 12, xc + 12, y + 12), fill=ORANGE)
    bd.text((c_x1 + 24, y), "pos. %d" % (int(round((r["chosen_shift_mm"] + 120) / 20)) + 1), font=F(FM, 20), fill=ORANGE if r["H"] == 175 else SLATE, anchor="lm")
# legend
ly = RY1 - 150
bd.ellipse((RX0 + 38, ly - 10, RX0 + 58, ly + 10), fill=ORANGE)
bd.text((RX0 + 68, ly), "Posición elegida (9 posiciones)", font=F(FR, 21), fill=SLATE, anchor="lm")
bd.polygon([(RX0 + 410, ly - 13), (RX0 + 423, ly), (RX0 + 410, ly + 13), (RX0 + 397, ly)], outline=SLATE, fill=WHITE)
bd.text((RX0 + 436, ly), "Desplazamiento ideal (alcance 100%)", font=F(FR, 21), fill=SLATE, anchor="lm")
bd.text((RX0 + 34, RY1 - 92), "Alcance logrado: 98,4–101,1% del alcance funcional (brazo + 30 mm de protracción escapular).", font=F(FR, 20), fill=SLATE)
bd.text((RX0 + 34, RY1 - 54), "Recorrido 360 mm · ángulo brazo–riel 5,9–6,7° · pala baja en usuarios cortos, alta en usuarios altos.", font=F(FR, 20), fill=SLATE)
# footer
bd.text((56, BH - 44), "Modelo antropométrico: estatura H; longitud de torso 0,29 H; brazo funcional 0,365 H + 30 mm de protracción escapular. Valores orientativos de diseño.", font=F(FR, 20), fill=SLATE)
bio.save(os.path.join(PLANOS, "LR60_04_Esquema_Biomecanico.png"), optimize=True)
print("biomechanics infographic", bio.size)
# append bio sheet to plans PDF
side_plan.save(os.path.join(PLANOS, "LR60_Planos_y_Biomecanica.pdf"), save_all=True, append_images=[front_plan, top_plan, bio], resolution=150.0)
print("plans PDF (with biomechanics) saved")
