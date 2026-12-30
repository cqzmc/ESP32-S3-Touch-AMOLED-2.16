"""Seated hoodie in assembly coordinates. Outer faces carry the print colours."""
import math
from dataclasses import dataclass

import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge
from OCP.Geom import Geom_BSplineSurface
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array1OfInteger, TColStd_Array1OfReal
from OCP.gp import gp_Pnt
from OCP.TopTools import TopTools_ListOfShape

from common import PARAMS, box_xyz

SOLE_JOINT = PARAMS["body"]["sole_joint"]
_BOOT_ROWS = [
    (-9.2, 5.8, 5.8), (-7.8, 7.35, 7.4), (-4.2, 8.15, 8.65),
    (.4, 8.18, 8.9), (2.8, 7.85, 8.36), (3.8, 7.41, 7.9), (4.5, 6.4, 6.94),
]
_SOLE_ROWS = [
    (3.6, 6.73, 7.3), (4.3, 7.4, 7.98), (5.4, 7.52, 8.03),
    (6.6, 7.19, 7.7), (7.32, 6.5, 7.04), (7.65, 5.73, 6.18),
]


def to_shoe_world(shape, side):
    """Map shoe-local coordinates (+Z outward along shoe axis, +Y ~up, +X horizontal) to world."""
    return (
        shape.rotate((0, 0, 0), (1, 0, 0), 76)
        .rotate((0, 0, 0), (0, 0, 1), 26 * side)
        .translate((23.3 * side, -17, 6.1))
    )


def from_shoe_world(shape, side):
    """Inverse of `to_shoe_world`."""
    return (
        shape.translate((-23.3 * side, 17, -6.1))
        .rotate((0, 0, 0), (0, 0, 1), -26 * side)
        .rotate((0, 0, 0), (1, 0, 0), -76)
    )


def _taper_hw_neck(y):
    j = SOLE_JOINT
    t = (y - j["tenon_y0"]) / (j["tenon_y1"] - j["tenon_y0"])
    return j["hw_neck_bot"] + (j["hw_neck_top"] - j["hw_neck_bot"]) * t


def _dovetail_wire(y, hw_n, hw_h, z0, z_neck, z_flare, z_top, tip_chamfer=0.0):
    if tip_chamfer > 0:
        pts = [
            (-hw_n, z0), (hw_n, z0), (hw_n, z_neck), (hw_h, z_flare),
            (hw_h, z_top - tip_chamfer), (hw_h - tip_chamfer, z_top),
            (-(hw_h - tip_chamfer), z_top), (-hw_h, z_top - tip_chamfer),
            (-hw_h, z_flare), (-hw_n, z_neck),
        ]
    else:
        pts = [
            (-hw_n, z0), (hw_n, z0), (hw_n, z_neck), (hw_h, z_flare),
            (hw_h, z_top), (-hw_h, z_top), (-hw_h, z_flare), (-hw_n, z_neck),
        ]
    vecs = [cq.Vector(px, y, pz) for px, pz in pts]
    return cq.Wire.assembleEdges([cq.Edge.makeLine(vecs[i], vecs[(i + 1) % len(vecs)]) for i in range(len(vecs))])


