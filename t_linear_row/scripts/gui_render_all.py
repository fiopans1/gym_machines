# -*- coding: utf-8 -*-
"""Render the LR-60 deliverables (run inside FreeCAD GUI via MCP execute_code)."""
import os, time
import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector

PROJECT = "/Users/fiopans1/gym_machines/t_linear_row"
OUT = os.path.join(PROJECT, "entrega", "img")
RAW = os.path.join(OUT, "raw")
os.makedirs(RAW, exist_ok=True)

doc = App.getDocument("TBarLinearRow_LR60")
sh = doc.getObject("Parametros")
a24 = doc.getObject("A24_Peso_Demo")
v = Gui.activeDocument().activeView()
v.setAxisCross(False)
try:
    v.getViewer().setEnabledNaviCube(False)
except Exception:
    pass

def rot_look(cam_dir, up_hint=Vector(0, 0, 1)):
    z = Vector(cam_dir); z.normalize()
    y = Vector(up_hint) - z * Vector(up_hint).dot(z); y.normalize()
    x = y.cross(z); x.normalize()
    y = z.cross(x); y.normalize()
    return App.Rotation(App.Matrix(x.x, y.x, z.x, 0, x.y, y.y, z.y, 0, x.z, y.z, z.z, 0, 0, 0, 0, 1))

def render(name, cam_dir, w, h, up=Vector(0, 0, 1), fit=True):
    v.setCameraOrientation(rot_look(cam_dir, up))
    if fit:
        v.fitAll()
    v.saveImage(os.path.join(RAW, name + ".png"), w, h, "White")
    print("rendered", name)

def set_plate(visible):
    """Show/hide the optional demo bumper plate including all its child features."""
    a24.ViewObject.Visibility = bool(visible)
    try:
        a24.Group[0].ViewObject.Visibility = bool(visible)
    except Exception:
        pass
    for o in a24.Group:
        try:
            o.ViewObject.Visibility = bool(visible)
        except Exception:
            pass

def set_pose(car=0, pad=0, plate=False):
    sh.set("B20", str(car))
    sh.set("B21", str(pad))
    doc.recompute()
    set_plate(plate)
    Gui.updateGui()

# ---------------- static beauty views ----------------
set_pose(0, 0, False)
render("hero_iso", (-1.15, -1.10, 0.62), 2800, 2000)
render("hero_iso_alt", (-0.95, -1.25, 0.52), 2800, 2000)
render("user_side", (1.15, 1.05, 0.62), 2800, 2000)
render("user_side_alt", (1.30, 0.55, 0.55), 2800, 2000)
render("side_ortho", (0, -1, 0), 2800, 1800)
render("front_ortho", (-1, 0, 0.02), 2400, 2400)
render("rear_ortho", (1, 0, 0.02), 2400, 2400)
render("top_ortho", (0, 0, 1), 2800, 1800, up=Vector(0, 1, 0))

# loaded view
set_pose(0, 0, True)
render("hero_loaded", (-1.12, -1.15, 0.58), 2800, 2000)
render("side_loaded", (0, -1, 0), 2800, 1800)
set_pose(0, 0, False)

# ---------------- stroke animation frames (fixed framing) ----------------
# Coin3D auto-clipping can occasionally return a clip-corrupted grab after a pose/camera change;
# each frame is therefore verified by file size (> 45 kB = complete scene) and re-rendered if needed.
set_pose(0, 0, False)
v.setCameraOrientation(rot_look((-1.15, -1.10, 0.62)))
v.fitAll()
Gui.updateGui(); Gui.updateGui()
for i, car in enumerate(range(0, 361, 30)):
    p = os.path.join(RAW, "frame_%02d.png" % i)
    tries = 0
    while True:
        sh.set("B20", str(car)); sh.set("B21", "0"); doc.recompute(); Gui.updateGui()
        v.setCameraOrientation(rot_look((-1.15, -1.10, 0.62)))
        v.fitAll(); Gui.updateGui()
        v.saveImage(p, 1000, 760, "White")
        tries += 1
        if os.path.exists(p) and os.path.getsize(p) >= 45000:
            break
        if tries >= 8:
            break
        Gui.updateGui(); v.saveImage(p, 1000, 760, "White")
        if os.path.exists(p) and os.path.getsize(p) >= 45000:
            break
    print("frame", i, "car", car, "tries", tries, "bytes", os.path.getsize(p))
print("stroke frames rendered")

# ---------------- pose comparison images with labels data ----------------
for tag, car, pad, plate in (("pos_inicio", 0, -40, False), ("pos_medio", 180, -40, False), ("pos_final", 360, -40, False),
                             ("pos_pala_baja", 0, -120, False), ("pos_pala_alta", 0, 40, False),
                             ("pos_extremo_alto", 360, 40, False)):
    set_pose(car, pad, plate)
    v.setCameraOrientation(rot_look((-1.15, -1.10, 0.62)))
    v.fitAll()
    v.saveImage(os.path.join(RAW, tag + ".png"), 1600, 1200, "White")
    print("pose", tag)

# reset & save
set_pose(0, 0, False)
doc.save()
print("ALL RENDERS DONE")
