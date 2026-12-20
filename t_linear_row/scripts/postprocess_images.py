# -*- coding: utf-8 -*-
"""Post-process FreeCAD renders into presentation images, GIF, dimensioned plans and biomechanics sheet."""
import os, json, math, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PROJECT = "/Users/fiopans1/gym_machines/t_linear_row"
IMG = os.path.join(PROJECT, "entrega", "img")
RAW = os.path.join(IMG, "raw")
PLANOS = os.path.join(PROJECT, "planos")
os.makedirs(PLANOS, exist_ok=True)

FB = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-B.ttf"
FM = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-M.ttf"
FR = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-R.ttf"
FBI = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-BI.ttf"

def F(path, size):
    return ImageFont.truetype(path, int(size))

NAVY = (15, 23, 42)
SLATE = (71, 85, 105)
GRAY = (148, 163, 184)
LIGHT = (226, 232, 240)
ORANGE = (234, 88, 12)
BLUE = (29, 78, 216)
CYAN = (8, 145, 178)
RED = (190, 24, 60)
WHITE = (255, 255, 255)

DATA = json.load(open(os.path.join(PROJECT, "scripts", "model_data.json")))
EXT = DATA["params"]["extents"]
ERGO = json.load(open(os.path.join(PROJECT, "scripts", "ergonomia_resultados.json")))


def nonwhite_bbox(im, thr=246, pad=0):
    rgb = im.convert("RGB")
    px = rgb.load()
    w, h = rgb.size
    # fast numpy
    import numpy as np
    a = np.asarray(rgb)
    mask = a.min(axis=2) < thr
    ys, xs = np.where(mask)
    return (max(0, xs.min() - pad), max(0, ys.min() - pad), min(w, xs.max() + 1 + pad), min(h, ys.max() + 1 + pad))


def trim(im, pad=30, thr=246):
    return im.crop(nonwhite_bbox(im, thr, pad))


def fit_paste(canvas, im, box):
    """Resize im to fit inside box (x,y,w,h) preserving aspect and paste centered."""
    x, y, w, h = box
    im2 = im.copy()
    im2.thumbnail((w, h), Image.LANCZOS)
    px = x + (w - im2.width) // 2
    py = y + (h - im2.height) // 2
    if im2.mode == "RGBA":
        canvas.paste(im2, (px, py), im2)
    else:
        canvas.paste(im2, (px, py))
    return (px, py, im2.width, im2.height)


def make_card(src_name, dst_name, title, subtitle, canvas_w=2000, canvas_h=1500, crop=None, img_box=None,
              footer=None, accent=ORANGE):
    im = Image.open(os.path.join(RAW, src_name)).convert("RGB")
    if crop:
        im = im.crop(crop)
    im = trim(im, pad=36)
    canvas = Image.new("RGB", (canvas_w, canvas_h), WHITE)
    d = ImageDraw.Draw(canvas)
    # header
    d.rectangle((56, 50, 66, 110), fill=accent)
    d.text((88, 42), title, font=F(FB, 46), fill=NAVY)
    d.text((90, 104), subtitle, font=F(FR, 24), fill=SLATE)
    # image zone
    if img_box is None:
        img_box = (50, 150, canvas_w - 100, canvas_h - 220)
    fit_paste(canvas, im, img_box)
    # footer
    if footer:
        d.text((60, canvas_h - 54), footer, font=F(FR, 20), fill=SLATE)
    d.text((canvas_w - 330, canvas_h - 54), "LR-60 · FreeCAD", font=F(FB, 20), fill=GRAY)
    canvas.save(os.path.join(IMG, dst_name), optimize=True)
    print("saved", dst_name, canvas.size)
    return canvas


# ---------------------------------------------------------------------------
# 1. Presentation cards
# ---------------------------------------------------------------------------
make_card("hero_iso.png", "LR60_Hero.png", "LR-60 · T-Bar Linear Row",
          "Envolvente 1654 × 1100 × 1241 mm  ·  perfil 100×50×3  ·  carga nominal 250 kg",
          footer="Configuración descargada (A24 oculto) · carro en reposo · pala en posición mostrada (0 mm)",
          img_box=(80, 160, 1840, 1280))