def build_boot_tenon_local():
    """Self-supporting tapered dovetail tenon with subtle tactile detent ridge on the boot face."""
    j = SOLE_JOINT
    rib_bump = j["clr_side"] - j["rib_clear_at_seat"]
    sections = [
        (j["tenon_y0"], 0.0),
        (j["rib_y_mid"] - j["rib_y_half"], 0.0),
        (j["rib_y_mid"], rib_bump),
        (j["rib_y_mid"] + j["rib_y_half"], 0.0),
        (j["tenon_y1"], 0.0),
    ]
    wires = [
        _dovetail_wire(
            y, _taper_hw_neck(y), _taper_hw_neck(y) + j["flare_dx"] + bump,
            j["tenon_z0"], j["tenon_z_neck"], j["tenon_z_flare"], j["tenon_z_top"],
            tip_chamfer=j["tenon_tip_chamfer"],
        )
        for y, bump in sections
    ]
    raw = cq.Solid.makeLoft(wires, ruled=True)
    # 42-deg-from-vertical bottom ramp in world space (~34 deg above +z_l) -> 0 support & 0 islands.
    slope = math.tan(math.radians(j["tenon_bottom_slope_deg"]))
    z_a, z_b = j["z_boot_face"] - 0.5, j["tenon_z_top"] + 1.0
    y_a = j["tenon_y0"] + slope * (z_a - j["z_boot_face"])
    y_b = j["tenon_y0"] + slope * (z_b - j["z_boot_face"])
    pts = [(y_a, z_a), (y_b, z_b), (-10.0, z_b), (-10.0, z_a)]
    vecs = [cq.Vector(-10.0, py, pz) for py, pz in pts]
    face = cq.Face.makeFromWires(cq.Wire.assembleEdges([cq.Edge.makeLine(vecs[i], vecs[(i + 1) % 4]) for i in range(4)]))
    cutter = cq.Solid.extrudeLinear(face, cq.Vector(20.0, 0.0, 0.0))
    return raw.cut(cutter).clean()


def build_sole_pocket_local():
    """Single-loft hidden drop-in keyhole dovetail pocket cut into the flat back of each cyan sole."""
    j = SOLE_JOINT

    def hw_n_lock(y):
        return _taper_hw_neck(y) + j["clr_side"]

    z_p0 = j["z_sole_back"] - 0.50
    z_p_neck = j["tenon_z_neck"] - j["clr_z_lip"]
    z_p_flare = z_p_neck + j["flare_dx"]
    z_p_top = j["tenon_z_top"] + j["clr_z_tip"]

    hw_ent_wide = j["hw_neck_bot"] + j["flare_dx"] + 0.18
    hw_ent_tail = j["hw_neck_bot"] + 0.22
    y_ent_bot = j["tenon_y0"] - j["slide_stroke"] - 0.18
    y_ent_mid = j["entry_y_mid"]
    y_lock_0 = j["lock_y_start"]
    y_trans = j["lock_y_transition"]
    y_lock_1 = j["tenon_y1"] + 0.12

    w0 = _dovetail_wire(y_ent_bot, hw_ent_tail, hw_ent_tail, z_p0, z_p_neck, j["z_sole_back"] + 0.90, j["z_sole_back"] + 1.15)
    w1 = _dovetail_wire(y_ent_mid, hw_ent_wide, hw_ent_wide, z_p0, z_p_neck, z_p_flare, z_p_top)
    w2 = _dovetail_wire(y_lock_0, hw_ent_wide, hw_ent_wide, z_p0, z_p_neck, z_p_flare, z_p_top)
    w3 = _dovetail_wire(y_trans, hw_n_lock(y_trans), hw_n_lock(y_trans) + j["flare_dx"], z_p0, z_p_neck, z_p_flare, z_p_top)
    w4 = _dovetail_wire(y_lock_1, hw_n_lock(y_lock_1), hw_n_lock(y_lock_1) + j["flare_dx"], z_p0, z_p_neck, z_p_flare, z_p_top)
    return cq.Solid.makeLoft([w0, w1, w2, w3, w4], ruled=True)


def build_shoe_sole_local(with_pocket=True):
    """Symmetric cyan shoe sole in shoe-local coordinates (flat back at z_sole_back, +0.15 mm floor clearance)."""
    j = SOLE_JOINT
    raw = _ellipses([(z, 0, 0, x, y) for z, x, y in _SOLE_ROWS])
    raw = raw.cut(box_xyz(-20, 20, -20, 20, -20, j["z_sole_back"]))
    sole_w = to_shoe_world(raw, 1).cut(box_xyz(-50, 50, -50, 50, -20, j["sole_floor_clearance"]))
    sole_l = from_shoe_world(sole_w, 1)
    if with_pocket:
        sole_l = sole_l.cut(build_sole_pocket_local())
    return sole_l.clean()


def build_shoe_sole_world(side):
    """Return left (`side=-1`) or right (`side=+1`) detachable cyan shoe sole in world coordinates."""
    return to_shoe_world(build_shoe_sole_local(with_pocket=True), side)


