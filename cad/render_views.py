"""Multi-angle VTK Studio, Internal Cross-Section Cutaway, Exploded & Print-Bed Renderer for Concept C v3.0.

Renders BOTH CadQuery B-Rep solids (`01`, `02`, `04`, `05a/b/c`, `06`) AND the Blender 5.2 OpenVDB
soft-vinyl anime hair sculpt (`03_hair_crown_white`) seamlessly together!
"""
import math
from pathlib import Path
import cadquery as cq
import numpy as np
import vtk
from PIL import Image, ImageDraw
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from common import PARAMS, head_to_world, make_factory_device_dummy, rrect_extrude_y, box_xyz
from build_all import build_all_parts, PART_COLOR_KEY, BODY, SOLES
from part_body import build_panel
from check_hoodie import plug_bend
from hoodie import SOLE_JOINT, build_boot_tenon_local, build_shoe_sole_local, _BOOT_ROWS, _ellipses

ROOT = Path(__file__).resolve().parents[1]
PREV_DIR = ROOT / "output" / "previews"
PREV_DIR.mkdir(parents=True, exist_ok=True)
COLORS = PARAMS["colors_rgb"]


def _head_to_world_vtk_transform():
    """Exact rigid transform matching `common.head_to_world()` for VTK polydata."""
    tilt = PARAMS["head"]["tilt_deg"]
    neck_z = PARAMS["body"]["neck_z_top"]
    head_y = PARAMS["body"].get("head_world_y", -1.5)
    neck_y = PARAMS["head"]["neck_y"]
    out_h = PARAMS["head"]["outer_z"]
    tr = vtk.vtkTransform()
    tr.PostMultiply()
    tr.Translate(0.0, -neck_y, out_h / 2.0)
    tr.RotateX(-tilt)
    tr.Translate(0.0, head_y, neck_z)
    return tr


def poly_from_cq(shape):
    vertices, triangles = shape.tessellate(0.12, 0.14)
    points = np.array([v.toTuple() for v in vertices], dtype=float)
    indices = np.asarray(triangles, dtype=np.int64)
    cells = np.column_stack([np.full(len(indices), 3), indices]).ravel()
    vp = vtk.vtkPoints()
    vp.SetData(numpy_to_vtk(points, deep=True))
    vc = vtk.vtkCellArray()
    vc.ImportLegacyFormat(numpy_to_vtkIdTypeArray(cells, deep=True))
    poly = vtk.vtkPolyData()
    poly.SetPoints(vp)
    poly.SetPolys(vc)
    return poly


def poly_from_stl(path: Path, transform=None):
    rdr = vtk.vtkSTLReader()
    rdr.SetFileName(str(path))
    rdr.Update()
    poly = rdr.GetOutput()
    if transform is not None:
        tf = vtk.vtkTransformPolyDataFilter()
        tf.SetInputData(poly)
        tf.SetTransform(transform)
        tf.Update()
        poly = tf.GetOutput()
    return poly


def clip_poly_plane(poly, origin, normal):
    plane = vtk.vtkPlane()
    plane.SetOrigin(*origin)
    plane.SetNormal(*normal)
    clip = vtk.vtkClipPolyData()
    clip.SetInputData(poly)
    clip.SetClipFunction(plane)
    clip.Update()
    return clip.GetOutput()


def translate_poly(poly, vec):
    tr = vtk.vtkTransform()
    tr.Translate(*vec)
    tf = vtk.vtkTransformPolyDataFilter()
    tf.SetInputData(poly)
    tf.SetTransform(tr)
    tf.Update()
    return tf.GetOutput()


def actor_from_poly(poly, color, opacity=1.0, specular=0.16, feature_angle=48):
    normal = vtk.vtkPolyDataNormals()
    normal.SetInputData(poly)
    normal.SetFeatureAngle(feature_angle)
    normal.SplittingOn()
    normal.ConsistencyOn()
    normal.Update()
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normal.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop = actor.GetProperty()
    prop.SetColor(*color[:3])
    prop.SetOpacity(opacity)
    prop.SetAmbient(0.32)
    prop.SetDiffuse(0.68)
    prop.SetSpecular(specular)
    prop.SetSpecularPower(32)
    return actor