make_card("hero_loaded.png", "LR60_Hero_Cargado.png", "LR-60 · Configuración cargada",
          "Cuerno central Ø49.8 × 366 mm  ·  disco bumper demo de 20 kg (A24)",
          footer="Disco opcional A24 visible · 5×Ø450×51 mm (100 kg) o 6×25 kg de competición (150 kg) en el cuerno",
          img_box=(80, 160, 1840, 1280))
make_card("user_side.png", "LR60_Vista_Usuario.png", "LR-60 · Vista lado usuario",
          "Pala acolchada con canal esternal · poste telescópico de 9 posiciones · bancada antideslizante",
          footer="La pala queda montada sobre el poste superior, por encima del bastidor (altura mostrada 1241 mm)",
          img_box=(80, 160, 1840, 1280))
make_card("side_ortho.png", "LR60_Vista_Lateral.png", "LR-60 · Alzado lateral",
          "Riel lineal a 60° · carrera 360 mm · rampa de bancada a 45° (altura 510 mm)",
          img_box=(80, 160, 1840, 1280))
make_card("front_ortho.png", "LR60_Vista_Frontal.png", "LR-60 · Alzado frontal",
          "Barra pronada de 1100 mm · empuñaduras semi-pronadas y neutras · huella de anclaje 550 mm",
          img_box=(300, 160, 1400, 1280))
make_card("top_ortho.png", "LR60_Vista_Superior.png", "LR-60 · Vista en planta",
          "Cuerno de carga centrado en el plano del riel · bancada de 736 mm con rampa de 45°",
          img_box=(80, 180, 1840, 1180))

# detail crops from raw high-res
raw_hero = Image.open(os.path.join(RAW, "hero_iso.png")).convert("RGB")
raw_user = Image.open(os.path.join(RAW, "user_side.png")).convert("RGB")
# find raw content bboxes to derive proportional crop boxes
hb = nonwhite_bbox(raw_hero, pad=0)
ub = nonwhite_bbox(raw_user, pad=0)
def relbox(b, fx0, fy0, fx1, fy1):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    return (int(x0 + fx0 * w), int(y0 + fy0 * h), int(x0 + fx1 * w), int(y0 + fy1 * h))
det_cart = relbox(hb, 0.00, 0.28, 0.54, 0.98)
det_pad = relbox(ub, 0.28, 0.00, 0.82, 0.42)
det_base = relbox(ub, 0.00, 0.52, 0.72, 0.98)
make_card("hero_iso.png", "LR60_Detalle_Carrito_Asas_Cuerno.png", "Detalle · carrito, asas y cuerno de carga",
          "3 pares de agarre: prono ancho (1100 mm), semi-prono (±20°) y neutro vertical · cuerno central con collar de retención",
          crop=det_cart, canvas_w=1800, canvas_h=1400, img_box=(70, 160, 1660, 1170))
make_card("user_side.png", "LR60_Detalle_Pala_Mastil.png", "Detalle · pala acolchada y mástil",
          "Pala 330 mm de alto · 300 mm abajo / 240 mm arriba · 90 mm de espesor · canal esternal 42×12 mm",
          crop=det_pad, canvas_w=1800, canvas_h=1400, img_box=(70, 160, 1660, 1170))
make_card("user_side.png", "LR60_Detalle_Bancada.png", "Detalle · bancada y rampa",
          "Placas de aluminio anodizado bronce de 5 mm · bandas de goma · rampa a 45° (510 mm) · pisadera central",
          crop=det_base, canvas_w=1900, canvas_h=1400, img_box=(70, 160, 1760, 1170))

