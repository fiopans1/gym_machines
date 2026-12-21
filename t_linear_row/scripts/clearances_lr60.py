# -*- coding: utf-8 -*-
"""Minimum clearances between key components of the LR-60 (freecadcmd).

Distances are evaluated on fine tessellations (0.2 mm deflection) because OpenCASCADE's
BRepExtrema (Shape.distToShape) returns wrong values for some swept pipe solids.
Writes scripts/clearances_result.json
"""
import os, json
import numpy as np
import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
doc = App.openDocument(os.path.join(PROJECT, "TBarLinearRow_LR60.FCStd"))
sh = doc.getObject("Parametros")


def world(name):
    o = doc.getObject(name)
    s = Part.getShape(o).copy()
    gp = o.getGlobalPlacement()
    if not gp.isIdentity():
        s.transformShape(gp.toMatrix())
    return s


def tri_mesh(shape, defl=0.2):
    pts, tris = shape.tessellate(defl)
    V = np.array([[p.x, p.y, p.z] for p in pts], dtype=float)
    F = np.array(tris, dtype=int)
    return V, F


def closest_on_tri(P, A, B, C):
    AB = B - A; AC = C - A; AP = P - A
    d1 = AP @ AB; d2 = AP @ AC
    BP = P - B; d3 = BP @ AB; d4 = BP @ AC
    CP = P - C; d5 = CP @ AB; d6 = CP @ AC
    vc = d1 * d4 - d3 * d2; vb = d5 * d2 - d1 * d6; va = d3 * d6 - d5 * d4
    denom = va + vb + vc
    out = np.zeros_like(P); done = np.zeros(len(P), dtype=bool)
    m = (d1 <= 0) & (d2 <= 0); out[m] = A; done |= m
    m = (~done) & (d3 >= 0) & (d4 <= d3); out[m] = B; done |= m
    m = (~done) & (d6 >= 0) & (d5 <= d6); out[m] = C; done |= m
    m = (~done) & (vc <= 0) & (d1 >= 0) & (d3 <= 0); t = np.where(d1 - d3 == 0, 0.0, d1 / np.where(d1 - d3 == 0, 1.0, d1 - d3)); out[m] = A + t[m, None] * AB; done |= m
    m = (~done) & (vb <= 0) & (d2 >= 0) & (d6 <= 0); t = np.where(d2 - d6 == 0, 0.0, d2 / np.where(d2 - d6 == 0, 1.0, d2 - d6)); out[m] = A + t[m, None] * AC; done |= m
    m = (~done) & (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0); den_bc = (d4 - d3) + (d5 - d6); t = np.where(den_bc == 0, 0.0, (d4 - d3) / np.where(den_bc == 0, 1.0, den_bc)); out[m] = B + t[m, None] * (C - B); done |= m
    m = ~done; den = np.where(denom == 0, 1.0, denom); v = vb[m] / den[m]; w = vc[m] / den[m]; out[m] = A + v[:, None] * AB + w[:, None] * AC
    return np.linalg.norm(P - out, axis=1)


