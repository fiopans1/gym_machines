# -*- coding: utf-8 -*-
"""Helpers for the parametric FreeCAD build of the LR-60 / L7YX linear T-bar row."""
import math
import os
import FreeCAD as App
import Part
from FreeCAD import Vector

# ----------------------------------------------------------------------------
# Global rail frame (all dimensions in mm)
#   +X world : towards the footplate / user
#   +Y world : machine left (looking from rear)
#   +Z world : up
#   s        : along the 60 deg rail, up-slope towards the user
#   m        : rail normal, +m points towards the user (+X,-Z)
# ----------------------------------------------------------------------------
ALPHA_DEG = 60.0
ALPHA = math.radians(ALPHA_DEG)
CA, SA = math.cos(ALPHA), math.sin(ALPHA)
U = Vector(CA, 0.0, SA)            # up-slope unit vector
MV = Vector(SA, 0.0, -CA)          # rail normal towards user / footplate
EY = Vector(0.0, 1.0, 0.0)
RAIL_ORIGIN = Vector(0.0, 0.0, 0.0)

# Matrix mapping rail-local (x=s, y=m, z=lateral Y) to world (X, Y, Z)
R_LOCAL = App.Matrix(
    U.x, MV.x, 0.0, 0.0,
    U.y, MV.y, 1.0, 0.0,
    U.z, MV.z, 0.0, 0.0,
    0.0, 0.0, 0.0, 1.0,
)

FONT_BOLD = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-B.ttf"
FONT_MED = "/Applications/FreeCAD.app/Contents/Resources/fonts/Ubuntu-M.ttf"
FONT_MONO = "/Applications/FreeCAD.app/Contents/Resources/fonts/SourceCodePro-Bold.ttf"


def V(x, y, z):
    return Vector(x, y, z)


def rp(s, m=0.0, y=0.0):
    """Point on the rail frame -> world."""
    return Vector(CA * s + SA * m, y, SA * s - CA * m)


def rxf(shape):
    """Transform a rail-local shape (s, m, lateral) to world coordinates."""
    return shape.transformGeometry(R_LOCAL)


def local_to_world(shape, xaxis, yaxis, zaxis, origin):
    """Place a shape built in local coordinates using the given axes/origin."""
    xa = Vector(xaxis); ya = Vector(yaxis); za = Vector(zaxis)
    if xa.Length > 0: xa.normalize()
    if ya.Length > 0: ya.normalize()
    if za.Length > 0: za.normalize()
    M = App.Matrix(
        xa.x, ya.x, za.x, origin.x,
        xa.y, ya.y, za.y, origin.y,
        xa.z, ya.z, za.z, origin.z,
        0.0, 0.0, 0.0, 1.0,
    )
    return shape.transformGeometry(M)


def basis_from_z(zdir, xhint=None):
    """Return right-handed (x,y,z) unit axes with z along zdir."""
    z = Vector(zdir); z.normalize()
    if xhint is None:
        xhint = Vector(1, 0, 0) if abs(z.x) < 0.9 else Vector(0, 1, 0)
    x = Vector(xhint) - z * Vector(xhint).dot(z)
    if x.Length < 1e-6:
        xhint = Vector(0, 1, 0) if abs(z.y) < 0.9 else Vector(0, 0, 1)
        x = Vector(xhint) - z * Vector(xhint).dot(z)
    x.normalize()
    y = z.cross(x)
    y.normalize()
    return x, y, z


def axis_placement(shape, origin, zdir, xhint=None):
    x, y, z = basis_from_z(zdir, xhint)
    return local_to_world(shape, x, y, z, Vector(origin))


