# -*- coding: utf-8 -*-
"""Run inside FreeCAD GUI (via MCP execute_code): apply palette colours and save the document."""
import json, os
import FreeCAD as App
import FreeCADGui as Gui

PROJECT = "/Users/fiopans1/gym_machines/t_linear_row"
DATA = json.load(open(os.path.join(PROJECT, "scripts", "model_data.json")))
doc = App.getDocument("TBarLinearRow_LR60")


def apply_colors():
    pal = DATA["palette"]
    n = 0
    for rec in DATA["registry"]:
        obj = doc.getObject(rec["name"])
        if obj is None:
            continue
        key = rec["color"]
        if key not in pal:
            continue
        diff, spec, shin, dens, matname = pal[key]
        vo = obj.ViewObject
        try:
            m = App.Material()
            m.DiffuseColor = tuple(diff)
            m.SpecularColor = tuple(spec)
            m.Shininess = float(shin)
            m.Transparency = 0.0
            m.AmbientColor = tuple(c * 0.35 for c in diff)
            vo.ShapeAppearance = [m]
        except Exception as exc:
            print("appearance err", rec["name"], exc)
        try:
            vo.ShapeColor = tuple(diff) + (1.0,)
            vo.LineColor = tuple(max(0.0, c * 0.6) for c in diff) + (1.0,)
            vo.LineWidth = 0.6
            vo.DisplayMode = "Flat Lines"
            if not rec.get("visible", True):
                vo.Visibility = False
        except Exception as exc:
            pass
        n += 1
    print("coloured objects:", n)


apply_colors()
# hide the origin / axis / plane helpers of every App::Part
for o in doc.Objects:
    if o.TypeId in ("App::Origin", "App::Plane", "App::Line"):
        try:
            o.ViewObject.Visibility = False
        except Exception:
            pass
doc.recompute()
Gui.activeDocument().activeView().viewAxonometric()
Gui.activeDocument().activeView().fitAll()
doc.save()
print("saved colored doc")
