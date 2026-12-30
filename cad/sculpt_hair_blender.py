"""Blender 5.2 Headless Sculptor for AnnieBaby Part 03: Fluffy Cloud-Bob Soft-Vinyl Hair!

Production Fluffy Cloud-Bob Sculpt (faithful to concept art's airy, plump layered bangs + verified X2D fit):
  1. AIRY, BOLD, 100%-CONVEX LOTUS-PETAL BANGS (ZERO PLASTERED SCALP, ZERO ICICLE DRIPS, ZERO FLAT CUTS!):
     - Uses a mathematically convex super-ellipse taper `(1 - s^p)^q` ending right at `ctrl_pts[-1]` so every
       front lock stays broad, plump, and convex down to a soft marshmallow-almond tip (no concave skinny neck!).
     - Six large radiating cloud petals billow boldly forward (`Y = -10..-13.5 mm`, hovering 6-9 mm proud of the
       charcoal bezel for genuine airy shadow depth) from ONE high concentric crown apex under the cyan headband.
     - All bang tips terminate smoothly above Z = 20.0 mm (strictly clear of Z = 19.80 mm VA keepout -> 0 flat cuts!).
  2. CLEAN EXPOSED CHARCOAL BEZEL & NATURAL CONVEX CHEEK PETALS:
     - Hidden brow/temple cradle stays strictly behind the bangs and outer bezel chamfer (|X| >= 27.4),
       leaving the entire charcoal U-frame crisp and exposed.
     - Plump convex sideburn & under-ear cloud petals hug outside the dark bezel and peek out beneath the ear-cups.
  3. LUSH ALL-WHITE CLOUD-WAVE REAR BOB:
     - Five broad, creamy overlapping cloud petals hug 02_rear_cover snugly with zero spikes and zero rear gap.
  4. MANIFOLD MECHANICAL FIT + CLEAN STEP PROXY:
     - High-resolution print STL (0 non-manifold edges, 0 self-intersections, tidy locating ribs, Z_min = 0.000 mm)
       plus clean ~3k-tri watertight STEP proxy for OpenCASCADE sewing & full assembly export.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def catmull_rom(pts, samples_per_seg=12):
    """Evaluate smooth 3D Catmull-Rom spline through control points."""
    p = [Vector(pts[0])] + [Vector(v) for v in pts] + [Vector(pts[-1])]
    out = []
    n = len(pts) - 1
    for i in range(n):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        steps = samples_per_seg if i < n - 1 else samples_per_seg + 1
        for s in range(steps):
            t = s / float(samples_per_seg)
            t2, t3 = t * t, t * t * t
            pos = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out.append(pos)
    return out


def petal(name, root, belly, tip, width, depth, rise=0.0, taper=0.18, roll=0.0):
    """A curved, closed cloud-wave lock with independent width and relief (used for the lush rear bob)."""
    a, b, c = map(Vector, (root, belly, tip))
    bend = b - (a + c) * 0.5
    across = Vector((width, 0.0, rise))
    normal = Vector((0.0, depth, roll))
    mesh = bmesh.new()
    bmesh.ops.create_uvsphere(mesh, u_segments=56, v_segments=44, radius=1.0)
    for v in mesh.verts:
        x, y, z = v.co
        t = (1.0 - z) / 2.0
        spine = a.lerp(c, t) + bend * (4.0 * t * (1.0 - t))
        v.co = spine + (across * x + normal * y) * (1.0 + taper * z)
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces)
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def plump_petal_lock(
    name,
    ctrl_pts,
    width,
    depth,
    belly_u=0.34,
    convex_p=1.75,
    convex_q=0.60,
    tip_blunt=0.12,
    roll_deg=0.0,
    ref_center=(0.0, 12.0, 4.0),
    n_ring=36,
    samples_per_seg=14,
):
    """Build a 100%-convex, plush Pop-Mart cloud-petal lock terminating cleanly AT `ctrl_pts[-1]`.

    Unlike cosine-tapered tubes (which develop a concave pinched neck above the tip), the super-ellipse
    profile `(1 - s^p)^q` keeps the entire lower petal broad, convex, and pillowy right down to a soft
    rounded almond/marshmallow apex at the exact final control point — zero skinny drips, zero overshoot!
    """
    spine = catmull_rom(ctrl_pts, samples_per_seg=samples_per_seg)
    m = len(spine)
    arc = [0.0]
    for i in range(1, m):
        arc.append(arc[-1] + (spine[i] - spine[i - 1]).length)
    total_len = max(arc[-1], 1e-6)

    head_ref = Vector(ref_center)
    roll = math.radians(roll_deg)
    cr, sr = math.cos(roll), math.sin(roll)

    bm = bmesh.new()
    rings = []

    def frame_at(pos, tang):
        rad_raw = pos - head_ref
        rad = rad_raw - tang * rad_raw.dot(tang)
        if rad.length < 1e-4:
            rad = Vector((0.0, -1.0, 0.0)) - tang * tang.y
        rad.normalize()
        binorm = tang.cross(rad).normalized()
        if abs(roll) > 1e-6:
            rad_r = rad * cr + binorm * sr
            bin_r = binorm * cr - rad * sr
            return rad_r, bin_r
        return rad, binorm

    def make_ring(center_pos, rad, binorm, rw, rt):
        ring = []
        for k in range(n_ring):
            ang = (2.0 * math.pi * k) / n_ring
            c, s = math.cos(ang), math.sin(ang)
            # Full plush outer pillow (+10%), gentle sculpted inner underside (-12%)
            r_rad = rt * (1.10 if c >= 0.0 else 0.88)
            offset = binorm * (s * rw) + rad * (c * r_rad)
            ring.append(bm.verts.new(center_pos + offset))
        return ring

    # Sample densely along arc length, concentrating extra rings near the rounded apex so the tip is silky smooth
    u_samples = []
    for i in range(m - 1):
        u0, u1 = arc[i] / total_len, arc[i + 1] / total_len
        u_samples.append(u0)
        if u1 > 0.84:
            u_samples.append(u0 + (u1 - u0) * 0.5)
    # Stop spine rings slightly before u=1.0 so the final dome cap closes right AT spine[-1]!
    u_tip_start = 1.0 - max(0.03, min(0.10, tip_blunt * 0.45))

    def eval_spine(u_val):
        target = u_val * total_len
        lo = 0
        while lo < m - 2 and arc[lo + 1] < target:
            lo += 1
        seg = max(arc[lo + 1] - arc[lo], 1e-8)
        f = max(0.0, min(1.0, (target - arc[lo]) / seg))
        pos = spine[lo].lerp(spine[lo + 1], f)
        p_prev = spine[max(lo - 1, 0)]
        p_next = spine[min(lo + 2, m - 1)]
        tang = (p_next - p_prev).normalized()
        return pos, tang

    def env_at(u_val):
        if u_val <= belly_u:
            r = u_val / max(belly_u, 1e-6)
            return 0.68 + 0.32 * math.sin(r * math.pi * 0.5)
        s = min(1.0, max(0.0, (u_val - belly_u) / max(1.0 - belly_u, 1e-6)))
        # Pure convex super-ellipse taper -> negative 2nd derivative everywhere, zero concave waist!
        return max(0.0, 1.0 - (s ** convex_p)) ** convex_q

    # Closed root dome tucked inside crown mass
    pos0, tang0 = eval_spine(0.0)
    r0_rad, r0_bin = frame_at(pos0, tang0)
    root_cap = min(width, depth) * 0.42
    rings.append([bm.verts.new(pos0 - tang0 * root_cap)])
    for step in (2, 1):
        phi = (step / 3.0) * (math.pi * 0.5)
        c_p, s_p = math.cos(phi), math.sin(phi)
        rings.append(make_ring(
            pos0 - tang0 * (root_cap * s_p),
            r0_rad, r0_bin, width * 0.68 * c_p, depth * 0.68 * c_p,
        ))

    last_rad = last_bin = last_tang = None
    last_rw = last_rt = 0.0
    last_pos = pos0
    for u_val in [u for u in u_samples if u < u_tip_start] + [u_tip_start]:
        pos, tang = eval_spine(u_val)
        rad, binorm = frame_at(pos, tang)
        env = max(tip_blunt, env_at(u_val))
        rw = width * env
        rt = depth * env
        rings.append(make_ring(pos, rad, binorm, rw, rt))
        last_rad, last_bin, last_tang, last_rw, last_rt, last_pos = rad, binorm, tang, rw, rt, pos

    # Smooth 5-ring hemispherical apex closing EXACTLY at `spine[-1]` -> safe rounded tip with zero overshoot!
    tip_end = spine[-1]
    tip_vec = tip_end - last_pos
    if tip_vec.length < 0.4:
        tip_vec = last_tang * max(0.8, min(last_rw, last_rt) * 0.7)
    for step in (1, 2, 3, 4):
        phi = (step / 5.0) * (math.pi * 0.5)
        c_phi, s_phi = math.cos(phi), math.sin(phi)
        cap_pos = last_pos + tip_vec * s_phi
        rings.append(make_ring(cap_pos, last_rad, last_bin, last_rw * c_phi, last_rt * c_phi))
    rings.append([bm.verts.new(last_pos + tip_vec)])

    for idx in range(len(rings) - 1):
        r0, r1 = rings[idx], rings[idx + 1]
        if len(r0) == 1 and len(r1) > 1:
            v0 = r0[0]
            for k in range(len(r1)):
                bm.faces.new((v0, r1[(k + 1) % len(r1)], r1[k]))
        elif len(r0) > 1 and len(r1) == 1:
            v1 = r1[0]
            for k in range(len(r0)):
                bm.faces.new((r0[k], r0[(k + 1) % len(r0)], v1))
        elif len(r0) == len(r1) and len(r0) > 1:
            n = len(r0)
            for k in range(n):
                kn = (k + 1) % n
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def make_ellipsoid_obj(name, center, radii, segs=36, rings=24):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    rx, ry, rz = radii
    cx, cy, cz = center
    for v in bm.verts:
        v.co.x = v.co.x * rx + cx
        v.co.y = v.co.y * ry + cy
        v.co.z = v.co.z * rz + cz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def make_rounded_rear_backing(name):
    """Build a slim, seamless occipital inner shell hugging 02_rear_cover (Y=29.0..33.0) with ZERO gaps."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=44, v_segments=28, radius=1.0)
    for v in bm.verts:
        ux, uy, uz = v.co.x, v.co.y, v.co.z
        sx = math.copysign(abs(ux) ** 0.72, ux)
        sz = math.copysign(abs(uz) ** 0.72, uz)
        v.co.x = sx * 30.2
        v.co.y = 26.8 + uy * 6.2
        v.co.z = 3.5 + sz * 27.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def make_brow_and_side_cradle(name):
    """Hidden inner brow + outer-temple seating cradle leaving the dark front cheek bezel 100% exposed."""
    bm = bmesh.new()
    # 1. Hidden forehead brow bridge (strictly above Z=23.6 and tucked behind the airy bangs!)
    ret = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=1.0)
    for v in ret["verts"]:
        ux, uy, uz = v.co.x, v.co.y, v.co.z
        sx = math.copysign(abs(ux) ** 0.72, ux)
        v.co.x = sx * 25.5
        v.co.y = -0.2 + uy * 4.0
        v.co.z = 28.6 + uz * 4.8

    # 2. Hidden upper-temple seating strip (|X| in [27.4, 31.4], Z >= 7.0 -> hugs outer bevel only!)
    for sx in (-1.0, 1.0):
        ret = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
        for v in ret["verts"]:
            ux, uy, uz = v.co.x, v.co.y, v.co.z
            sz = math.copysign(abs(uz) ** 0.65, uz)
            v.co.x = sx * 29.4 + ux * 2.0
            v.co.y = -0.2 + uy * 3.0
            v.co.z = 16.5 + sz * 9.5

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def import_stl(path, name):
    bpy.ops.wm.stl_import(filepath=str(path))
    obj = bpy.context.active_object
    obj.name = name
    return obj


