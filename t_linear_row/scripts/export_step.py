# -*- coding: utf-8 -*-
"""Export the LR-60 assembly to STEP (flattened with global placements) and optional demo plate."""
import os
import FreeCAD as App
import Part

PROJECT = "/Users/fiopans1/gym_machines/t_linear_row"
FCSTD = os.path.join(PROJECT, "TBarLinearRow_LR60.FCStd")
OUT_MAIN = os.path.join(PROJECT, "entrega", "LR60_Linear_Row_ENSAMBLE.step")
OUT_DEMO = os.path.join(PROJECT, "entrega", "LR60_Disco_Demo_20kg.step")

doc = App.openDocument(FCSTD)

def collect(part, include_demo=False):
    out = []
    for o in getattr(part, "Group", []):
        if o.TypeId == "App::Part":
            out += collect(o, include_demo)
        elif o.TypeId == "Part::Feature" and o.Shape and not o.Shape.isNull():
            if (not include_demo) and o.Name.startswith("A24"):
                continue
            out.append(o)
    return out

def export_list(objs, path):
    shapes = []
    names = []
    for o in objs:
        gp = o.getGlobalPlacement()
        sh = o.Shape.copy()
        sh.transformShape(gp.toMatrix())
        shapes.append(sh)
        names.append(o.Label)
    doc2 = App.newDocument("_step_tmp")
    for i, sh in enumerate(shapes):
        f = doc2.addObject("Part::Feature", "P%04d" % i)
        f.Label = names[i]
        f.Shape = sh
    doc2.recompute()
    import Import
    Import.export([doc2.getObject("P%04d" % i) for i in range(len(shapes))], path)
    App.closeDocument(doc2.Name)
    print("exported", path, os.path.getsize(path), "bytes,", len(shapes), "solids/shapes")

main_objs = collect(doc.getObject("LR60_Linear_Row"), include_demo=False)
export_list(main_objs, OUT_MAIN)
demo_objs = [o for o in doc.Objects if o.TypeId == "Part::Feature" and o.Name.startswith("A24")]
export_list(demo_objs, OUT_DEMO)
