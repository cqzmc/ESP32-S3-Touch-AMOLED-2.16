"""Shared CadQuery / OpenCASCADE B-Rep modeling helpers for AnnieBaby Concept C v2.0 (6-part 0-support)."""
from pathlib import Path
import json
import math
import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
PARAMS = json.loads((ROOT / "cad" / "parameters.json").read_text(encoding="utf-8"))


def _rrect_wire(plane, wx, wh, r):
    r = min(r, wx / 2.0 - 0.05, wh / 2.0 - 0.05)
    sk = cq.Sketch().rect(wx, wh).vertices().fillet(r)
    face = sk._faces.Faces()[0]
    return face.outerWire().moved(cq.Location(plane))


def rrect_extrude_y(wx, wz, r, y0, length, cx=0.0, cz=0.0):
    if length < 0:
        y0 = y0 + length
        length = -length
    r = min(r, wx / 2.0 - 0.05, wz / 2.0 - 0.05)
    p = cq.Plane(origin=(cx, y0, cz), xDir=(1, 0, 0), normal=(0, 1, 0))
    sk = cq.Sketch().rect(wx, wz).vertices().fillet(r)
    return cq.Workplane(p).placeSketch(sk).extrude(length).val()


def rrect_extrude_z(wx, wy, r, z0, length, cx=0.0, cy=0.0):
    if length < 0:
        z0 = z0 + length
        length = -length
    r = min(r, wx / 2.0 - 0.05, wy / 2.0 - 0.05)
    p = cq.Plane(origin=(cx, cy, z0), xDir=(1, 0, 0), normal=(0, 0, 1))
    sk = cq.Sketch().rect(wx, wy).vertices().fillet(r)
    return cq.Workplane(p).placeSketch(sk).extrude(length).val()


def rrect_extrude_x(wy, wz, r, x0, length, cy=0.0, cz=0.0):
    if length < 0:
        x0 = x0 + length
        length = -length
    r = min(r, wy / 2.0 - 0.05, wz / 2.0 - 0.05)
    p = cq.Plane(origin=(x0, cy, cz), xDir=(0, 1, 0), normal=(1, 0, 0))
    sk = cq.Sketch().rect(wy, wz).vertices().fillet(r)
    return cq.Workplane(p).placeSketch(sk).extrude(length).val()


def rrect_loft_y(wx1, wz1, r1, y1, wx2, wz2, r2, y2, cx=0.0, cz=0.0):
    p1 = cq.Plane(origin=(cx, y1, cz), xDir=(1, 0, 0), normal=(0, 1, 0))
    p2 = cq.Plane(origin=(cx, y2, cz), xDir=(1, 0, 0), normal=(0, 1, 0))
    return cq.Solid.makeLoft([_rrect_wire(p1, wx1, wz1, r1), _rrect_wire(p2, wx2, wz2, r2)], ruled=True)


def rrect_loft_z(wx1, wy1, r1, z1, wx2, wy2, r2, z2, cx=0.0, cy=0.0):
    p1 = cq.Plane(origin=(cx, cy, z1), xDir=(1, 0, 0), normal=(0, 0, 1))
    p2 = cq.Plane(origin=(cx, cy, z2), xDir=(1, 0, 0), normal=(0, 0, 1))
    return cq.Solid.makeLoft([_rrect_wire(p1, wx1, wy1, r1), _rrect_wire(p2, wx2, wy2, r2)], ruled=True)


def stadium_extrude_z(wx, wy, z0, length, cx=0.0, cy=0.0):
    r = min(wx, wy) / 2.0 - 0.05
    return rrect_extrude_z(wx, wy, r, z0, length, cx=cx, cy=cy)


def stadium_extrude_x(wy, wz, x0, length, cy=0.0, cz=0.0):
    r = min(wy, wz) / 2.0 - 0.05
    return rrect_extrude_x(wy, wz, r, x0, length, cy=cy, cz=cz)