def export_stl(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.stl_export(filepath=str(path), export_selected_objects=True, ascii_format=False)


def tidy_ribs(hair):
    """Clean up collinear points where flat locating-rib faces meet the seating plane."""
    bm = bmesh.new()
    bm.from_mesh(hair.data)
    verts = [
        v for v in bm.verts
        if 25.9 < v.co.z < 28.1 and 15.5 < abs(v.co.x) < 19.5 and 1.9 < v.co.y < 21.7
    ]
    edges = sorted({edge for v in verts for edge in v.link_edges}, key=lambda edge: edge.index)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.0005, verts=verts, edges=edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(hair.data)
    bm.free()
    hair.data.update()


def check_surface(hair):
    mesh = bmesh.new()
    mesh.from_mesh(hair.data)
    try:
        if not all(v.is_manifold for v in mesh.verts):
            raise ValueError("Non-manifold point in hair")
        mesh.faces.ensure_lookup_table()
        tree = BVHTree.FromBMesh(mesh)
        for i, j in tree.overlap(tree):
            if i < j and set(mesh.faces[i].verts).isdisjoint(mesh.faces[j].verts):
                raise ValueError(f"Intersecting hair triangles {i} and {j}")
    finally:
        mesh.free()


def keep_largest_component(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    visited = set()
    components = []
    for f in bm.faces:
        if f.index in visited:
            continue
        stack = [f]
        comp = []
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
        components.append(comp)

    if len(components) > 1:
        components.sort(key=len, reverse=True)
        to_del = []
        for c in components[1:]:
            to_del.extend(c)
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
        orphan_verts = [v for v in bm.verts if not v.link_faces]
        if orphan_verts:
            bmesh.ops.delete(bm, geom=orphan_verts, context="VERTS")

    ngons = [f for f in bm.faces if len(f.verts) > 3]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method="SHORT_EDGE", ngon_method="BEAUTY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm_edges = [e for e in bm.edges if not e.is_manifold]
    non_manifold = len(nm_edges)
    if non_manifold:
        for e in nm_edges[:5]:
            c = (e.verts[0].co + e.verts[1].co) * 0.5
            print(f"[BLENDER HAIR] NM edge @ ({c.x:.3f}, {c.y:.3f}, {c.z:.3f}), link_faces={len(e.link_faces)}", flush=True)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return len(components), non_manifold


def restore_proxy_clearance(proxy, keepouts_dir):
    """Re-cut the shell + headset cavity after decimation flattens the inside corners."""
    orig_data = proxy.data.copy()
    for scale_f, dy in ((0.997, 0.030), (0.996, 0.045), (0.995, 0.060), (0.998, 0.015), (0.994, 0.075)):
        trial_data = orig_data.copy()
        proxy.data = trial_data
        tool = import_stl(keepouts_dir / "proxy_cavity.stl", "ProxyTool")
        tool.scale = (scale_f, scale_f, scale_f)
        tool.location.y = dy
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = proxy
        proxy.select_set(True)
        tri = proxy.modifiers.new("PreFitTri", "TRIANGULATE")
        tri.quad_method = "SHORTEST_DIAGONAL"
        bpy.ops.object.modifier_apply(modifier=tri.name)
        modifier = proxy.modifiers.new("Fit", "BOOLEAN")
        modifier.solver = "MANIFOLD"
        modifier.operation = "DIFFERENCE"
        modifier.object = tool
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.data.objects.remove(tool, do_unlink=True)
        if keep_largest_component(proxy)[1] == 0:
            bpy.data.meshes.remove(orig_data)
            return
    bpy.data.meshes.remove(orig_data)
    raise ValueError("Non-manifold STEP hair proxy")


def build_cloud_bob_parts():
    """Assemble the fluffy Pop-Mart cloud-bob locks and hidden seating bases in head-local mm."""
    lining = make_rounded_rear_backing("Lining")
    parts = [
        # --- Internal hidden structural base (index 0..2, skipped by soft ceiling blend) ---
        make_ellipsoid_obj("Crown", (0.0, 15.0, 25.5), (29.4, 17.5, 9.6)),
        make_brow_and_side_cradle("Cradle"),
        lining,
        # Recessed forelock backing strictly behind the deep bang valleys so petals separate crisply up to the crown!
        make_ellipsoid_obj("Forelock base", (0.0, 5.2, 29.0), (20.0, 8.2, 5.0)),

        # --- Lush Back Hair (UNCHANGED broad creamy cloud waves hugging 02_rear_cover) ---
        petal("Rear crown", (-2.1, 28.9, 39.9), (1.2, 33.6, 24.0), (5.9, 36.8, 6.0), 13.5, 8.6, 1.4, 0.11),
        petal("Back centre", (2.0, 27.1, 35.0), (-2.2, 33.65, 6.0), (2.0, 32.5, -23.65), 14.5, 7.6, 0.0, -0.22),

        # =============================================================================================
        # FLUFFY LAYERED 6-PETAL CONCEPT-ART BANG CANOPY
        # - Foreground Center Double-Lotus sits proud (~2.5 mm ahead of flanking waves) for crisp deep
        #   cleavage running all the way up to the crown dome!
        # - 100%-convex lotus-petal taper (`tip_blunt=0.07`) -> crisp-yet-soft matte vinyl tips (no blunt
        #   mittens, no skinny icicle drips, zero flat VA cut above Z=20.0 mm!).
        # =============================================================================================
        # 1. Foreground Hero Center-Right Lotus Petal (tallest, fattest centerpiece curving softly right-down!)
        plump_petal_lock(
            "Bang Hero Center Right",
            [
                ( 0.2,  3.5, 34.8),
                ( 1.8, -4.8, 35.2),
                ( 4.0, -10.8, 29.2),
                ( 5.8, -11.0, 24.0),
                ( 6.6,  -9.6, 20.75),
            ],
            width=9.2, depth=8.2, belly_u=0.38, convex_p=1.58, convex_q=0.66, tip_blunt=0.07,
        ),
        # 2. Foreground Hero Center-Left Split Petal (pairs with #1 for the iconic plump double-claw center
        #    bang curving gently right-downward with a crisp sculptural V-split right above center brow!)
        plump_petal_lock(
            "Bang Hero Center Left",
            [
                (-2.4,  3.5, 34.6),
                (-4.8, -4.5, 34.6),
                (-5.0, -10.0, 28.4),
                (-3.4, -10.0, 23.6),
                (-1.6,  -8.6, 20.95),
            ],
            width=8.2, depth=7.6, belly_u=0.38, convex_p=1.58, convex_q=0.66, tip_blunt=0.07,
        ),
        # 3. Midground Left Brow Sweeping Wave (tucked ~2 mm behind foreground center cluster for deep V-shadow
        #    arch over the left eye, sweeping diagonally out over upper-left bezel corner!)
        plump_petal_lock(
            "Bang Sweep Left",
            [
                (-5.5,  5.0, 34.2),
                (-14.2, -2.5, 33.4),
                (-22.4, -7.2, 27.2),
                (-27.8, -6.8, 22.0),
                (-31.2, -4.8, 17.8),
            ],
            width=9.8, depth=7.2, belly_u=0.36, convex_p=1.60, convex_q=0.66, tip_blunt=0.08, roll_deg=-10.0,
        ),
        # 4. Midground Right Brow Sweeping Wave (HUGE creamy pillowy dome arching broadly over the right brow
        #    & temple, cleanly separated from #1 by a crisp deep V-valley up to the crown!)
        plump_petal_lock(
            "Bang Sweep Right",
            [
                ( 5.5,  5.0, 34.2),
                (15.2, -2.2, 33.6),
                (24.6, -6.8, 27.4),
                (31.2, -5.8, 21.0),
                (35.0, -3.4, 15.2),
            ],
            width=10.4, depth=7.6, belly_u=0.36, convex_p=1.62, convex_q=0.64, tip_blunt=0.08, roll_deg=12.0,
        ),
        # 5. Upper-Left Fluffy Wing Tuft (airy diagonal cloud petal fanning out cleanly under left headband!)
        plump_petal_lock(
            "Bang Wing Left",
            [
                (-7.5,  7.0, 33.8),
                (-19.5,  1.2, 32.4),
                (-30.2, -2.6, 26.8),
                (-37.8, -1.2, 20.4),
            ],
            width=8.2, depth=6.2, belly_u=0.34, convex_p=1.58, convex_q=0.66, tip_blunt=0.09, roll_deg=-14.0,
        ),
        # 6. Upper-Right Fluffy Wing Tuft (iconic short airy upper-right tuft peeking right under headband!)
        plump_petal_lock(
            "Bang Wing Right",
            [
                ( 7.5,  7.0, 33.8),
                (20.0,  1.8, 33.2),
                (30.2, -0.8, 29.6),
                (36.8,  0.4, 25.0),
            ],
            width=7.4, depth=5.6, belly_u=0.34, convex_p=1.58, convex_q=0.66, tip_blunt=0.09, roll_deg=14.0,
        ),

        # =============================================================================================
        # PLUMP, CONVEX CHEEK SIDEBURNS & UNDER-EAR CLOUDS (100% clean exposed dark charcoal bezel!)
        # =============================================================================================
        # Left outer cheek lotus petal (graceful soft-pointed cloud petal flanking left bezel & ear-cup!)
        plump_petal_lock(
            "Left Cheek Sideburn",
            [
                (-26.0,  1.2, 21.8),
                (-30.8, -1.4, 11.2),
                (-32.4, -2.2,  0.2),
                (-34.4, -1.4, -9.8),
                (-36.4, -0.4, -15.8),
            ],
            width=6.0, depth=4.8, belly_u=0.38, convex_p=1.62, convex_q=0.64, tip_blunt=0.09, roll_deg=10.0,
        ),
        # Right outer cheek lotus petal (slightly longer graceful outward curve framing lower-right bezel!)
        plump_petal_lock(
            "Right Cheek Sideburn",
            [
                (26.0,  1.2, 21.2),
                (30.8, -1.4, 10.5),
                (32.4, -2.2, -0.5),
                (34.4, -1.2, -10.4),
                (36.4, -0.2, -16.6),
            ],
            width=6.2, depth=4.9, belly_u=0.38, convex_p=1.62, convex_q=0.64, tip_blunt=0.09, roll_deg=-10.0,
        ),

        # Lower-ear peeking fluffy cloud petals emerging cleanly beneath the ear-cup rim
        plump_petal_lock(
            "Left Under Ear Petal",
            [
                (-27.0, 14.2,  -9.5),
                (-32.8,  8.0, -14.8),
                (-36.4,  2.4, -18.2),
                (-34.2, -0.2, -20.2),
            ],
            width=6.0, depth=4.9, belly_u=0.36, convex_p=1.60, convex_q=0.64, tip_blunt=0.11,
        ),
        plump_petal_lock(
            "Right Under Ear Petal",
            [
                (27.0, 14.2, -10.0),
                (32.6,  8.2, -15.4),
                (35.8,  2.8, -18.8),
                (33.4,  0.2, -20.6),
            ],
            width=6.0, depth=4.9, belly_u=0.36, convex_p=1.60, convex_q=0.64, tip_blunt=0.11,
        ),

        # Cozy under-ear cloud bridge tying the peeking lower petals seamlessly into the lush rear bob
        plump_petal_lock(
            "Left Under Ear Bridge",
            [
                (-27.0, 22.8,  -2.5),
                (-32.4, 16.2, -13.8),
                (-32.8,  8.5, -18.8),
                (-28.0,  3.2, -21.0),
            ],
            width=7.2, depth=5.5, belly_u=0.42, convex_p=1.75, convex_q=0.58, tip_blunt=0.24,
        ),
        plump_petal_lock(
            "Right Under Ear Bridge",
            [
                (27.0, 22.8,  -2.5),
                (32.2, 15.8, -14.0),
                (32.6,  8.2, -19.0),
                (28.0,  3.0, -21.2),
            ],
            width=7.2, depth=5.5, belly_u=0.42, convex_p=1.75, convex_q=0.58, tip_blunt=0.24,
        ),

        # Smooth concentric temple filler right in front of headband arch (above MIC Z=13.0) -> 0 side dark gap!
        plump_petal_lock(
            "Left Temple Cushion",
            [
                (-18.5,  7.5, 30.8),
                (-26.8,  5.0, 25.2),
                (-30.8,  3.0, 19.2),
                (-31.0,  1.8, 16.0),
            ],
            width=6.2, depth=5.0, belly_u=0.42, convex_p=1.75, convex_q=0.60, tip_blunt=0.24,
        ),
        plump_petal_lock(
            "Right Temple Cushion",
            [
                (18.5,  7.5, 30.8),
                (26.8,  5.0, 25.2),
                (30.8,  3.0, 19.2),
                (31.0,  1.8, 16.0),
            ],
            width=6.2, depth=5.0, belly_u=0.42, convex_p=1.75, convex_q=0.60, tip_blunt=0.24,
        ),
    ]

    # Lush rear side & rear cloud waves (UNCHANGED)
    for s, side in ((-1, "Left"), (1, "Right")):
        def lock(name, start, middle, end, width, depth, rise=0.0, taper=0.18, roll=0.0):
            def mirror(p):
                return (s * p[0], p[1], p[2])
            parts.append(petal(side + " " + name, mirror(start), mirror(middle), mirror(end),
                               width, depth, s * rise, taper, roll))

        parts.append(plump_petal_lock(
            side + " Back Temple",
            [
                (s * 16.5, 24.5, 31.8),
                (s * 25.8, 25.8, 25.2),
                (s * 29.8, 26.8, 15.0),
                (s * 29.6, 27.4,  4.5),
            ],
            width=6.8, depth=4.6, belly_u=0.40, convex_p=1.75, convex_q=0.60, tip_blunt=0.24,
        ))
        lock("Rear side", (17.5, 26.5, 32.2), (28.2, 28.9, 8.4), (27.8, 24.7, -22.6), 7.5, 7.4, 0.1, -0.11)
        lock("Rear wave", (5.5, 26.8, 35.6), (17.2, 32.2, 7.7), (16.2, 32.0, -22.5), 13.2, 7.2, -0.7, -0.18)
        lock("Rear layer", (4.4, 27.1, 37.6), (12.6, 34.2, 17.6), (23.8, 36.8, -8.2), 10.2, 8.7, 2.8, 0.22)

    # Let the lower scallops form the nape without a straight lip behind them.
    for vertex in lining.data.vertices:
        vertex.co.z += 6.0 * max(0.0, -vertex.co.z / 23.5) ** 2

    # Blend the crown smoothly under the switch deck and into a round concentric dome hugging the cyan arch.
    for obj in parts[3:]:
        for v in obj.data.vertices:
            x, y, z = v.co
            if y < 15.0 and z > 27.0:
                deck_ceil = 35.02 + 0.55 * max(0.0, -0.15 - y) ** 2 + 0.08 * max(0.0, abs(x) - 21.5) ** 2
                dome_ceil = 42.0 - 0.0105 * (x ** 2) - 0.055 * max(0.0, -y - 5.5) ** 2
                ceiling = min(deck_ceil, dome_ceil)
                d = 2.6
            elif y > 15.0 and z > 30.0:
                ceiling = 35.0 + 0.38 * max(0.0, y - 22.1) ** 2
                d = 3.5
            else:
                continue
            v.co.z = min(z, ceiling) - max(0.0, d - abs(z - ceiling)) ** 2 / (4.0 * d)
    return parts


def build_concept_c_hair(
    keepouts_dir: Path,
    out_local_stl: Path,
    out_print_stl: Path,
    print_tilt_x_deg: float = 0.0,
):
    clear_scene()
    parts = build_cloud_bob_parts()

    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    hair = parts[0]
    bpy.context.view_layer.objects.active = hair
    bpy.ops.object.join()
    hair.name = "03_hair_crown_white"

    def apply_mod(target, kind, **options):
        bpy.ops.object.select_all(action="DESELECT")
        target.select_set(True)
        bpy.context.view_layer.objects.active = target
        mod = target.modifiers.new(kind, kind)
        for key, value in options.items():
            setattr(mod, key, value)
        bpy.ops.object.modifier_apply(modifier=mod.name)

    # OpenVDB voxel fusion + crisp 5-pass vinyl smooth -> silky plush petals with DEEP, CLEAN V-valleys!
    apply_mod(hair, "REMESH", mode="VOXEL", voxel_size=0.28, use_smooth_shade=True)
    apply_mod(hair, "SMOOTH", factor=0.5, iterations=5)
    apply_mod(hair, "TRIANGULATE", quad_method="SHORTEST_DIAGONAL")
    print(f"[BLENDER HAIR] After voxel remesh (0.28 mm): polys={len(hair.data.polygons)}", flush=True)

    # Verify front bang tips finish naturally ABOVE the Z=19.80 mm VA keepout so zero flat truncation occurs!
    front_zs = [v.co.z for v in hair.data.vertices if abs(v.co.x) < 19.9 and v.co.y < -2.3 and v.co.z > 10.0]
    bang_zmin = min(front_zs) if front_zs else 99.0
    print(f"[BLENDER HAIR] Natural front-bang tip Z_min (|X|<19.9, Y<-2.3): {bang_zmin:.2f} mm (VA ko=19.80)", flush=True)
    if bang_zmin < 19.95:
        raise ValueError(f"Front bang tip reaches Z={bang_zmin:.2f} mm (<19.95) and would be clipped flat by ko_va!")

    # Save a coarse ~2,800-tri decimated copy BEFORE sharp boolean cuts for the OpenCASCADE STEP proxy.
    proxy = hair.copy()
    proxy.data = hair.data.copy()
    proxy.name = "03_hair_step_proxy"
    bpy.context.collection.objects.link(proxy)
    apply_mod(proxy, "DECIMATE", ratio=2800.0 / float(max(len(proxy.data.polygons), 1)))
    keep_largest_component(proxy)

    # MANIFOLD boolean subtraction with CadQuery keepouts, crisp inner reconstruction, then locating-rib union!
    ribs_path = keepouts_dir / "add_hair_ribs.stl"
    for kof in sorted(keepouts_dir.glob("ko_*.stl")):
        ko_obj = import_stl(kof, kof.stem)
        apply_mod(hair, "BOOLEAN", solver="MANIFOLD", operation="DIFFERENCE", object=ko_obj)
        bpy.data.objects.remove(ko_obj, do_unlink=True)
        print(f"[BLENDER HAIR] Cut {kof.stem} -> polys={len(hair.data.polygons)}", flush=True)

    # Reconstruct clean inner cut corners at 0.23 mm (low-RAM) and decimate cleanly before unioning exact locating ribs.
    apply_mod(hair, "REMESH", mode="VOXEL", voxel_size=0.23, use_smooth_shade=True)
    apply_mod(hair, "DECIMATE", ratio=0.32, use_collapse_triangulate=True)

    if ribs_path.exists():
        ribs_obj = import_stl(ribs_path, "hair_ribs")
        apply_mod(hair, "BOOLEAN", solver="MANIFOLD", operation="UNION", object=ribs_obj)
        bpy.data.objects.remove(ribs_obj, do_unlink=True)

    tidy_ribs(hair)
    n_comp, nm = keep_largest_component(hair)
    print(
        f"[BLENDER HAIR] Trimmed {n_comp-1} loose components, non_manifold_edges={nm}, "
        f"verts={len(hair.data.vertices)}, polys={len(hair.data.polygons)}",
        flush=True,
    )
    if nm:
        raise ValueError(f"Hair has {nm} non-manifold edges after keepout cuts")
    check_surface(hair)

    # Export Head-Local STL
    export_stl(hair, out_local_stl)

    # Cut unified coarse CAD keepout & union hidden locating ribs directly on the clean pre-decimated STEP proxy!
    proxy_local_stl = out_local_stl.parent / "_03_hair_step_proxy_local.stl"
    proxy_print_stl = out_local_stl.parent / "_03_hair_step_proxy_print.stl"
    restore_proxy_clearance(proxy, keepouts_dir)
    if ribs_path.exists():
        ribs_p = import_stl(ribs_path, "hair_ribs_proxy")
        apply_mod(proxy, "BOOLEAN", solver="MANIFOLD", operation="UNION", object=ribs_p)
        bpy.data.objects.remove(ribs_p, do_unlink=True)
        if keep_largest_component(proxy)[1]:
            raise ValueError("Non-manifold STEP hair proxy after ribs union")
    print(f"[BLENDER HAIR] Clean STEP proxy: polys={len(proxy.data.polygons)}", flush=True)
    export_stl(proxy, proxy_local_stl)

    # Export Print-Ready STL oriented by print_tilt_x_deg (default 0.0° upright -> 100% hidden interior supports!)
    bpy.context.view_layer.update()
    rot_m = Matrix.Rotation(math.radians(print_tilt_x_deg), 4, "X")
    for v in hair.data.vertices:
        v.co = rot_m @ v.co
    xs = [v.co.x for v in hair.data.vertices]
    ys = [v.co.y for v in hair.data.vertices]
    zs = [v.co.z for v in hair.data.vertices]
    shift = Vector((-(min(xs) + max(xs)) / 2.0, -(min(ys) + max(ys)) / 2.0, -min(zs)))
    for v in hair.data.vertices:
        v.co += shift
    hair.data.update()
    export_stl(hair, out_print_stl)

    for v in proxy.data.vertices:
        v.co = (rot_m @ v.co) + shift
    proxy.data.update()
    export_stl(proxy, proxy_print_stl)
    bpy.data.objects.remove(proxy, do_unlink=True)
    print(
        f"[BLENDER HAIR] Exported full STL + STEP proxy (RotX={print_tilt_x_deg:.1f}deg, {proxy_local_stl.name}), "
        f"print_size=({max(xs)-min(xs):.1f} x {max(ys)-min(ys):.1f} x {max(zs)-min(zs):.1f} mm)",
        flush=True,
    )


if __name__ == "__main__":
    argv = sys.argv
    sep = argv.index("--")
    args = argv[sep + 1 :]
    ko_dir, local_stl, print_stl = [Path(a) for a in args[:3]]
    tilt_x = float(args[3]) if len(args) > 3 else 0.0
    build_concept_c_hair(ko_dir, local_stl, print_stl, print_tilt_x_deg=tilt_x)