def build_shoe_sole_print():
    """Return shoe sole grounded flat on its back face (`Z_min = 0.0000 mm`, curved visible dome UP)."""
    sole_l = build_shoe_sole_local(with_pocket=True)
    shifted = sole_l.translate((0.0, 0.0, -SOLE_JOINT["z_sole_back"]))
    verts, _ = shifted.tessellate(0.08, 0.15)
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    return shifted.translate(cq.Vector(-(min(xs) + max(xs)) / 2.0, -(min(ys) + max(ys)) / 2.0, -min(zs)))


@dataclass
class Panel:
    shape: cq.Shape
    colors: dict

    @classmethod
    def solid(cls, shape, color="charcoal"):
        return cls(shape, {f: color for f in shape.Faces()} if color != "charcoal" else {})

    def combine(self, *tools, remove=False):
        # Carry the OCC face history through trims. This keeps painted boundaries
        # on the very same triangulation as the single material print.
        op = BRepAlgoAPI_Cut() if remove else BRepAlgoAPI_Fuse()
        args, cutters = TopTools_ListOfShape(), TopTools_ListOfShape()
        args.Append(self.shape.wrapped)
        for t in tools:
            cutters.Append(t.shape.wrapped)
        op.SetArguments(args)
        op.SetTools(cutters)
        op.SetFuzzyValue(1.e-5)
        op.SetRunParallel(False)
        op.Build()
        if not op.IsDone():
            raise ValueError("Hoodie Boolean failed")
        result = cq.Shape.cast(op.Shape())
        faces = set(result.Faces())
        colors = {}
        for part in (self, *tools):
            for face, color in part.colors.items():
                if face in faces:
                    colors[face] = color
                for fragment in op.Modified(face.wrapped):
                    f = cq.Shape.cast(fragment)
                    if f in faces:
                        colors[f] = color
        return Panel(result, colors)


def _array(cls, values):
    result = cls(1, len(values))
    for i, value in enumerate(values, 1):
        result.SetValue(i, value)
    return result


def _loft(rings):
    """Use ordered section controls instead of interpolating through tight turns.

    Periodic cubic rings have no radial seam. Clamped longitudinal B-splines
    stay inside the control hull at the cuffs, sole edges and rear corners.
    """
    m, n = len(rings[0]), len(rings)
    poles = TColgp_Array2OfPnt(1, m, 1, n)
    for j, ring in enumerate(rings, 1):
        for i, xyz in enumerate(ring, 1):
            poles.SetValue(i, j, gp_Pnt(*xyz))
    surf = Geom_BSplineSurface(
        poles, _array(TColStd_Array1OfReal, range(m+1)),
        _array(TColStd_Array1OfReal, range(n-2)),
        _array(TColStd_Array1OfInteger, [1]*(m+1)),
        _array(TColStd_Array1OfInteger, [4]+[1]*(n-4)+[4]), 3, 3, True, False)
    sides = []
    caps = [[], []]
    for k in range(4):
        patch = surf.Copy()
        patch.Segment(k*m/4, (k+1)*m/4, 0, n-3)
        sides.append(cq.Face(BRepBuilderAPI_MakeFace(patch, 1.e-7).Face()))
        for edges, end in zip(caps, (0, n-3)):
            edges.append(cq.Edge(BRepBuilderAPI_MakeEdge(patch.VIso(end)).Edge()))
    ends = [cq.Face.makeFromWires(cq.Wire.assembleEdges(edges)) for edges in caps]
    solid = cq.Solid.makeSolid(cq.Shell.makeShell([*sides, *ends]))
    if solid.Volume() <= 0:
        solid = cq.Solid(solid.wrapped.Reversed())
    return solid


def _ring(x, y, z, rx, ry, count=16):
    scale = 3/(2+math.cos(math.tau/count))
    return [(x+scale*rx*math.cos(math.tau*i/count),
             y+scale*ry*math.sin(math.tau*i/count), z) for i in range(count)]