# ---------------------------------------------------------------------------
# 2. Pose comparison sheet
# ---------------------------------------------------------------------------
poses = [
    ("pos_inicio.png", "1 · Inicio", "carro 0 mm · pala −40 mm (posición 5)"),
    ("pos_medio.png", "2 · Punto medio", "carro 180 mm · pala −40 mm"),
    ("pos_final.png", "3 · Final de recorrido", "carro 360 mm · pala −40 mm"),
    ("pos_pala_baja.png", "4 · Pala baja", "pala −120 mm (posición 1 · usuario 150–155 cm)"),
    ("pos_pala_alta.png", "5 · Pala alta", "pala +40 mm (posición 9 · usuario 200 cm)"),
    ("pos_extremo_alto.png", "6 · Extremo seguro", "carro 360 mm + pala +40 mm · sin colisión"),
]
CW, CH = 1740, 1540
sheet = Image.new("RGB", (CW, CH), WHITE)
sd = ImageDraw.Draw(sheet)
sd.rectangle((48, 36, 58, 92), fill=ORANGE)
sd.text((78, 28), "LR-60 · Cinemática y ajustes", font=F(FB, 40), fill=NAVY)
sd.text((80, 84), "Carrera lineal 360 mm · 9 posiciones de pala (−120 … +40 mm, paso 20 mm)", font=F(FR, 23), fill=SLATE)
# common crop in raw pose images
fixed_crop = (360, 280, 1280, 1090)
cell_w, cell_h = 560, 620
gx0, gy0 = 36, 140
for i, (fn, title, sub) in enumerate(poses):
    r, c = divmod(i, 3)
    im = Image.open(os.path.join(RAW, fn)).convert("RGB").crop(fixed_crop)
    cell = Image.new("RGB", (cell_w, cell_h), WHITE)
    cd = ImageDraw.Draw(cell)
    cd.rounded_rectangle((2, 2, cell_w - 3, cell_h - 3), radius=18, outline=LIGHT, width=3, fill=(250, 251, 253))
    fit_paste(cell, im, (18, 16, cell_w - 36, 500))
    cd.text((24, 520), title, font=F(FB, 27), fill=NAVY)
    cd.text((24, 556), sub, font=F(FR, 19), fill=SLATE)
    sheet.paste(cell, (gx0 + c * (cell_w + 12), gy0 + r * (cell_h + 10)))
sheet.save(os.path.join(IMG, "LR60_Cinematica_y_Ajustes.png"), optimize=True)
print("saved LR60_Cinematica_y_Ajustes.png")

# ---------------------------------------------------------------------------
# 3. Animated GIF
# ---------------------------------------------------------------------------
frames = []
common = (235, 190, 795, 670)
for i in range(13):
    im = Image.open(os.path.join(RAW, "frame_%02d.png" % i)).convert("RGB").crop(common)
    im = im.resize((840, 720), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 840, 58), fill=(255, 255, 255))
    d.text((20, 12), "LR-60 · Carrera lineal", font=F(FB, 26), fill=NAVY)
    d.text((600, 15), "%3d / 360 mm" % (i * 30), font=F(FB, 22), fill=ORANGE)
    # progress bar
    d.rectangle((20, 700, 820, 708), fill=LIGHT)
    d.rectangle((20, 700, 20 + int(800 * i / 12), 708), fill=ORANGE)
    frames.append(im)
frames[0].save(os.path.join(IMG, "LR60_Recorrido.gif"), save_all=True, append_images=frames[1:], duration=[220, 90, 90, 90, 90, 90, 120, 90, 90, 90, 90, 90, 900], loop=0, optimize=True)
print("saved LR60_Recorrido.gif")

# ---------------------------------------------------------------------------
# 4. Dimensioned orthographic plans
# ---------------------------------------------------------------------------
def get_raw_mapping(name, model_hmin, model_hmax, screen_h_left_is_max=False):
    im = Image.open(os.path.join(RAW, name)).convert("RGB")
    b = nonwhite_bbox(im, pad=0)
    return im, b

