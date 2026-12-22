# -*- coding: utf-8 -*-
"""Renders y poses del modelo D8XX original."""
import math
import os
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector, Placement, Rotation

ROOT = Path("/Users/fiopans1/gym_machines/belt_squat")
OUT = ROOT / "renders" / "raw"
OUT.mkdir(parents=True, exist_ok=True)

doc = App.getDocument("D8XX_Belt_Squat_Original")
if doc is None:
    doc = App.openDocument(str(ROOT / "D8XX_Belt_Squat_Original.FCStd"))
Gui.activeDocument()
v = Gui.activeDocument().activeView()
v.setAnimationEnabled(False)
App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("showNaviCube", False)
try:
    v.setCornerCrossVisible(False)
except Exception:
    pass

# --- Cinematica (4 barras A-B-D-E) ---
A = (62.0, 540.0)
B0 = (668.0, 601.0)
D0 = (761.0, 137.0)
E = (900.0, 260.0)
THETA0 = math.atan2(B0[1] - A[1], B0[0] - A[0])
L_BD = math.hypot(D0[0] - B0[0], D0[1] - B0[1])
L_ED = math.hypot(D0[0] - E[0], D0[1] - E[1])


def circ(c1, r1, c2, r2):
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    if d > r1 + r2 or d < abs(r1 - r2) or d == 0:
        return None
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    px, py = c1[0] + a * dx / d, c1[1] + a * dy / d
    return (px + h * (-dy) / d, py + h * dx / d), (px - h * (-dy) / d, py - h * dx / d)


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def solve_pose(dth_deg):
    dth = math.radians(dth_deg)
    c, s = math.cos(dth), math.sin(dth)
    ab = (B0[0] - A[0], B0[1] - A[1])
    B = (A[0] + c * ab[0] - s * ab[1], A[1] + s * ab[0] + c * ab[1])
    sols = circ(B, L_BD, E, L_ED)
    if sols is None:
        raise ValueError("pose out of range")
    D = min(sols, key=lambda p: (p[0] - D0[0]) ** 2 + (p[1] - D0[1]) ** 2)
    v0 = (B0[0] - D0[0], B0[1] - D0[1]); v1 = (B[0] - D[0], B[1] - D[1])
    phi = math.atan2(cross2(v0, v1), v0[0] * v1[0] + v0[1] * v1[1])
    w0 = (D0[0] - E[0], D0[1] - E[1]); w1 = (D[0] - E[0], D[1] - E[1])
    psi = math.atan2(cross2(w0, w1), w0[0] * w1[0] + w0[1] * w1[1])
    return B, D, phi, psi


def set_pose(dth_deg):
    B, D, phi, psi = solve_pose(dth_deg)
    doc.getObject("palanca").Placement = Placement(Vector(0, A[0], A[1]), Rotation(Vector(1, 0, 0), math.degrees(THETA0 + math.radians(dth_deg))))
    doc.getObject("mastil").Placement = Placement(Vector(0, B[0], B[1]), Rotation(Vector(1, 0, 0), math.degrees(phi)))
    doc.getObject("balancin").Placement = Placement(Vector(0, E[0], E[1]), Rotation(Vector(1, 0, 0), math.degrees(psi)))
    doc.recompute()
    return B, D, phi, psi


def unit(vec):
    l = math.sqrt(vec.x ** 2 + vec.y ** 2 + vec.z ** 2)
    return Vector(vec.x / l, vec.y / l, vec.z / l)


def cross3(a, b):
    return Vector(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)