def teardrop_extrude_x(radius, x0, length, cy=0.0, cz=0.0, point_dir="+y"):
    """Self-supporting 45-degree teardrop bore along X (zero overhang when +Y or -Y is print UP!)."""
    if length < 0:
        x0 = x0 + length
        length = -length
    sgn = 1.0 if point_dir == "+y" else -1.0
    p = cq.Plane(origin=(x0, cy, cz), xDir=(0, 1, 0), normal=(1, 0, 0))
    c = cyl_x(x0, length, radius, cy=cy, cz=cz)
    # 45-degree tangent roof triangle pointing along sgn*Y
    d = radius * math.sqrt(2.0)
    k = radius / math.sqrt(2.0)
    tri = (
        cq.Workplane(p)
        .moveTo(0.0, 0.0)
        .lineTo(sgn * k, k)
        .lineTo(sgn * d, 0.0)
        .lineTo(sgn * k, -k)
        .close()
        .extrude(length)
        .val()
    )
    return c.fuse(tri).clean()


def teardrop_extrude_z(radius, z0, length, cx=0.0, cy=0.0, point_dir="+y"):
    """Self-supporting 45-degree teardrop bore along Z (zero overhang when +Y is print UP!)."""
    if length < 0:
        z0 = z0 + length
        length = -length
    sgn = 1.0 if point_dir == "+y" else -1.0
    p = cq.Plane(origin=(cx, cy, z0), xDir=(1, 0, 0), normal=(0, 0, 1))
    c = cyl_z(z0, length, radius, cx=cx, cy=cy)
    d = radius * math.sqrt(2.0)
    k = radius / math.sqrt(2.0)
    tri = (
        cq.Workplane(p)
        .moveTo(0.0, 0.0)
        .lineTo(k, sgn * k)
        .lineTo(0.0, sgn * d)
        .lineTo(-k, sgn * k)
        .close()
        .extrude(length)
        .val()
    )
    return c.fuse(tri).clean()


def pointed_arch_y(width_x, straight_h, peak_extra_h, y0, length, cx=0.0, z0=0.0):
    """Self-supporting 45-degree peaked Gothic/house arch extruded along +Y (ZERO overhang when +Z is UP!)."""
    if length < 0:
        y0 = y0 + length
        length = -length
    hw = width_x / 2.0
    peak_h = straight_h + max(peak_extra_h, hw)
    # Right-hand rule: normal=(0,1,0) x xDir=(-1,0,0) -> yDir=(0,0,+1) (UPWARD along +Z!)
    p = cq.Plane(origin=(cx, y0, z0), xDir=(-1, 0, 0), normal=(0, 1, 0))
    return (
        cq.Workplane(p)
        .moveTo(-hw, 0.0)
        .lineTo(hw, 0.0)
        .lineTo(hw, straight_h)
        .lineTo(0.0, peak_h)
        .lineTo(-hw, straight_h)
        .close()
        .extrude(length)
        .val()
    )


def box_xyz(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl_x(x0, length, radius, cy=0.0, cz=0.0):
    if length < 0:
        x0 = x0 + length
        length = -length
    return cq.Solid.makeCylinder(radius, length, cq.Vector(x0, cy, cz), cq.Vector(1, 0, 0))


def cyl_y(y0, length, radius, cx=0.0, cz=0.0):
    if length < 0:
        y0 = y0 + length
        length = -length
    return cq.Solid.makeCylinder(radius, length, cq.Vector(cx, y0, cz), cq.Vector(0, 1, 0))


def cyl_z(z0, length, radius, cx=0.0, cy=0.0):
    if length < 0:
        z0 = z0 + length
        length = -length
    return cq.Solid.makeCylinder(radius, length, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1))


def ellipsoid(rx, ry, rz, center=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0)):
    from OCP.gp import gp_GTrsf, gp_Mat, gp_XYZ
    from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform

    # CRITICAL: CadQuery Solid.makeSphere defaults to angleDegrees1=0 (a HEMISPHERE!). Always pass -90!
    sph = cq.Solid.makeSphere(1.0, angleDegrees1=-90.0, angleDegrees2=90.0)
    gtrsf = gp_GTrsf()
    gtrsf.SetVectorialPart(gp_Mat(rx, 0, 0, 0, ry, 0, 0, 0, rz))
    gtrsf.SetTranslationPart(gp_XYZ(0.0, 0.0, 0.0))
    scaled = cq.Shape.cast(BRepBuilderAPI_GTransform(sph.wrapped, gtrsf, True).Shape())
    if rot_deg[0]:
        scaled = scaled.rotate((0, 0, 0), (1, 0, 0), rot_deg[0])
    if rot_deg[1]:
        scaled = scaled.rotate((0, 0, 0), (0, 1, 0), rot_deg[1])
    if rot_deg[2]:
        scaled = scaled.rotate((0, 0, 0), (0, 0, 1), rot_deg[2])
    if any(center):
        scaled = scaled.translate(cq.Vector(*center))
    return scaled