def draw_arrow(d, p0, p1, color=NAVY, width=3, head=12, both=True):
    x0, y0 = p0; x1, y1 = p1
    d.line((x0, y0, x1, y1), fill=color, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    def head_at(x, y, a):
        pts = [(x, y), (x - head * math.cos(a - 0.38), y - head * math.sin(a - 0.38)),
               (x - head * math.cos(a + 0.38), y - head * math.sin(a + 0.38))]
        d.polygon(pts, fill=color)
    head_at(x1, y1, ang)
    if both:
        head_at(x0, y0, ang + math.pi)

def label_box(d, xy, text, font, fg=ORANGE, bg=WHITE, pad=5, anchor="mm"):
    bb = d.textbbox(xy, text, font=font, anchor=anchor)
    d.rectangle((bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad), fill=bg)
    d.text(xy, text, font=font, fill=fg, anchor=anchor)

def dim_h(d, x0, x1, y, text, font, color=ORANGE, ext_from=None, ext_len=26, tick=True):
    if ext_from is not None:
        for xx in (x0, x1):
            d.line((xx, ext_from, xx, y + (10 if y > ext_from else -10)), fill=GRAY, width=2)
    draw_arrow(d, (x0 + 2, y), (x1 - 2, y), color=color, width=3, head=13)
    if tick:
        for xx in (x0, x1):
            d.line((xx, y - 9, xx, y + 9), fill=color, width=3)
    label_box(d, ((x0 + x1) / 2, y - 22), text, font, fg=color)

def dim_v_rot(img, d, x, y0, y1, text, font, color=ORANGE, ext_from=None, tick=True, label_side="right"):
    if ext_from is not None:
        for yy in (y0, y1):
            d.line((ext_from, yy, x + (-12 if x < ext_from else 12), yy), fill=GRAY, width=2)
    draw_arrow(d, (x, y0 + 2), (x, y1 - 2), color=color, width=3, head=13)
    if tick:
        for yy in (y0, y1):
            d.line((x - 9, yy, x + 9, yy), fill=color, width=3)
    bb = d.textbbox((0, 0), text, font=font)
    timg = Image.new("RGB", (bb[2] - bb[0] + 14, bb[3] - bb[1] + 12), WHITE)
    ImageDraw.Draw(timg).text((7 - bb[0], 6 - bb[1]), text, font=font, fill=color)
    timg = timg.rotate(90, expand=True)
    px = int(x + 14) if label_side == "right" else int(x - 14 - timg.width)
    py = int((y0 + y1) / 2 - timg.height / 2)
    img.paste(timg, (px, py))

def plan_canvas_from_raw(im, b, margins, header=132, footer=64, title="", subtitle="", footer_text="", bg=WHITE):
    L, T, R, B = margins
    x0, y0, x1, y1 = b
    cx0, cy0, cx1, cy1 = max(0, x0 - L), max(0, y0 - T), min(im.width, x1 + R), min(im.height, y1 + B)
    crop = im.crop((cx0, cy0, cx1, cy1))
    W = crop.width
    H = crop.height + header + footer
    canvas = Image.new("RGB", (W, H), bg)
    canvas.paste(crop, (0, header))
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, 0, W, header), fill=WHITE)
    d.rectangle((44, 36, 54, header - 30), fill=ORANGE)
    d.text((74, 26), title, font=F(FB, 38), fill=NAVY)
    d.text((76, 80), subtitle, font=F(FR, 21), fill=SLATE)
    d.line((44, header - 12, W - 44, header - 12), fill=LIGHT, width=2)
    if footer_text:
        d.text((46, H - footer + 18), footer_text, font=F(FR, 18), fill=SLATE)
    d.text((W - 290, H - footer + 18), "LR-60 · cotas en mm", font=F(FB, 18), fill=GRAY)
    # mapping helpers raw px -> canvas px
    def RX(rawx): return rawx - cx0
    def RY(rawy): return rawy - cy0 + header
    return canvas, d, RX, RY, (cx0, cy0, header, W, H)