def mesh_min_dist(VA, FA, VB, FB, chunk=512):
    TA = VA[FA]; TB = VB[FB]
    best = 1e9
    # quick upper bound from a subsample of vertices
    sa = VA[:: max(1, len(VA) // 400)]; sb = VB[:: max(1, len(VB) // 400)]
    d = np.sqrt(((sa[:, None, :] - sb[None, :, :]) ** 2).sum(-1)); best = float(d.min())
    for base in range(0, len(TB), chunk):
        tri = TB[base:base + chunk]
        A = tri[:, 0]; B = tri[:, 1]; C = tri[:, 2]
        # prune triangles far away from the current best
        cen = (A + B + C) / 3.0
        rad = np.maximum(np.linalg.norm(A - cen, axis=1), np.maximum(np.linalg.norm(B - cen, axis=1), np.linalg.norm(C - cen, axis=1)))
        # lower bound for each triangle: distance from centroid to nearest A-vertex minus radius
        cenA = VA[FA].mean(axis=1)
        dcen = np.sqrt(((cen[:, None, :] - cenA[None, :, :]) ** 2).sum(-1)).min(axis=1) - rad
        keep = dcen < best + 1e-9
        for k in np.where(keep)[0]:
            d1 = closest_on_tri(VA, A[k], B[k], C[k])
            if d1.min() < best:
                best = float(d1.min())
    # reverse direction
    for base in range(0, len(TA), chunk):
        tri = TA[base:base + chunk]
        A = tri[:, 0]; B = tri[:, 1]; C = tri[:, 2]
        cen = (A + B + C) / 3.0
        rad = np.maximum(np.linalg.norm(A - cen, axis=1), np.maximum(np.linalg.norm(B - cen, axis=1), np.linalg.norm(C - cen, axis=1)))
        cenB = VB[FB].mean(axis=1)
        dcen = np.sqrt(((cen[:, None, :] - cenB[None, :, :]) ** 2).sum(-1)).min(axis=1) - rad
        keep = dcen < best + 1e-9
        for k in np.where(keep)[0]:
            d1 = closest_on_tri(VB, A[k], B[k], C[k])
            if d1.min() < best:
                best = float(d1.min())
    return best


_cache = {}
def min_dist(a, b, defl=0.2):
    out = 1e9
    for nm in (a, b):
        if nm not in _cache:
            _cache[nm] = tri_mesh(world(nm), defl)
    VA, FA = _cache[a]; VB, FB = _cache[b]
    d = mesh_min_dist(VA, FA, VB, FB)
    # exact intersection check
    try:
        if world(a).common(world(b)).Volume > 1e-6:
            return 0.0
    except Exception:
        pass
    return d


res = {}
def solve(a, b, label, car=0, pad=0):
    sh.set("B20", str(car)); sh.set("B21", str(pad)); doc.recompute()
    _cache.clear()
    res[label] = round(min_dist(a, b), 2)
    print(f"{label}: {res[label]:.2f} mm")

solve("A33_Respaldo_Pala", "E01_Travesano_Superior", "pad(-120) backplate-crossbar", 0, -120)
solve("A33_Espuma_Y_Piel", "E01_Travesano_Superior", "pad(-120) foam-crossbar", 0, -120)
solve("A32_Bloque_Corona", "E01_Travesano_Superior", "pad(-120) crown-crossbar", 0, -120)
solve("A32_Brazo_Yugo_R", "E01_Travesano_Superior", "pad(-120) arm-crossbar", 0, -120)
solve("A32_Bloque_Corona", "E09_Pomo_Altura", "pad(-120) crown-knob", 0, -120)
solve("A32_Barra_Lateral_R", "A22_Estructura_Asas", "car360 pad(-120) bar-arch", 360, -120)
solve("A33_Espuma_Y_Piel", "A22_Estructura_Asas", "car360 pad(-120) foam-arch", 360, -120)
solve("A32_Barra_Lateral_R", "A22_Estructura_Asas", "car360 pad(-100) bar-arch", 360, -100)
solve("A21_Caja_Carrito", "A31_Poste_Interior", "car360 pad(-120) carriage-post", 360, -120)
solve("A21_Cojinetes_LM40UU", "E05_Topes_Superiores", "car360 carriage-bumper", 360, 0)
solve("A32_Barra_Lateral_R", "A33_Espuma_Y_Piel", "bar-foam", 0, 0)
solve("A32_Brazo_Yugo_R", "A33_Espuma_Y_Piel", "arm-foam", 0, 0)
solve("A32_Brazo_Yugo_R", "A33_Respaldo_Pala", "arm-backplate", 0, 0)
solve("A32_Bloque_Corona", "A33_Espuma_Y_Piel", "crown-foam", 0, 0)
solve("A31_Poste_Interior", "A33_Respaldo_Pala", "post-backplate", 0, 0)
solve("A32_Bloque_Corona", "A33_Respaldo_Pala", "crown-backplate", 0, 0)
solve("A32_Barra_Lateral_R", "A33_Respaldo_Pala", "bar-backplate", 0, 0)
solve("A31_Poste_Interior", "E01_Travesano_Superior", "post-crossbar", 0, 0)
solve("A33_Espuma_Y_Piel", "E01_Travesano_Superior", "pad0 foam-crossbar", 0, 0)
solve("A32_Brazo_Yugo_L", "E01_Travesano_Superior", "pad(-40) armL-crossbar", 0, -40)
solve("A21_Caja_Carrito", "E01_Travesano_Superior", "car360 carriage-crossbar", 360, 0)
solve("A31_Poste_Interior", "E01_Travesano_Superior", "pad(-120) post-crossbar", 0, -120)
solve("A22_Estructura_Asas", "E03_Refuerzos_Diagonales", "car0 handles-brace", 0, 0)
solve("A22_Estructura_Asas", "E03_Refuerzos_Diagonales", "car360 handles-brace", 360, 0)
solve("A21_Caja_Carrito", "E03_Refuerzos_Diagonales", "car0 carriage-brace", 0, 0)
sh.set("B20", "0"); sh.set("B21", "0"); doc.recompute()
json.dump(res, open(os.path.join(HERE, "clearances_result.json"), "w"), indent=1)
print("saved clearances_result.json")