# ----------------------------------------------------------------------------
# Primitive solids
# ----------------------------------------------------------------------------
def make_box(x0, x1, y0, y1, z0, z1):
    b = Part.makeBox(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    b.translate(Vector(x0, y0, z0))
    return b


def make_cyl(p0, p1, r, segs=48):
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.Length
    if L < 1e-9:
        raise ValueError("Zero-length cylinder")
    return Part.makeCylinder(r, L, p0, d, 360.0)


def make_cyl_dir(p0, direction, r, length):
    d = Vector(direction); d.normalize()
    return Part.makeCylinder(r, length, Vector(p0), d)


def make_ring(p0, direction, r_out, r_in, length):
    outer = make_cyl_dir(p0, direction, r_out, length)
    d = Vector(direction); d.normalize()
    inner = make_cyl_dir(Vector(p0) - d * 1.0, direction, r_in, length + 2.0)
    return outer.cut(inner)


def make_hex_prism(origin, zdir, across_flats, height, xhint=None):
    """Hexagonal prism starting at origin extending along zdir."""
    x, y, z = basis_from_z(zdir, xhint)
    r = across_flats / math.sqrt(3.0)  # circumradius
    pts = []
    for k in range(6):
        a = math.radians(60 * k + 30)
        pts.append(Vector(r * math.cos(a), r * math.sin(a), 0.0))
    wire = Part.makePolygon(pts + [pts[0]])
    face = Part.Face(wire)
    sol = face.extrude(Vector(0, 0, height))
    return local_to_world(sol, x, y, z, Vector(origin))


def make_hex_bolt(pos, direction, d, head_h=None, washer=True, washer_d=None, washer_t=2.0):
    """Hex head bolt (approximate visual) starting at pos, pointing along direction."""
    if head_h is None:
        head_h = 0.65 * d
    direction = Vector(direction); direction.normalize()
    p = Vector(pos)
    parts = []
    if washer:
        wd = washer_d if washer_d else 1.9 * d
        parts.append(make_cyl_dir(p, direction, wd / 2.0, washer_t))
        p = p + direction * washer_t
    parts.append(make_hex_prism(p, direction, 1.6 * d, head_h))
    res = parts[0]
    for q in parts[1:]:
        res = res.fuse(q)
    return res


def make_button_bolt(pos, direction, d, h=4.0):
    """Socket-head cap screw visual: cylindrical head with chamfer + hex socket recess."""
    direction = Vector(direction); direction.normalize()
    p = Vector(pos)
    head = make_cyl_dir(p, direction, d * 0.5, h)
    # small chamfer at outer rim: subtract a cone? keep simple torus-like bevel
    sock = make_hex_prism(p + direction * (h - 0.55 * d * 0.5), direction, d * 0.55, d + 1.0)
    try:
        head = head.cut(sock)
    except Exception:
        pass
    return head


def make_hex_socket(pos, direction, d, depth=None):
    """Hex recess cutter for pockets (centred at pos, cutting along -direction)."""
    if depth is None:
        depth = 0.6 * d
    # build hex prism backwards along -direction
    return make_hex_prism(Vector(pos) - Vector(direction).normalize() * depth, direction, d * 0.9, depth + 1.0)


# ----------------------------------------------------------------------------
# Rounded plates, boxes, RHS tubes
# ----------------------------------------------------------------------------
def rounded_plate(w, h, t, r=10.0, r_edge=0.0):
    """Plate in local XY, centred at (0,0), thickness t along +Z, corners radius r."""
    b = Part.makeBox(w, h, t)
    b.translate(Vector(-w / 2.0, -h / 2.0, 0.0))
    if r and r > 0.01:
        rr = min(r, min(w, h) / 2.0 - 0.05)
        edges = [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        try:
            b = b.makeFillet(rr, edges)
        except Exception:
            pass
    if r_edge and r_edge > 0.01:
        # round the top/bottom perimeter if requested
        for zsel in (0.0, t):
            edges = [e for e in b.Edges if abs(e.BoundBox.ZMin - zsel) < 0.05 and abs(e.BoundBox.ZMax - zsel) < 0.05]
            try:
                b = b.makeFillet(max(0.2, min(r_edge, t / 2.0 - 0.05)), edges)
            except Exception:
                pass
    return b


def rounded_box(sx, sy, sz, r=8.0):
    """Rounded box local centred in X,Y, from z=0..sz; fillets on edges parallel to Z."""
    return rounded_plate(sx, sy, sz, r)


def fillet_edges(shape, radius, selector=None):
    try:
        edges = shape.Edges if selector is None else [e for e in shape.Edges if selector(e)]
        if not edges:
            return shape
        return shape.makeFillet(radius, edges)
    except Exception as exc:
        print("  fillet skipped:", exc)
        return shape


def chamfer_edges(shape, dist, selector=None):
    try:
        edges = shape.Edges if selector is None else [e for e in shape.Edges if selector(e)]
        if not edges:
            return shape
        return shape.makeChamfer(dist, edges)
    except Exception as exc:
        print("  chamfer skipped:", exc)
        return shape


def rhs_along(p0, p1, width, height, wall=3.0, xhint=None, fillet=1.5, hollow=True, closed_ends=False):
    """Hollow rectangular tube from p0 to p1.
    width is along local x (xhint, projected), height along local y.
    closed_ends=True leaves solid end caps of 'wall' thickness at both tube ends."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.Length
    x, y, z = basis_from_z(d, xhint)
    outer = Part.makeBox(width, height, L)
    outer.translate(Vector(-width / 2.0, -height / 2.0, 0.0))
    if fillet and fillet > 0:
        # round only the four long edges for a nice tube look
        ledges = [e for e in outer.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.9]
        try:
            outer = outer.makeFillet(min(fillet, wall * 0.45), ledges)
        except Exception:
            pass
    if hollow and wall > 0:
        if closed_ends:
            inner = Part.makeBox(width - 2 * wall, height - 2 * wall, L - 2.0 * wall)
            inner.translate(Vector(-width / 2.0 + wall, -height / 2.0 + wall, wall))
        else:
            inner = Part.makeBox(width - 2 * wall, height - 2 * wall, L + 2.0)
            inner.translate(Vector(-width / 2.0 + wall, -height / 2.0 + wall, -1.0))
        try:
            outer = outer.cut(inner)
        except Exception as exc:
            print("  RHS inner cut failed:", exc)
    return local_to_world(outer, x, y, z, p0)


def plate_local_xz(points_xz, thickness, y_center=0.0):
    """Extrude polygon given in XZ plane (world aligned) along Y, centred at y_center."""
    pts = [Vector(x, 0.0, z) for x, z in points_xz]
    wire = Part.makePolygon(pts + [pts[0]])
    face = Part.Face(wire)
    sol = face.extrude(Vector(0, thickness, 0))
    sol.translate(Vector(0, y_center - thickness / 2.0, 0))
    return sol


def plate_local_rail_sm(points_sm, thickness, y_center=0.0):
    """Extrude polygon given in rail (s,m) coordinates along lateral Y, centred y_center."""
    pts = [Vector(s, m, -thickness / 2.0) for s, m in points_sm]
    wire = Part.makePolygon(pts + [pts[0]])
    face = Part.Face(wire)
    sol = face.extrude(Vector(0, 0, thickness))
    sol.translate(Vector(0, 0, y_center))
    return rxf(sol)


def capsule_slot_tool(cx, cy, length, width, z0, z1):
    """Obround through-cutter in XY plane from z0..z1."""
    r = width / 2.0
    half = max(0.0, length / 2.0 - r)
    boxes = make_box(cx - half, cx + half, cy - r, cy + r, z0, z1)
    c1 = make_cyl(Vector(cx - half, cy, z0), Vector(cx - half, cy, z1), r)
    c2 = make_cyl(Vector(cx + half, cy, z0), Vector(cx + half, cy, z1), r)
    return boxes.fuse([c1, c2])


# ----------------------------------------------------------------------------
# Sweeps, rounded poly-lines, springs
# ----------------------------------------------------------------------------
def _rounded_path(pts, radius):
    pts = [Vector(*p) if not isinstance(p, Vector) else p for p in pts]
    n = len(pts)
    rmax = radius
    # compute max feasible radius across corners
    for i in range(1, n - 1):
        p_prev, p, p_next = pts[i - 1], pts[i], pts[i + 1]
        v1 = (p_prev - p); v2 = (p_next - p)
        if v1.Length < 1e-9 or v2.Length < 1e-9:
            continue
        v1.normalize(); v2.normalize()
        ang = math.acos(max(-1.0, min(1.0, v1.dot(v2))))
        if ang < 1e-4:
            continue
        half = ang / 2.0
        dmax = 0.46 * min((p_prev - p).Length, (p_next - p).Length)
        rmax = min(rmax, dmax * math.tan(half))
    r = max(0.5, rmax)
    edges = []
    cur = pts[0]
    for i in range(1, n - 1):
        p_prev, p, p_next = pts[i - 1], pts[i], pts[i + 1]
        v1 = p_prev - p; v2 = p_next - p
        L1, L2 = v1.Length, v2.Length
        if L1 < 1e-9 or L2 < 1e-9:
            continue
        v1.normalize(); v2.normalize()
        ang = math.acos(max(-1.0, min(1.0, v1.dot(v2))))
        if ang < 1e-4:
            if (p - cur).Length > 1e-6:
                edges.append(Part.LineSegment(cur, p).toShape())
            cur = p
            continue
        d = r / math.tan(ang / 2.0)
        d = min(d, 0.48 * L1, 0.48 * L2)
        t1 = p + v1 * d
        t2 = p + v2 * d
        if (t1 - cur).Length > 1e-6:
            edges.append(Part.LineSegment(cur, t1).toShape())
        bis = v1 + v2; bis.normalize()
        rc = d / math.tan(ang / 2.0) if math.tan(ang / 2.0) > 1e-9 else r
        mid = p + bis * (rc / math.sin(ang / 2.0))
        try:
            edges.append(Part.Arc(t1, mid, t2).toShape())
        except Exception:
            edges.append(Part.LineSegment(t1, t2).toShape())
        cur = t2
    edges.append(Part.LineSegment(cur, pts[-1]).toShape())
    return Part.Wire(edges)


def sweep_tube(points, bend_radius=30.0, tube_r=12.0, make_solid=True):
    """Sweep a circular profile of radius tube_r along a rounded polyline (bend_radius)."""
    path = _rounded_path(points, bend_radius)
    e0 = path.Edges[0]
    start = e0.valueAt(e0.FirstParameter)
    tan = e0.tangentAt(e0.FirstParameter)
    prof = Part.Wire([Part.makeCircle(tube_r, start, tan)])
    ps = Part.BRepOffsetAPI.MakePipeShell(path)
    ps.add(prof, False, False)
    ps.build()
    if make_solid:
        try:
            ps.makeSolid()
        except Exception:
            pass
    sh = ps.shape()
    if sh.Volume < 0:
        sh.reverse()
    return sh


def make_spring(p0, p1, mean_r, wire_r, coils=5.0, end_rings=True):
    """Helical compression spring from p0 to p1 (straight axis)."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.Length
    # helix of the centreline with closed/ground-ish ends
    active_L = L - 2 * wire_r
    pitch = active_L / max(1.0, coils)
    helix = Part.makeHelix(pitch, active_L, mean_r, 0, False)
    # profile at helix start (helix starts at (mean_r,0,0) heading +Y)
    prof = Part.Wire([Part.makeCircle(wire_r, Vector(mean_r, 0, 0), Vector(0, 1, 0))])
    try:
        ps = Part.BRepOffsetAPI.MakePipeShell(Part.Wire(helix.Edges))
        ps.add(prof, False, False)
        ps.build(); ps.makeSolid()
        body = ps.shape()
        if body.Volume < 0:
            body.reverse()
    except Exception as exc:
        print("  spring sweep failed, using torus stack:", exc)
        body = None
    parts = []
    if body is not None and body.isValid() and body.Volume > 1:
        parts.append(body)
    else:
        for i in range(int(coils) + 2):
            parts.append(Part.makeTorus(mean_r, wire_r, Vector(0, 0, wire_r + i * (L - 2 * wire_r) / (coils + 1))))
    # end caps/rings (ground ends)
    if end_rings:
        parts.append(Part.makeTorus(mean_r, wire_r, Vector(0, 0, 0.0)))
        parts.append(Part.makeTorus(mean_r, wire_r, Vector(0, 0, L)))
    body = parts[0]
    for q in parts[1:]:
        try:
            body = body.fuse(q)
        except Exception:
            pass
    # helix built along +Z from z=0; we need centreline to span 0..L
    body.translate(Vector(0, 0, 0.0))
    x, y, z = basis_from_z(d)
    return local_to_world(body, x, y, z, p0)


# ----------------------------------------------------------------------------
# Text, misc
# ----------------------------------------------------------------------------
def text_solid(text, size, thickness, font=FONT_BOLD, tracking=1.0):
    import Draft
    td = App.newDocument("_txt_tmp")
    try:
        ss = Draft.makeShapeString(String=text, FontFile=font, Size=size, Tracking=tracking)
        sh = ss.Shape.copy()
        sh = sh.extrude(Vector(0, 0, thickness))
        return sh
    finally:
        App.closeDocument(td.Name)


def fuse_all(shapes):
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        return None
    res = shapes[0]
    for q in shapes[1:]:
        try:
            res = res.fuse(q)
        except Exception as exc:
            print("  fuse failed:", exc)
    try:
        res = res.removeSplitter()
    except Exception:
        pass
    return res


def cut_safe(base, tools):
    if not tools:
        return base
    tool = tools[0] if len(tools) == 1 else fuse_all(tools)
    return base.cut(tool)