def swept_capsule(p0, p1, r0, r1):
    v0 = cq.Vector(*p0)
    v1 = cq.Vector(*p1)
    dv = v1 - v0
    axis = dv.normalized()
    body = (
        cq.Solid.makeCylinder(r0, dv.Length, v0, axis)
        if abs(r0 - r1) < 1e-4
        else cq.Solid.makeCone(r0, r1, dv.Length, v0, axis)
    )
    return fuse_all([
        body,
        cq.Solid.makeSphere(r0, v0, angleDegrees1=-90.0, angleDegrees2=90.0),
        cq.Solid.makeSphere(r1, v1, angleDegrees1=-90.0, angleDegrees2=90.0),
    ])


def fuse_all(shapes):
    acc = shapes[0]
    for s in shapes[1:]:
        acc = acc.fuse(s)
    return acc.clean()


def make_factory_device_dummy():
    """Exact 46.0x22.5x46.0 mm R5.8 encased Waveshare unit + 3 protruding top button caps."""
    d = PARAMS["device"]
    cube = rrect_extrude_y(d["width_x"], d["height_z"], d["corner_radius_xz"], 0.0, d["depth_y"])
    parts = [cube]
    for bx in d["button_x_positions"]:
        parts.append(
            cyl_z(d["height_z"] / 2.0, d["button_protrusion_z"], d["button_cap_dia"] / 2.0, bx, d["button_y_from_front"])
        )
    return fuse_all(parts)


def shield_neck_prism_z(half_w, y_front, y_side_end, y_apex, apex_half_w, z0, length, r_front=2.4):
    """100% CLOSED 5-wall self-supporting shield key (45° rear roof along +Y -> 0 support & 0 rear slit!)."""
    if length < 0:
        z0 = z0 + length
        length = -length
    p = cq.Plane(origin=(0.0, 0.0, z0), xDir=(1, 0, 0), normal=(0, 0, 1))
    # Soft 45° front-corner chamfers (r_front) for smooth mating & zero sharp stress points
    f = min(r_front, half_w - 1.0)
    return (
        cq.Workplane(p)
        .moveTo(-half_w + f, y_front)
        .lineTo(half_w - f, y_front)
        .lineTo(half_w, y_front + f)
        .lineTo(half_w, y_side_end)
        .lineTo(apex_half_w, y_apex)
        .lineTo(-apex_half_w, y_apex)
        .lineTo(-half_w, y_side_end)
        .lineTo(-half_w, y_front + f)
        .close()
        .extrude(length)
        .val()
    )


def head_to_world(shape):
    """Place head-local shape onto the balanced 6-deg upward-tilted body neck seat (centered CG!)."""
    tilt = PARAMS["head"]["tilt_deg"]
    neck_z = PARAMS["body"]["neck_z_top"]
    head_y = PARAMS["body"].get("head_world_y", -1.5)
    neck_y = PARAMS["head"]["neck_y"]
    out_h = PARAMS["head"]["outer_z"]
    # Head bottom center (0, neck_y, -out_h/2) maps to world (0, head_y, neck_z)
    s = shape.translate(cq.Vector(0.0, -neck_y, out_h / 2.0))
    s = s.rotate((0, 0, 0), (1, 0, 0), -tilt)
    s = s.translate(cq.Vector(0.0, head_y, neck_z))
    return s


def orient_for_print(shape, rot_axes=()):
    """Rotate part into its 0-support print orientation and ground EXACT mesh Z_min to 0.0000 mm."""
    s = shape
    for axis, deg in rot_axes:
        s = s.rotate((0, 0, 0), axis, deg)
    verts, _ = s.tessellate(0.08, 0.15)
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    return s.translate(cq.Vector(-(min(xs) + max(xs)) / 2.0, -(min(ys) + max(ys)) / 2.0, -min(zs)))
