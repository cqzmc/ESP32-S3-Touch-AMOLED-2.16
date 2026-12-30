"""Additional checks on the finished body, grounded STL and hair mesh."""
import math

import cadquery as cq
import numpy as np
from scipy.spatial import ConvexHull
from scipy.ndimage import label, maximum_filter

from common import PARAMS, head_to_world


def plug_bend():
    """A 4 mm cord leaving a straight plug, R12 bend to a desk-parallel exit."""
    offset = PARAMS["device"]["usbc_y_from_front"]
    # Position on the USB axis, just below the rigid overmould.
    start = head_to_world(cq.Vertex.makeVertex(0, offset, -51)).Center()
    angle = math.radians(PARAMS["head"]["tilt_deg"])
    radius = 12.0
    cy = start.y + radius * math.cos(angle)
    cz = start.z - radius * math.sin(angle)

    def point(a):
        return cq.Vector(0, cy+radius*math.cos(a), cz+radius*math.sin(a))

    end = point(1.5*math.pi)
    mid = point(1.25*math.pi - angle/2)
    arc = cq.Edge.makeThreePointArc(start, mid, end)
    wire = cq.Wire.assembleEdges([arc, cq.Edge.makeLine(end, cq.Vector(0, 45, end.z))])
    section = cq.Workplane(cq.Plane(start, (1, 0, 0), arc.tangentAt(0))).circle(2).val()
    return cq.Solid.sweep(section, [], wire), end.z-2


def stability(parts, device, tris, hair):
    """Use the convex hull of actual contact points, including diagonal edges."""
    v = tris.reshape(-1, 3)
    contact = v[np.abs(v[:, 2]) < 1.e-4, :2].astype(float)
    hull = ConvexHull(contact)
    normals, limits = hull.equations[:, :2], hull.equations[:, 2]

    def edge_margin(xy):
        return float(np.min(-(normals @ xy + limits)))

    # Explicit, reproducible load hypotheses. The hardware has not been weighed.
    weights = (40., 52., 70.)
    solid = [(part.Volume()*.00124*.45, np.array(part.Center().toTuple()))
             for part in parts.values()]
    hw = np.array(device.Center().toTuple())
    a, b, c = hair.astype(float).transpose(1, 0, 2)
    six_vol = np.einsum("ij,ij->i", a, np.cross(b, c))
    center = np.average((a+b+c)/4, axis=0, weights=six_vol)
    hc = np.array(head_to_world(cq.Vertex.makeVertex(*center)).Center().toTuple())
    margins, forces, angles = [], [], []
    for mass in weights:
        for hair_mass in (0., 21., 32.):
            for shift in (-5., 0., 5.):
                pieces = solid + [(mass, hw+[0, shift, 0]), (hair_mass, hc)]
                total = sum(m for m, _ in pieces)
                cg = sum(m*pt for m, pt in pieces)/total
                margin = edge_margin(cg[:2])
                margins.append(margin)
                forces.append(margin*9.81*total/1000/121)
                angles.append(math.degrees(math.atan2(margin, cg[2])))
                if (mass, hair_mass, shift) == (52., 21., 0.):
                    nominal = f"nominal {total:.1f}g CG={np.round(cg, 2).tolist()} mm"
    # Project each key axis down to the desk, and check vertical presses too.
    key_margins = []
    for x in PARAMS["keycaps"]["crown_x_offsets"]:
        k = head_to_world(cq.Vertex.makeVertex(x, PARAMS["keycaps"]["y_center"], 53)).Center()
        for tilt in (0, PARAMS["head"]["tilt_deg"]):
            key_margins.append(edge_margin([k.x, k.y-k.z*math.tan(math.radians(tilt))]))
    span = np.ptp(contact, axis=0)
    ok = (min(margins) >= 24 and min(key_margins) >= 10 and hull.volume >= 3150
          and span[0] >= 58 and span[1] >= 59)
    return bool(ok), (f"{nominal}, support polygon={hull.volume:.1f} mm2 span={np.round(span,2).tolist()} mm, "
                      f"27 scenarios: minimum edge margin={min(margins):.2f} mm, static tipping angle="
                      f"{min(angles):.1f} deg, horizontal tip force at 121mm={min(forces):.3f} N, "
                      f"key force line margin={min(key_margins):.2f} mm")


