# -*- coding: utf-8 -*-
"""Genera ilustraciones del manual dentro de FreeCAD:
- 5 conjuntos aislados
- piezas clave aisladas
- 6 etapas de montaje (piezas previas en gris, piezas nuevas en color)
Ejecutar desde la consola de FreeCAD o con runpy (run_name='__main__').
"""
import math
import runpy
from pathlib import Path

import FreeCAD as App

ROOT = Path("/Users/fiopans1/gym_machines/belt_squat")
OUT = ROOT / "manual" / "figuras" / "raw"
OUT.mkdir(parents=True, exist_ok=True)

# Cargar utilidades de camara y poses sin ejecutar los renders principales
ns = runpy.run_path(str(ROOT / "render_d8xx.py"), run_name="d8xx_lib")
doc = App.getDocument("D8XX_Belt_Squat_Original") or App.ActiveDocument
v = ns["v"]
set_pose = ns["set_pose"]
set_camera = ns["set_camera"]
Vector = ns["Vector"]

parts = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
by_name = {o.Name: o for o in parts}
orig = {}
for o in parts:
    vo = o.ViewObject
    orig[o.Name] = (tuple(vo.ShapeColor[:3]), tuple(vo.LineColor[:3]), vo.Visibility)

GRAY_FILL = (0.72, 0.74, 0.77)
GRAY_LINE = (0.50, 0.53, 0.57)
GRAY_LIGHT = (0.84, 0.86, 0.88)


def set_vis(names, faded=()):
    names = set(names)
    faded = set(faded)
    for o in parts:
        vo = o.ViewObject
        vis = o.Name in names
        vo.Visibility = vis
        if vis:
            if o.Name in faded:
                vo.ShapeColor = GRAY_FILL if o.Name not in faded or True else GRAY_FILL
                vo.LineColor = GRAY_LINE
            else:
                vo.ShapeColor = orig[o.Name][0]
                vo.LineColor = orig[o.Name][1]


def restore():
    for o in parts:
        vo = o.ViewObject
        vo.ShapeColor = orig[o.Name][0]
        vo.LineColor = orig[o.Name][1]
        vo.Visibility = orig[o.Name][2]


def world_bbox(names):
    bb = App.BoundBox()
    for n in names:
        o = by_name[n]
        sh = o.Shape.copy()
        for g in doc.Objects:
            if g.TypeId == "App::Part" and o in g.Group:
                sh.transformShape(g.Placement.toMatrix(), True)
                break
        bb.add(sh.BoundBox)
    return bb


def render(name, names, direction, W=1500, H=1200, margin=1.08, faded=(), zmin_clip=None, outdir=None):
    names = [n for n in names if n in by_name]
    if not names:
        print("skip empty", name)
        return
    set_pose(0.0)
    set_vis(names, faded=faded)
    bb = world_bbox(names)
    pts = [(x, y, z) for x in (bb.XMin, bb.XMax) for y in (bb.YMin, bb.YMax) for z in (bb.ZMin, bb.ZMax)]
    center = Vector((bb.XMin + bb.XMax) / 2.0, (bb.YMin + bb.YMax) / 2.0, (bb.ZMin + bb.ZMax) / 2.0)
    d = Vector(*direction)
    eye = center + d * 6000.0
    set_camera((eye.x, eye.y, eye.z), (center.x, center.y, center.z), pts=pts, margin=margin, W=W, H=H)
    v.redraw()
    path = str((outdir or OUT) / name)
    v.saveImage(path, W, H, "White")
    print("render:", path)
    restore()


def group_names(label):
    g = doc.getObject(label)
    return [o.Name for o in g.Group if o.TypeId == "Part::Feature"]


g_est = group_names("estructura")
g_pla = group_names("plataformas")
g_pal = group_names("palanca")
g_mas = group_names("mastil")
g_bal = group_names("balancin")

# ---------------------------------------------------------------------------
# 1. Conjuntos aislados
# ---------------------------------------------------------------------------
render("grupo_01_estructura.png", g_est, (-0.95, 1.0, 0.62), W=1600, H=1250, margin=1.06)
render("grupo_02_plataformas.png", g_pla, (-0.95, 1.0, 0.85), W=1600, H=1250, margin=1.08)
render("grupo_03_palanca.png", g_pal, (-0.85, 1.0, 0.55), W=1700, H=1100, margin=1.08)
render("grupo_04_mastil.png", g_mas, (-0.75, 1.0, 0.28), W=1000, H=1500, margin=1.06)
render("grupo_05_balancin.png", g_bal, (-0.85, 1.0, 0.55), W=1400, H=1050, margin=1.1)