# ---- SIDE PLAN ----
raw = Image.open(os.path.join(RAW, "side_ortho.png")).convert("RGB")
b = nonwhite_bbox(raw, pad=0)
Xmin, Xmax, Zmin, Zmax = EXT["xmin"], EXT["xmax"], 0.0, EXT["zmax"]
# bbox edges correspond to model extremes
sx = (b[2] - b[0] - 1) / (Xmax - Xmin)
sz = (b[3] - b[1] - 1) / (Zmax - Zmin)
def SX(X): return b[0] + (X - Xmin) * sx
def SZ(Z): return b[3] - (Z - Zmin) * sz
canvas, d, RX, RY, info = plan_canvas_from_raw(
    raw, b, margins=(90, 80, 300, 250),
    title="LR-60 · Alzado lateral cotizado",
    subtitle="Envolvente oficial L7YX: 1654 × 1100 × 1241 mm  ·  perfil principal 100×50×3  ·  riel 60°",
    footer_text="Cotas principales de diseño. La pala mostrada corresponde al ajuste 0 mm (posición 7 de 9); el poste permite −120 … +40 mm.")
def PX(X): return RX(SX(X))
def PY(Z): return RY(SZ(Z))
# ground line
d.line((PX(-330), PY(0), PX(1540), PY(0)), fill=GRAY, width=2)
# overall length
dim_h(d, PX(Xmin), PX(Xmax), PY(-205), "1654 · longitud total", F(FB, 28), ext_from=PY(0), ext_len=30)
# ramp height 510
xr = 1450.0
dim_v_rot(canvas, d, PX(1690), PY(0), PY(510), "510 · rampa", F(FB, 26), ext_from=PX(xr), label_side="right")
# overall height 1241
dim_v_rot(canvas, d, PX(1840), PY(0), PY(1241.1), "1241 · altura total", F(FB, 28), ext_from=PX(720), label_side="right")
# rail angle 60 arc
ax, az = 0.0, 0.0
cx, cz = 520.0, 95.0
r_arc = 240.0
bbox_arc = (PX(cx - r_arc), PY(cz + r_arc), PX(cx + r_arc), PY(cz - r_arc))
d.arc(bbox_arc, start=-60, end=0, fill=BLUE, width=3)
# horizontal reference at angle vertex
d.line((PX(cx), PY(cz), PX(cx + 360), PY(cz)), fill=BLUE, width=2)
d.line((PX(cx), PY(cz), PX(cx + 360 * math.cos(math.radians(60))), PY(cz + 360 * math.sin(math.radians(60)))), fill=BLUE, width=2)
label_box(d, (PX(cx + 250), PY(cz - 40)), "60° riel", F(FB, 23), fg=BLUE)
# stroke dimension along rail (offset m=-310)
def rw(s, m):
    a = math.radians(60.0)
    return (s * math.cos(a) + m * math.sin(a), s * math.sin(a) - m * math.cos(a))
p_a = rw(570, -310); p_b = rw(930, -310)
draw_arrow(d, (PX(p_a[0]), PY(p_a[1])), (PX(p_b[0]), PY(p_b[1])), color=CYAN, width=4, head=16)
# ticks to handle line
h_a = rw(570, -185); h_b = rw(930, -185)
d.line((PX(p_a[0]), PY(p_a[1]), PX(h_a[0]) - 30, PY(h_a[1]) + 12), fill=CYAN, width=2)
d.line((PX(p_b[0]), PY(p_b[1]), PX(h_b[0]) - 30, PY(h_b[1]) + 12), fill=CYAN, width=2)
label_box(d, (PX((p_a[0] + p_b[0]) / 2 - 240), PY((p_a[1] + p_b[1]) / 2 - 40)), "Carrera 360 mm", F(FB, 24), fg=CYAN)
# pad / torso angle annotations near pad
P0 = (475.0, 1138.65)
def PADpt(dx, dz): return (P0[0] + dx, P0[1] + dz)
T = (-math.sin(math.radians(49)), math.cos(math.radians(49)))
N = (math.cos(math.radians(49)), math.sin(math.radians(49)))
# pad plane tangent
d.line((PX(PADpt(-T[0] * 220, -T[1] * 220)[0]), PY(PADpt(-T[0] * 220, -T[1] * 220)[1]),
        PX(PADpt(T[0] * 220, T[1] * 220)[0]), PY(PADpt(T[0] * 220, T[1] * 220)[1])), fill=BLUE, width=3)