def _ellipses(rows, rotations=(), origin=(0, 0, 0)):
    shape = _loft([_ring(x, y, z, rx, ry)
                   for z, x, y, rx, ry in rows])
    for axis, angle in rotations:
        shape = shape.rotate((0, 0, 0), axis, angle)
    return shape.translate(origin)


def _seat():
    # The low superellipse expands the rear corners of the contact patch.
    # Sample by radial angle, avoiding long spline spans at the axes.
    wires = []
    for z, rx, front, rear in [
        (-.65, 26.0, -13.2, 34.8), (.9, 26.95, -14.1, 35.85),
        (3, 27.05, -14.4, 36), (6, 26.48, -14.6, 35.4),
        (9.5, 24.7, -14.1, 33.2), (12.3, 22.5, -12.8, 31),
        (14.6, 19.5, -10.6, 28.2), (16.8, 15.2, -9, 22), (17.5, 11, -7, 18)
    ]:
        cy, ry = (front + rear) / 2, (rear - front) / 2
        points = []
        for i in range(32):
            a = i * math.pi / 16
            u, v = math.cos(a), math.sin(a)
            p = .42 + .41 * (1 - (1 - max(0, min(1, z / 12))) ** 1.55)
            n = 2 / (p if v > 0 else .87)
            scale = (abs(u)**n + abs(v)**n)**(-1/n)
            points.append((rx*u*scale, cy+ry*v*scale, z))
        wires.append(points)
    return _loft(wires)


def _hood():
    # Symmetric scarf sweep. Oblique sections meet at a V under the chin.
    path = [(0, 18.2, 31.65, 3.45), (8.2, 16.1, 32.9, 3.55),
            (14.45, 10, 35, 3.35), (15.75, 2, 36.1, 3.2),
            (14, -7.2, 36.3, 3.15), (9.3, -12.8, 35.6, 2.9),
            (4.5, -15.35, 33.8, 2.7), (1.2, -15.85, 31.1, 2.4),
            (0, -15.8, 30.4, 1.85)]
    wires = []
    for i, (x, y, z, r) in enumerate(path):
        before, after = path[max(i-1, 0)], path[min(i+1, len(path)-1)]
        axis = (after[0]-before[0], after[1]-before[1], 0) if i else (1, 0, 0)
        if i == len(path)-1:
            axis = (-1, 0, 0)
        plane = cq.Plane((x, y, z), xDir=(0, 0, 1), normal=axis)
        wires.append([plane.toWorldCoords(pt).toTuple() for pt in _ring(0, 0, 0, r*1.05, r)])
    right = _loft(wires)
    hood = right.fuse(right.mirror("YZ"))
    assert hood.isValid() and len(hood.Solids()) == 1
    return hood