def _section(tris, z, scale):
    # Intersect the actual facets with a layer plane, rasterize by scanline parity.
    u = tris[:, [1, 2, 0]]
    hit = (tris[:, :, 2] > z) != (u[:, :, 2] > z)
    a, b = tris[hit], u[hit]
    xy = a[:, :2] + (b[:, :2]-a[:, :2])*((z-a[:, 2])/(b[:, 2]-a[:, 2]))[:, None]
    seg = (xy.reshape(-1, 2, 2)+40)*scale
    flip = seg[:, 0, 1] > seg[:, 1, 1]
    seg[flip] = seg[flip, ::-1]
    lo, hi = np.ceil(seg[:, :, 1]).astype(int).T
    count = hi-lo
    j = np.repeat(np.arange(len(count)), count)
    y = lo[j] + np.arange(len(j)) - np.repeat(np.cumsum(count)-count, count)
    a, b = seg[j, 0], seg[j, 1]
    x = np.rint(a[:, 0] + (b[:, 0]-a[:, 0])*(y-a[:, 1])/(b[:, 1]-a[:, 1])).astype(int)
    image = np.zeros((80*scale, 80*scale), np.uint8)
    np.bitwise_xor.at(image, (y, x), 1)
    return np.cumsum(image, axis=1, dtype=np.uint8) % 2


def check_layers(tris):
    """Detect islands and large unsupported steps. This is not a printing test."""
    p = tris.astype(float)
    lower = p[:, :, 2].min(axis=1)
    upper = p[:, :, 2].max(axis=1)
    scale = 10
    previous = None
    islands, steps = [], []
    heights = np.arange(.1, upper.max(), .2)
    for z in heights:
        cur = _section(p[(lower <= z) & (upper > z)], z, scale)
        if previous is not None:
            labels, num = label(cur, np.ones((3, 3)))
            attached = np.bincount(labels[previous > 0], minlength=num+1)
            areas = np.bincount(labels.ravel(), minlength=num+1)
            if np.any((attached[1:] == 0) & (areas[1:] >= 3)):
                islands.append(round(float(z), 2))
            if np.any(cur > maximum_filter(previous, size=11)):
                steps.append(round(float(z), 2))
        previous = cur
    return not islands and not steps, (f"{len(heights)} planes at 0.20 mm, XY grid 0.10 mm, "
                                      f"detached islands >=0.03 mm2 at Z={islands}, "
                                      f"steps >0.50 mm (max norm) at Z={steps}")


def hair_contacts(head, path):
    import vtk
    from render_views import poly_from_cq, poly_from_stl
    mesh = poly_from_stl(path)
    hits = {}
    positions = dict(head)
    for key, shape in head.items():
        if key.startswith("05"):
            for travel in (.15, .30, .45, .60):
                positions[f"{key}_{travel:g}mm"] = shape.translate((0, 0, -travel))
    for key, shape in positions.items():
        check = vtk.vtkCollisionDetectionFilter()
        check.SetInputData(0, mesh)
        clean = vtk.vtkCleanPolyData()
        clean.SetInputData(poly_from_cq(shape))
        clean.ConvertPolysToLinesOff()
        clean.Update()
        check.SetInputData(1, clean.GetOutput())
        check.SetMatrix(0, vtk.vtkMatrix4x4())
        check.SetMatrix(1, vtk.vtkMatrix4x4())
        check.SetBoxTolerance(0)
        check.SetCellTolerance(0)
        check.SetCollisionModeToAllContacts()
        check.Update()
        if check.GetNumberOfContacts():
            hits[key] = (check.GetNumberOfContacts(), check.GetContactsOutput().GetBounds())
    return not hits, (f"Hair vs {len(head)} head parts, including keys at 0 to 0.60 mm "
                      f"in 0.15 mm steps. Triangle contacts and bounds={hits}")