# horizontal at P0
d.line((PX(P0[0] - 60), PY(P0[1]), PX(P0[0] + 250), PY(P0[1])), fill=GRAY, width=2)
d.arc((PX(P0[0] - 140), PY(P0[1] + 140), PX(P0[0] + 140), PY(P0[1] - 140)), start=-49, end=0, fill=BLUE, width=3)
# pad normal arrow
d.line((PX(P0[0]), PY(P0[1]), PX(P0[0] + N[0] * 280), PY(P0[1] + N[1] * 280)), fill=BLUE, width=4)
label_box(d, (PX(P0[0] + N[0] * 280 + 40), PY(P0[1] + N[1] * 280 + 45)), "Normal pala 49°", F(FB, 23), fg=BLUE)
draw_arrow(d, (PX(P0[0] - T[0] * 90), PY(P0[1] - T[1] * 90)), (PX(P0[0] + T[0] * 360), PY(P0[1] + T[1] * 360)), color=RED, width=4, head=16, both=False)
label_box(d, (PX(P0[0] + T[0] * 360 - 190), PY(P0[1] + T[1] * 360 + 26)), "Eje torso ≈41°", F(FB, 23), fg=RED)
# feature callouts (no arrows to keep clean, or short leaders)
def callout(text, x, z, tx, tz, fg=NAVY, f=None):
    f = f or F(FM, 21)
    d.line((PX(x), PY(z), PX(tx), PY(tz)), fill=fg, width=2)
    d.ellipse((PX(x) - 5, PY(z) - 5, PX(x) + 5, PY(z) + 5), fill=fg)
    # align text left/right depending on target
    anchor = "lm" if PX(tx) > PX(x) else "rm"
    off = 8 if anchor == "lm" else -8
    bb = d.textbbox((PX(tx) + off, PY(tz)), text, font=f, anchor=anchor)
    d.rectangle((bb[0] - 3, bb[1] - 3, bb[2] + 3, bb[3] + 3), fill=WHITE)
    d.text((PX(tx) + off, PY(tz)), text, font=f, fill=fg, anchor=anchor)
callout("Poste telescópico Ø76 · 9 posiciones (20 mm)", 524, 905, 1270, 1020, fg=NAVY, f=F(FM, 20))
callout("Pala 330×90 mm", 360, 1110, 0, 1260, fg=NAVY, f=F(FM, 20))
callout("Yugo lateral · 2 brazos Ø30 + 2 barras", 558, 940, 700, 870, fg=NAVY, f=F(FM, 20))
callout("Bloqueo de altura · pomo naranja", 552, 742, 760, 700, fg=NAVY, f=F(FM, 20))
callout("Cuerno central Ø49.8 · 5×Ø450", -140, 470, -360, 640, fg=NAVY, f=F(FM, 20))
callout("Resortes Ø62×4.2", 45, 160, -260, 250, fg=NAVY, f=F(FM, 20))
callout("Bancada 736 mm · rampa 45°", 1325, 385, 1030, 640, fg=NAVY, f=F(FM, 20))
callout("Vigas base laterales RHS 100×50×3", 980, 170, 1080, 380, fg=NAVY, f=F(FM, 20))
# angle redo vertical labels with proper rotated text (draw_v used d._image hack; implement robust here)
side_plan = canvas
side_plan.save(os.path.join(PLANOS, "LR60_01_Alzado_Lateral_Cotizado.png"), optimize=True)
print("side plan saved", side_plan.size)

# ---- FRONT PLAN ----
rawf = Image.open(os.path.join(RAW, "front_ortho.png")).convert("RGB")
bf = nonwhite_bbox(rawf, pad=0)
Wmodel, Hmodel = 1100.0, EXT["zmax"]
sfx = (bf[2] - bf[0] - 1) / Wmodel
sfz = (bf[3] - bf[1] - 1) / Hmodel
def FX(h): return bf[0] + (h + Wmodel / 2.0) * sfx      # h = horizontal coordinate (−550..+550), screen right = +h
def FZ(Z): return bf[3] - Z * sfz
canvas, d, RX, RY, info = plan_canvas_from_raw(
    rawf, bf, margins=(190, 90, 210, 230),
    title="LR-60 · Alzado frontal cotizado",
    subtitle="Anchura total entre topes de la barra ancha: 1100 mm  ·  huella de anclaje: 550 mm  ·  altura total: 1241 mm",
    footer_text="Tres pares de agarre: prono ancho (barra de 1100 mm), semi-prono ±20° y neutro vertical. Plataforma de 736 mm de ancho.")