def _side(s):
    def arm(rows):
        return _ellipses([(z, x*s, 0, rx, ry) for z, x, rx, ry in rows],
                         [((1, 0, 0), -32), ((0, 1, 0), 17*s)], (11.4*s, -13.4, 17.2))

    def shoe(rows):
        return _ellipses([(z, 0, 0, x, y) for z, x, y in rows],
                         [((1, 0, 0), 76), ((0, 0, 1), 26*s)], (23.3*s, -17, 6.1))

    # Widen the planted heel without increasing the outside span.
    # Trim the front face cleanly at z_boot_face and fuse the hidden self-supporting dovetail tenon.
    boot_local = _ellipses([(z, 0, 0, x, y) for z, x, y in _BOOT_ROWS]).cut(
        box_xyz(-20, 20, -20, 20, SOLE_JOINT["z_boot_face"], 20)
    ).fuse(build_boot_tenon_local()).clean()
    boot = to_shoe_world(boot_local, s)
    leg = _ellipses([(-7, 0, 0, 6.1, 6), (-3.9, 0, 0, 8, 7.95),
                     (1, 0, 0, 8.28, 8.61), (6, -.3*s, .65, 8.94, 9.43),
                     (11, -s, .65, 9.05, 9.39), (16, -1.7*s, 1.2, 8.25, 7.75),
                     (22, -2*s, 1.3, 6.8, 6.5)],
                    [((1, 0, 0), -90), ((0, 0, 1), 34*s)], (20.35*s, -13, 6.3))
    upper = arm([(-.5, 0, 6.7, 6.95), (.1, 0, 7.3, 7.4), (1.2, .1, 7.48, 7.58),
                 (6, 1.45, 7.05, 7.62), (11, 1.65, 6.75, 7.3), (15, 1.15, 5.25, 5.95),
                 (17, 0, 3.35, 3.6), (17.8, 0, .7, 1)])
    sleeve = arm([(-14, -.2, 4.95, 4.8), (-12.2, -.25, 6.15, 6.1),
                  (-9.8, -.25, 6.79, 6.82), (-6.4, -.17, 6.88, 7.04),
                  (-1, 0, 6.72, 7), (1.3, 0, 6.35, 6.3)])
    cuff = arm([(-15.8, 0, 4.95, 4.8), (-15.35, 0, 5.52, 5.36),
                (-14.65, 0, 5.75, 5.55), (-12.85, 0, 5.95, 5.97), (-12.2, 0, 5.44, 5.35)])
    hand = _ellipses([(-.5, 6.65*s, -21.95, 4.35, 4.42), (1.1, 6.6*s, -22.3, 5.04, 4.8),
                      (3, 6.6*s, -22.1, 5.18, 5.18), (4.7, 6.6*s, -21.8, 5.07, 4.88),
                      (6.85, 6.85*s, -21.5, 4.15, 4.2), (7.5, 6.85*s, -21.2, 2.85, 3)])
    # Concealed web behind each wrist carries the underside to the build plate.
    web = _ellipses([(-.6, 10*s, -16.9, 5, 6.1), (3, 10.1*s, -17.3, 5.45, 6.3),
                     (7, 10.7*s, -16.9, 5.7, 6.2), (10.5, 11*s, -15, 5.6, 6),
                     (16.5, 12*s, -10, 5, 5.8)])
    cord = _ellipses([(24.1, 4.25*s, -13.6, .54, .5), (25.6, 4.25*s, -15, 1, 1.05),
                      (27.7, 4.45*s, -15.5, .99, 1.1), (30, 4.1*s, -16.3, 1, 1.1),
                      (32.6, 4*s, -15.55, .9, .96)])
    return [Panel.solid(p) for p in (leg, boot, upper, cuff, web)] + [
        Panel.solid(hand, "cyan"), Panel.solid(sleeve, "white"), Panel.solid(cord, "white")]


def garments():
    def torso(rows):
        return _ellipses([(z, 0, (f+b)/2, w, (b-f)/2) for z, w, f, b in rows])

    hem = torso([(10, 18, -11, 24), (11.6, 19.5, -12.5, 25.9), (13, 20.1, -13.1, 26.9),
                 (15.6, 20, -13.6, 26.2), (19, 19.3, -14, 24.1), (22.5, 17.4, -14, 21.7),
                 (24, 16, -12, 20)])
    top = torso([(19.8, 16.9, -12, 22.1), (20.6, 18.15, -14, 23.2),
                 (21.5, 18.65, -14.9, 23.65), (23.6, 18.55, -15.15, 22.9),
                 (26, 17.7, -14.95, 21.35), (28.6, 17.4, -16.55, 20.2),
                 (31.7, 18.0, -17.25, 19.4), (33.4, 18.15, -16.7, 18.6),
                 (35, 15.6, -12.7, 16.3), (37.3, 14.4, -11.9, 13), (38, 13.3, -11.4, 11.3)])
    insert = _ellipses([(31, 0, -14, 1.3, 1.3), (33, 0, -13.95, 4, 1.55),
                         (36, 0, -13.45, 7.9, 1.6), (38.2, 0, -12.35, 9, 1.45),
                         (39, 0, -11, 9, 1)])
    return [Panel.solid(_seat()), Panel.solid(hem, "white"), Panel.solid(top),
            Panel.solid(insert, "cyan"), Panel.solid(_hood()), *_side(-1), *_side(1)]