def render_scene(poly_items, path, camera, focus=(0, 0, 62), up=(0, 0, 1), size=(900, 900), bg=(0.94, 0.95, 0.97)):
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(*bg)
    renderer.SetUseDepthPeeling(True)
    renderer.SetMaximumNumberOfPeels(60)
    l1 = vtk.vtkLight()
    l1.SetPosition(camera[0] + 130, camera[1] - 130, camera[2] + 190)
    l1.SetFocalPoint(*focus)
    l1.SetIntensity(0.85)
    renderer.AddLight(l1)
    l2 = vtk.vtkLight()
    l2.SetPosition(-camera[0] - 90, camera[1] + 90, camera[2] + 70)
    l2.SetFocalPoint(*focus)
    l2.SetIntensity(0.45)
    renderer.AddLight(l2)
    for poly, color, *rest in poly_items:
        op = rest[0] if len(rest) > 0 else 1.0
        fa = rest[1] if len(rest) > 1 else 45
        renderer.AddActor(actor_from_poly(poly, color, opacity=op, feature_angle=fa))
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetAlphaBitPlanes(1)
    win.SetMultiSamples(4)
    win.SetSize(*size)
    win.AddRenderer(renderer)
    cam = renderer.GetActiveCamera()
    cam.SetPosition(*camera)
    cam.SetFocalPoint(*focus)
    cam.SetViewUp(*up)
    cam.ParallelProjectionOn()
    renderer.ResetCamera()
    cam.SetParallelScale(cam.GetParallelScale() * 1.10)
    renderer.ResetCameraClippingRange()
    win.Render()
    capture = vtk.vtkWindowToImageFilter()
    capture.SetInput(win)
    capture.SetInputBufferTypeToRGB()
    capture.ReadFrontBufferOff()
    capture.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(path))
    writer.SetInputConnection(capture.GetOutputPort())
    writer.Write()
    win.Finalize()


def make_contact_sheet(panels, out_path, grid=(2, 2)):
    imgs = [Image.open(p) for p, _ in panels]
    w, h = imgs[0].size
    cols, rows = grid
    sheet = Image.new("RGB", (w * cols, h * rows), (240, 242, 246))
    draw = ImageDraw.Draw(sheet)
    for idx, (im, (_, title)) in enumerate(zip(imgs, panels)):
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * w, r * h))
        draw.rectangle([c * w + 12, r * h + 12, c * w + 380, r * h + 46], fill=(32, 36, 44))
        draw.text((c * w + 22, r * h + 22), title, fill=(245, 248, 252))
    sheet.save(out_path)