# ---------------------------------------------------------------------------
# 2. Piezas clave aisladas
# ---------------------------------------------------------------------------
poste_set = [n for n in g_est if n.startswith("Pedestal_Poste_Der") or n.startswith("Pedestal_Tapa_Der")
             or n.startswith("Pedestal_Tapa_Perno_Der") or n.startswith("Pedestal_Placa_Anclaje_Der")
             or n.startswith("Pedestal_Perno_Placa_Der") or n.startswith("Pedestal_Arandela_Pivote_Der")
             or n.startswith("Pedestal_Tapa_Pivote_Der")]
render("pieza_poste_trasero.png", poste_set, (1.0, 0.6, 0.45), W=1100, H=1300, margin=1.10)

soporte_set = ["Soporte_Base_Placa", "Soporte_Oreja_Der", "Soporte_Oreja_Izq", "Soporte_Perno_Fijacion", "Balancin_Perno_E"]
render("pieza_soporte_balancin.png", soporte_set, (-0.8, 1.0, 0.45), W=1400, H=1050, margin=1.12)

plat_der = [n for n in g_pla if "_Der_" in n]
render("pieza_plataforma.png", plat_der, (-0.9, 1.0, 0.78), W=1500, H=1200, margin=1.08)

render("pieza_horquilla.png", ["Palanca_Horquilla"], (-0.75, 1.0, 0.62), W=1800, H=1000, margin=1.06)
render("pieza_horquilla_peine.png", ["Palanca_Horquilla", "Palanca_Peine_Ganchos", "Peine_Perno_1", "Peine_Perno_2",
                                      "Peine_Tuerca_1", "Peine_Tuerca_2", "Palanca_Arandelas_Pin_B"],
       (-0.72, 1.0, 0.60), W=1700, H=1100, margin=1.08)
render("pieza_manguito.png", ["Cargador_Brida_Der", "Cargador_Manguito_Der", "Cargador_Tapon_Der"],
       (0.8, 1.0, 0.45), W=1600, H=800, margin=1.08)
render("pieza_mastil_cuerpo.png", ["Mastil_Cuerpo", "Mastil_Cabeza_Inferior", "Mastil_Pin_B"],
       (-0.55, 1.0, 0.25), W=900, H=1400, margin=1.06)
render("pieza_asidero.png", [n for n in g_mas if n.startswith("Asidero_")],
       (-0.65, 1.0, 0.30), W=1600, H=800, margin=1.08)
render("pieza_balancin_brazo.png", ["Balancin_Brazo_Der", "Balancin_Perno_D", "Balancin_Perno_E", "Balancin_Tope_D_1"],
       (0.9, 1.0, 0.55), W=1300, H=1000, margin=1.08)
render("pieza_detalle_rocker.png", ["Soporte_Base_Placa", "Soporte_Oreja_Der", "Soporte_Oreja_Izq",
                                     "Balancin_Brazo_Der", "Balancin_Brazo_Izq", "Balancin_Perno_E", "Balancin_Perno_D",
                                     "Balancin_Tope_D_1", "Balancin_Tope_D_2"],
       (-0.8, 1.0, 0.50), W=1500, H=1150, margin=1.10)

# ---------------------------------------------------------------------------
# 3. Etapas de montaje (lo anterior en gris claro; lo nuevo, en color)
# ---------------------------------------------------------------------------
s1 = [n for n in g_est if n.startswith("Base_")]
s2_add = [n for n in g_est if n.startswith("Pedestal_")]
s3_add = list(g_pla)
s4_add = [n for n in g_est if n.startswith("Soporte_")] + list(g_bal)
s5_add = list(g_pal)
s6_add = list(g_mas)

stages = [
    ("etapa_01_base.png", s1, []),
    ("etapa_02_pedestal.png", s1 + s2_add, s1),
    ("etapa_03_plataformas.png", s1 + s2_add + s3_add, s1 + s2_add),
    ("etapa_04_balancin.png", s1 + s2_add + s3_add + s4_add, s1 + s2_add + s3_add),
    ("etapa_05_horquilla.png", s1 + s2_add + s3_add + s4_add + s5_add, s1 + s2_add + s3_add + s4_add),
    ("etapa_06_mastil.png", s1 + s2_add + s3_add + s4_add + s5_add + s6_add, s1 + s2_add + s3_add + s4_add + s5_add),
]
for fname, names, faded in stages:
    render(fname, names, (-0.95, 1.0, 0.70), W=1700, H=1300, margin=1.06, faded=faded)

# Conjunto completo con la misma camara de las etapas (para portada de seccion)
render("conjunto_completo.png", s1 + s2_add + s3_add + s4_add + s5_add + s6_add, (-0.95, 1.0, 0.70),
       W=1700, H=1300, margin=1.06)

set_pose(0.0)
restore()
print("OK")