def PXF(h): return RX(FX(h))
def PYF(Z): return RY(FZ(Z))
d.line((PXF(-700), PYF(0), PXF(700), PYF(0)), fill=GRAY, width=2)
dim_h(d, PXF(-550), PXF(550), PYF(-95), "1100 · anchura total (barra pronada)", F(FB, 26), ext_from=PYF(0))
dim_h(d, PXF(-275), PXF(275), PYF(-200), "550 · huella de anclaje", F(FB, 26), ext_from=PYF(0))
# height on right
tmp_plan = canvas
# use manual rotated labels helper
def rot_label(draw_obj, x, y, text, font, color, angle=90, bg=WHITE, pad=5):
    bb = draw_obj.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    timg = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), bg + (255,))
    ImageDraw.Draw(timg).text((pad - bb[0], pad - bb[1]), text, font=font, fill=color)
    timg = timg.rotate(angle, expand=True)
    draw_obj._image.paste(timg, (int(x), int(y)), timg)

def dim_v2(img, d, x, y0, y1, text, font, color=ORANGE, ext_from=None):
    if ext_from is not None:
        for yy in (y0, y1):
            d.line((ext_from, yy, x, yy), fill=GRAY, width=2)
    draw_arrow(d, (x, y0 + 2), (x, y1 - 2), color=color, width=3, head=13)
    for yy in (y0, y1):
        d.line((x - 9, yy, x + 9, yy), fill=color, width=3)
    bb = d.textbbox((0, 0), text, font=font)
    timg = Image.new("RGB", (bb[2] - bb[0] + 12, bb[3] - bb[1] + 10), WHITE)
    ImageDraw.Draw(timg).text((6 - bb[0], 5 - bb[1]), text, font=font, fill=color)
    timg = timg.rotate(90, expand=True)
    img.paste(timg, (int(x + 14), int((y0 + y1) / 2 - timg.height / 2)))

dim_v_rot(canvas, d, PXF(662), PYF(0), PYF(1241.1), "1241 · altura total", F(FB, 28), ext_from=PXF(125), label_side="right")
# labels for handle centers/grips
def flabel(text, h, z, th, tz, f=None, fg=NAVY):
    f = f or F(FM, 20)
    d.line((PXF(h), PYF(z), PXF(th), PYF(tz)), fill=fg, width=2)
    d.ellipse((PXF(h) - 5, PYF(z) - 5, PXF(h) + 5, PYF(z) + 5), fill=fg)
    anchor = "lm" if PXF(th) > PXF(h) else "rm"
    off = 8 if anchor == "lm" else -8
    bb = d.textbbox((PXF(th) + off, PYF(tz)), text, font=f, anchor=anchor)
    d.rectangle((bb[0] - 3, bb[1] - 3, bb[2] + 3, bb[3] + 3), fill=WHITE)
    d.text((PXF(th) + off, PYF(tz)), text, font=f, fill=fg, anchor=anchor)
# handle grips approx at z=655 wide, diagonal y=385 z=650, vertical y=245 z=580
flabel("Prona ancha · centro ±434", 434, 655, 560, 820, f=F(FM, 20))
flabel("Semi-prona ±20° · centro ±385", 385, 600, 385, 450, f=F(FM, 20))
flabel("Neutra vertical · centro ±245", 245, 565, 115, 380, f=F(FM, 20))
flabel("Guías Ø40 (y = ±105)", 105, 760, 210, 980, f=F(FM, 20))
flabel("Pala 300→240 mm", 160, 1100, 360, 1180, f=F(FM, 20))
front_plan = canvas
front_plan.save(os.path.join(PLANOS, "LR60_02_Alzado_Frontal_Cotizado.png"), optimize=True)
print("front plan saved", front_plan.size)