def main():
    _, assembled_world, print_ready, hair_local_stl, hair_print_stl = build_all_parts(rebuild_hair=False)
    dev_world = head_to_world(make_factory_device_dummy())
    screen_glass = head_to_world(rrect_extrude_y(42.0, 42.0, 4.3, -0.05, 0.3))
    eye_l = head_to_world(rrect_extrude_y(7.5, 12.5, 3.6, -0.20, 0.25, cx=-9.0, cz=1.0))
    eye_r = head_to_world(rrect_extrude_y(7.5, 12.5, 3.6, -0.20, 0.25, cx=9.0, cz=1.0))

    # Build VTK polydata dictionary for all 8 world pieces
    world_polys = {name: poly_from_cq(shp) for name, shp in assembled_world.items() if name != BODY}
    panel = build_panel()
    body_parts = {}
    for color in ("charcoal", "white", "cyan"):
        key = f"{BODY}_{color}"
        faces = [f for f in panel.shape.Faces() if panel.colors.get(f, "charcoal") == color]
        body_parts[key] = poly_from_cq(cq.Compound.makeCompound(faces))
        PART_COLOR_KEY[key] = color
    world_polys.update(body_parts)
    world_polys["03_hair_crown_white"] = poly_from_stl(hair_local_stl, transform=_head_to_world_vtk_transform())

    items = [
        (world_polys[n], COLORS[PART_COLOR_KEY[n]], 1.0, 70 if "hair" in n else 42)
        for n in world_polys
    ]
    items_screen = items + [
        (poly_from_cq(screen_glass), (0.04, 0.05, 0.07), 1.0, 42),
        (poly_from_cq(eye_l), (0.35, 0.90, 0.98), 1.0, 42),
        (poly_from_cq(eye_r), (0.35, 0.90, 0.98), 1.0, 42),
    ]

    p1, p2, p3, p4 = [PREV_DIR / f"_tmp_{i}.png" for i in range(4)]
    render_scene(items_screen, p1, camera=(145, -210, 110), focus=(0, 2, 60))
    render_scene(items_screen, p2, camera=(0, -255, 65), focus=(0, 2, 60))
    render_scene(items_screen, p3, camera=(-150, 210, 110), focus=(0, 2, 60))
    render_scene(items_screen, p4, camera=(255, -15, 66), focus=(0, 6, 60))
    make_contact_sheet(
        [
            (p1, "v4.2   /   HOODIE   /   FRONT 3/4 (WITH HAIR)"),
            (p2, "v4.2   /   HOODIE   /   FRONT VIEW (TIGHT FIT + CURVED DECK)"),
            (p3, "v4.2   /   HOODIE   /   REAR 3/4 (WIDE BASE + OPEN USB-C ARCH)"),
            (p4, "v4.2   /   HOODIE   /   RIGHT SIDE (CLOSED SHIELD NECK + 360 CUP)"),
        ],
        PREV_DIR / "concept_c_v4_4view.png",
        grid=(2, 2),
    )

    # Dual-Mode Hero Comparison Sheet (With Hair Anime Pet vs Sleek No-Hair Cyber-Bot + Top-Down Hollow Neck Proof!)
    items_no_hair = [it for it in items_screen if it[0] is not world_polys["03_hair_crown_white"]]
    body_only = [(poly, COLORS[PART_COLOR_KEY[name]], 1.0, 42) for name, poly in body_parts.items()]
    body_only.extend((world_polys[s], COLORS["cyan"], 1.0, 42) for s in SOLES)
    dm1, dm2 = PREV_DIR / "_tmp_dm1.png", PREV_DIR / "_tmp_dm2.png"
    render_scene(items_no_hair, dm1, camera=(135, -205, 105), focus=(0, 2, 58))
    render_scene(body_only, dm2, camera=(0, -35, 165), focus=(0, 2, 20), up=(0, 1, 0))
    make_contact_sheet(
        [
            (dm1, "MODE B: NO-HAIR CYBER-BOT (DETACHABLE HAIR OFF)"),
            (dm2, "06 HOODIE    /    15.2 x 10.2 mm USB-C BORE"),
        ],
        PREV_DIR / "concept_c_v4_dualmode_hollow.png",
        grid=(2, 1),
    )

    # Cross-section cutaways
    cut_box = box_xyz(0.0, 95.0, -85.0, 85.0, -10.0, 150.0)
    cut_yz = [
        (poly_from_cq(shp.cut(cut_box)), COLORS[PART_COLOR_KEY[n]], 1.0, 42)
        for n, shp in assembled_world.items()
        if shp.cut(cut_box).Volume() > 0.1
    ]
    cut_yz.append((clip_poly_plane(world_polys["03_hair_crown_white"], (0, 0, 0), (-1, 0, 0)), COLORS["white"], 1.0, 70))
    cut_yz.append((poly_from_cq(dev_world.cut(cut_box)), (0.92, 0.93, 0.95), 1.0, 42))

    # Same connector envelope and rear bend as the engineering checks.
    y_usb = PARAMS["device"]["usbc_y_from_front"]
    plug = head_to_world(box_xyz(-6.2, 6.2, y_usb-3.4, y_usb+3.4, -51, -23.1))
    cord, _ = plug_bend()
    for part in (cord, plug):
        cut_yz.append((poly_from_cq(part.cut(cut_box)), (1., .49, .12), 1.0, 42))

    cut_top = box_xyz(-95.0, 95.0, -85.0, 85.0, 70.0, 160.0)
    cut_xy = [
        (poly_from_cq(shp.cut(cut_top)), COLORS[PART_COLOR_KEY[n]], 1.0, 42)
        for n, shp in assembled_world.items()
        if n != BODY and n not in SOLES and shp.cut(cut_top).Volume() > 0.1
    ]
    cut_xy.append((clip_poly_plane(world_polys["03_hair_crown_white"], (0, 0, 70), (0, 0, -1)), COLORS["white"], 1.0, 70))
    cut_xy.append((poly_from_cq(dev_world.cut(cut_top)), (0.92, 0.93, 0.95), 1.0, 42))
    cut_xy.extend(body_only)

    ps1, ps2 = PREV_DIR / "_tmp_syz.png", PREV_DIR / "_tmp_sxy.png"
    render_scene(cut_yz, ps1, camera=(240, -45, 68), focus=(0, 4, 60))
    render_scene(cut_xy, ps2, camera=(15, -90, 225), focus=(0, 4, 58), up=(0, 1, 0))
    make_contact_sheet(
        [(ps1, "USB-C    /    12.4 x 6.8 mm PLUG    /    4 mm CORD    /    R12"), (ps2, "HORIZONTAL SECTION    /    DEVICE AND HEADSET")],
        PREV_DIR / "concept_c_v4_sections.png",
        grid=(2, 1),
    )

    # 7-Module Exploded Assembly (including detached cyan shoe soles!)
    exp_offsets = {
        "01_head_shell_charcoal": (0, 0, 18),
        "02_rear_cover_charcoal": (0, 56, 18),
        "03_hair_crown_white": (0, -30, 46),
        "04_headset_arch_cyan": (0, 0, 82),
        "05a_keycap_left_orange": (-10, 0, 114),
        "05b_keycap_center_cyan": (0, 0, 118),
        "05c_keycap_right_white": (10, 0, 114),
        "06_body_seated_charcoal": (0, 0, -20),
        "07a_shoe_sole_left_cyan": (-16, -24, -12),
        "07b_shoe_sole_right_cyan": (26, -12, -14),
    }
    for key in body_parts:
        exp_offsets[key] = exp_offsets[BODY]
    exp_items = [
        (translate_poly(world_polys[n], exp_offsets[n]), COLORS[PART_COLOR_KEY[n]], 1.0, 70 if "hair" in n else 42)
        for n in world_polys
    ]
    exp_items.append((poly_from_cq(dev_world.translate(cq.Vector(0, 26, 18))), (0.90, 0.91, 0.93), 1.0, 42))
    render_scene(exp_items, PREV_DIR / "concept_c_v4_exploded.png", camera=(205, -280, 175), focus=(0, 5, 72), size=(1400, 1000))

    # Print-bed layout sheet (all 7 modules / 10 pieces!)
    bed_polys = {n: poly_from_cq(s) for n, s in print_ready.items() if n != BODY}
    bed_polys.update(body_parts)
    bed_polys["03_hair_crown_white"] = poly_from_stl(hair_print_stl)
    bed_positions = {
        "01_head_shell_charcoal": (-78, 46, 0),
        "02_rear_cover_charcoal": (-8, 46, 0),
        "06_body_seated_charcoal": (62, 46, 0),
        "07a_shoe_sole_left_cyan": (110, 58, 0),
        "07b_shoe_sole_right_cyan": (110, 34, 0),
        "03_hair_crown_white": (-62, -40, 0),
        "04_headset_arch_cyan": (34, -40, 0),
        "05a_keycap_left_orange": (98, -18, 0),
        "05b_keycap_center_cyan": (98, -40, 0),
        "05c_keycap_right_white": (98, -62, 0),
    }
    for key in body_parts:
        bed_positions[key] = bed_positions[BODY]
    bed_items = [
        (translate_poly(bed_polys[n], bed_positions[n]), COLORS[PART_COLOR_KEY[n]], 1.0, 70 if "hair" in n else 42)
        for n in bed_polys
    ]
    render_scene(bed_items, PREV_DIR / "concept_c_v4_printbed.png", camera=(25, -230, 225), focus=(16, 4, 20), size=(1400, 900))

    # Hidden drop-in tapered keyhole dovetail shoe-sole joint close-up inspection sheet
    boot_local = _ellipses([(z, 0, 0, x, y) for z, x, y in _BOOT_ROWS]).cut(
        box_xyz(-20, 20, -20, 20, SOLE_JOINT["z_boot_face"], 20)
    ).fuse(build_boot_tenon_local()).clean()
    sole_local = build_shoe_sole_local(with_pocket=True)
    sj1, sj2, sj3, sj4 = [PREV_DIR / f"_tmp_sj{i}.png" for i in range(4)]
    render_scene([(poly_from_cq(boot_local), COLORS["charcoal"], 1.0, 42)], sj1,
                 camera=(24, -18, 22), focus=(0, 0, 2.5), up=(0, 1, 0), size=(700, 700))
    render_scene([(poly_from_cq(sole_local), COLORS["cyan"], 1.0, 42)], sj2,
                 camera=(16, -12, -26), focus=(0, 0, 5.5), up=(0, 1, 0), size=(700, 700))
    cut_y_sj = box_xyz(-20, 20, SOLE_JOINT["rib_y_mid"], 20, -20, 20)
    render_scene([
        (poly_from_cq(boot_local.cut(cut_y_sj)), COLORS["charcoal"], 1.0, 42),
        (poly_from_cq(sole_local.cut(cut_y_sj)), COLORS["cyan"], 1.0, 42),
    ], sj3, camera=(0, 35, 5.0), focus=(0, SOLE_JOINT["rib_y_mid"], 4.5), up=(0, 0, 1), size=(700, 700))
    cut_x_sj = box_xyz(0.0, 20, -20, 20, -20, 20)
    render_scene([
        (poly_from_cq(boot_local.cut(cut_x_sj)), COLORS["charcoal"], 1.0, 42),
        (poly_from_cq(sole_local.cut(cut_x_sj)), COLORS["cyan"], 1.0, 42),
    ], sj4, camera=(38, 0, 4.5), focus=(0, 0, 3.5), up=(0, 1, 0), size=(700, 700))
    make_contact_sheet([
        (sj1, "06 BOOT    /    SELF-SUPPORTING DOVETAIL TENON"),
        (sj2, "07a/b SOLE    /    HIDDEN KEYHOLE POCKET (FLAT BED)"),
        (sj3, "XZ SECTION    /    45° DOVETAIL INTERLOCK & DETENT"),
        (sj4, "YZ SECTION    /    42° RAMP, FLUSH SEAM & +0.15mm GAP"),
    ], PREV_DIR / "concept_c_v4_sole_joint.png", grid=(2, 2))

    for p in (p1, p2, p3, p4, ps1, ps2, dm1, dm2, sj1, sj2, sj3, sj4):
        if p.exists():
            p.unlink()
    print("v4.2 renders saved to", PREV_DIR, flush=True)


if __name__ == "__main__":
    main()