def set_camera(eye, target, height=None, margin=1.10, W=1800, H=1250, pts=None, up=(0, 0, 1)):
    eye = Vector(*eye); target = Vector(*target); up = Vector(*up)
    fwd = unit(target - eye)
    xcam = unit(cross3(fwd, up))
    ycam = cross3(-fwd, xcam)
    zcam = -fwd
    R = App.Rotation(xcam, ycam, zcam, "ZXY")
    q = R.Q
    ang = 2.0 * math.acos(max(-1.0, min(1.0, q[3])))
    ax = Vector(q[0], q[1], q[2])
    l = math.sqrt(ax.x ** 2 + ax.y ** 2 + ax.z ** 2)
    ax = Vector(0, 0, 1) if l < 1e-9 else ax * (1.0 / l)
    aspect = W / H
    if height is None:
        if pts is None:
            pts = [(x, y, z) for x in (-605, 605) for y in (0, 1580) for z in (0, 1175)]
        xs, ys = [], []
        for x, y, z in pts:
            pp = Vector(x, y, z) - target
            xs.append(pp.dot(xcam)); ys.append(pp.dot(ycam))
        height = max(max(ys) - min(ys), (max(xs) - min(xs)) / aspect) * margin
        target = target + xcam * ((max(xs) + min(xs)) / 2.0) + ycam * ((max(ys) + min(ys)) / 2.0)
    dist = math.sqrt((eye.x - target.x) ** 2 + (eye.y - target.y) ** 2 + (eye.z - target.z) ** 2)
    campos = target - fwd * dist

    def f(x):
        return "%.7g" % x
    cam = ("#Inventor V2.1 ascii\n\nOrthographicCamera {\n viewportMapping ADJUST_CAMERA\n"
           " position %s %s %s\n orientation %s %s %s %s\n nearDistance 1\n farDistance 20000\n"
           " aspectRatio %s\n focalDistance %s\n height %s\n}\n"
           % (f(campos.x), f(campos.y), f(campos.z), f(ax.x), f(ax.y), f(ax.z), f(ang), f(aspect), f(dist), f(height)))
    v.setCamera(cam)


def shot(name, eye, target, dth=0.0, height=None, margin=1.08, W=1800, H=1250, pts=None, up=(0, 0, 1), outdir=None):
    set_pose(dth)
    set_camera(eye, target, height=height, margin=margin, W=W, H=H, pts=pts, up=up)
    v.redraw()
    path = str((outdir or OUT) / name)
    v.saveImage(path, W, H, "White")
    print("render:", path)


if __name__ == "__main__":
    # Angulo de trabajo: 0 deg = reposo / pose de catalogo (foto original); +10 deg = posicion alta
    # 1. Vista principal lo mas parecida posible a la foto de referencia
    shot("hero_foto.png", (-2480, 3420, 2200), (0, 790, 520), dth=0.0, margin=1.06, W=1800, H=1400)
    # 2. Vistas de conjunto
    shot("iso_delantero.png", (-2500, 3200, 2000), (0, 760, 560), dth=0.0, margin=1.06, W=1800, H=1300)
    shot("iso_trasero.png", (2600, -2300, 1850), (0, 700, 560), dth=0.0, margin=1.06, W=1800, H=1300)
    # 3. Posicion alta del mecanismo (palanca levantada, theta = 5.75 + 10 deg)
    shot("pose_alta.png", (-2480, 3420, 2200), (0, 790, 620), dth=10.0, margin=1.08, W=1800, H=1400)
    shot("lateral_reposo.png", (4500, 800, 580), (0, 800, 580), dth=0.0, height=1520, W=1800, H=1050)
    shot("lateral_alta.png", (4500, 800, 640), (0, 800, 640), dth=10.0, height=1750, W=1800, H=1150)
    shot("frontal.png", (0, 4500, 590), (0, 800, 590), dth=0.0, height=1420, W=1300, H=1200)
    shot("planta.png", (0, 790, 4800), (0, 790, 560), dth=0.0, height=1900, W=1300, H=1600, up=(0, 1, 0))
    # 4. Detalles
    shot("detalle_peine.png", (900, 1750, 1050), (0, 1150, 610), dth=0.0, height=520, W=1600, H=1200)
    shot("detalle_mastil_base.png", (1150, 1500, 900), (0, 790, 330), dth=0.0, height=620, W=1600, H=1200)
    shot("detalle_pedestal.png", (1350, -500, 1050), (0, 330, 430), dth=0.0, height=820, W=1600, H=1200)
    shot("detalle_plataformas.png", (1150, 2700, 1700), (180, 1180, 300), dth=0.0, height=900, W=1600, H=1200)
    shot("detalle_asidero.png", (1100, 2000, 1550), (0, 760, 950), dth=0.0, height=620, W=1600, H=1050)
    shot("detalle_horquilla.png", (-780, 1700, 1050), (0, 660, 555), dth=0.0, height=450, W=1700, H=1200)
    shot("detalle_horquilla_desde_arriba.png", (0, 1800, 1500), (0, 690, 555), dth=0.0, height=470, W=1700, H=1200)
    shot("detalle_horquilla_alta.png", (-900, 1700, 1150), (0, 650, 590), dth=10.0, height=520, W=1700, H=1200)

    # Guardar el FCStd en la pose de catalogo
    set_pose(0.0)
    doc.save()
    print("OK")