# ---- TOP PLAN ----
rawt = Image.open(os.path.join(RAW, "top_ortho.png")).convert("RGB")
bt = nonwhite_bbox(rawt, pad=0)
sxx = (bt[2] - bt[0] - 1) / (EXT["xmax"] - EXT["xmin"])
syy = (bt[3] - bt[1] - 1) / 1100.0
def TX(X): return bt[0] + (X - EXT["xmin"]) * sxx
def TY(Y): return bt[3] - (Y + 550.0) * syy      # screen up = +Y, so top is +550
canvas, d, RX, RY, info = plan_canvas_from_raw(
    rawt, bt, margins=(150, 80, 300, 200),
    title="LR-60 · Vista en planta cotizada",
    subtitle="Longitud total 1654 mm (cuerno → borde de rampa)  ·  anchura total 1100 mm  ·  plataforma 736 mm",
    footer_text="Cuerno centrado en el plano del riel; la carga queda delante del carrito, fuera del recorrido del usuario y de las asas.")
def PXT(X): return RX(TX(X))
def PYT(Y): return RY(TY(Y))
dim_h(d, PXT(EXT["xmin"]), PXT(EXT["xmax"]), PYT(-690), "1654 · longitud total", F(FB, 27), ext_from=PYT(-550))
# vertical width dims (use rotated text helper)
def dim_v_top(img, d, x, y0, y1, text, font, color=ORANGE, ext_from=None):
    if ext_from is not None:
        for yy in (y0, y1):
            d.line((ext_from, yy, x, yy), fill=GRAY, width=2)
    draw_arrow(d, (x, y0 + 2), (x, y1 - 2), color=color, width=3, head=13)
    for yy in (y0, y1):
        d.line((x - 9, yy, x + 9, yy), fill=color, width=3)
    bb = d.textbbox((0, 0), text, font=font)
    timg = Image.new("RGB", (bb[2] - bb[0] + 12, bb[3] - bb[1] + 10), WHITE)
    ImageDraw.Draw(timg).text((6 - bb[0], 5 - bb[1]), text, font=font, fill=color)
    timg = timg.rotate(90, expand=True)
    img.paste(timg, (int(x + 14), int((y0 + y1) / 2 - timg.height / 2)))
dim_v_rot(canvas, d, PXT(1800), PYT(550), PYT(-550), "1100 · anchura total (asas)", F(FB, 27), ext_from=PXT(1550), label_side="right")
dim_v_rot(canvas, d, PXT(1580), PYT(364), PYT(-364), "736 · plataforma", F(FB, 24), ext_from=PXT(1462), label_side="right")
# labels
def tlabel(text, X, Y, tx, ty, f=None):
    f = f or F(FM, 20)
    d.line((PXT(X), PYT(Y), PXT(tx), PYT(ty)), fill=NAVY, width=2)
    d.ellipse((PXT(X) - 5, PYT(Y) - 5, PXT(X) + 5, PYT(Y) + 5), fill=NAVY)
    d.text((PXT(tx), PYT(ty)), text, font=f, fill=NAVY, anchor="mm")
tlabel("Rampa 45° · 510 mm", 1300, 220, 1210, 800)
tlabel("Pisadera central", 1010, 0, 1010, -760)
tlabel("Cuerno Ø49.8 × 366", 10, 0, 250, 760)
tlabel("Barra pronada 1100", 560, 330, 480, 760)
top_plan = canvas
top_plan.save(os.path.join(PLANOS, "LR60_03_Planta_Cotizada.png"), optimize=True)
print("top plan saved", top_plan.size)

# save multi-page PDF of dimensioned plans
side_plan.save(os.path.join(PLANOS, "LR60_Planos_Cotizados.pdf"), save_all=True,
               append_images=[front_plan, top_plan], resolution=150.0)
print("plans PDF saved")
