"""Export a ready-to-inspect Blender 5.2 studio assembly (`output/BLEND/AnnieBaby_v4.2_Assembly.blend`).

Collections inside the saved `.blend`:
  - `01 · 整机装配` : All 10 parts in exact assembled world coordinates with matte-PLA & 3-color hoodie materials,
                     plus glowing AMOLED face display (all parented under `AnnieBaby` empty).
  - `02 · 原始发束（融合前）` : All raw pre-boolean sculpted hair locks (hidden in viewport & render by default).
  - `03 · 摄影棚` : Neutral studio floor, 3-point softbox lighting, and orthographic inspection camera.

Usage:
    python cad/export_blend.py [--render-dir <dir>] [--samples 16]
"""
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAD_DIR = ROOT / "cad"
OUT_DIR = ROOT / "output"
BLEND_DIR = OUT_DIR / "BLEND"
BLEND_PATH = BLEND_DIR / "AnnieBaby_v4.2_Assembly.blend"


BLENDER_EXPORT_SCRIPT = r'''
import json
import math
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

argv = sys.argv
sep = argv.index("--")
mesh_dir = Path(argv[sep + 1])
blend_out = Path(argv[sep + 2])
cad_dir = Path(argv[sep + 3])
params = json.loads(Path(argv[sep + 4]).read_text(encoding="utf-8"))
render_dir = Path(argv[sep + 5]) if len(argv) > sep + 5 and argv[sep + 5] else None
samples = int(argv[sep + 6]) if len(argv) > sep + 6 else 16

sys.path.insert(0, str(cad_dir))
from sculpt_hair_blender import build_cloud_bob_parts

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "AnnieBaby · 整机数模"
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = -0.35

# Create structured collections
def make_col(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

col_assy = make_col("01 · 整机装配")
col_raw = make_col("02 · 原始发束（融合前）")
col_studio = make_col("03 · 摄影棚")

def make_pla_mat(name, rgb, roughness=0.36, spec=0.45, subsurf=0.0, coat=0.06):
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if subsurf > 0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = subsurf
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.8
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    return mat

def make_emissive_mat(name, rgb, strength=5.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

C = params["colors_rgb"]
mats = {
    "charcoal": make_pla_mat("PLA_Charcoal", (0.14, 0.17, 0.22), roughness=0.36, coat=0.06),
    "white": make_pla_mat("PLA_WarmWhite", (0.94, 0.93, 0.90), roughness=0.40, subsurf=0.08, coat=0.04),
    "cyan": make_pla_mat("PLA_Cyan", (0.17, 0.67, 0.83), roughness=0.32, coat=0.10),
    "orange": make_pla_mat("PLA_Orange", (0.94, 0.44, 0.17), roughness=0.32, coat=0.10),
    "glass": make_pla_mat("AMOLED_Glass", (0.002, 0.003, 0.006), roughness=0.12, spec=0.18, coat=0.30),
    "eye": make_emissive_mat("AMOLED_Eye_Cyan", (0.38, 0.88, 1.0), strength=4.2),
    "spark": make_emissive_mat("AMOLED_Spark_White", (1.0, 1.0, 1.0), strength=5.0),
    "blush": make_emissive_mat("AMOLED_Blush_Pink", (1.0, 0.48, 0.58), strength=3.0),
}

root = bpy.data.objects.new("AnnieBaby", None)
col_assy.objects.link(root)

# Head-local -> World rigid transform matching common.head_to_world()
tilt_rad = math.radians(-params["head"]["tilt_deg"])
neck_y = params["head"]["neck_y"]
out_h = params["head"]["outer_z"]
neck_z = params["body"]["neck_z_top"]
head_y = params["body"].get("head_world_y", -1.5)
head_mat = (
    Matrix.Translation((0.0, head_y, neck_z))
    @ Matrix.Rotation(tilt_rad, 4, "X")
    @ Matrix.Translation((0.0, -neck_y, out_h / 2.0))
)
head_loc, head_quat, _ = head_mat.decompose()
head_euler = head_quat.to_euler("XYZ")

def move_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def import_part(stl_path, name, mat_key, smooth=True, local_to_head=False):
    bpy.ops.wm.stl_import(filepath=str(stl_path))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.clear()
    obj.data.materials.append(mats[mat_key])
    for p in obj.data.polygons:
        p.use_smooth = smooth
    move_to_col(obj, col_assy)
    obj.parent = root
    if local_to_head:
        obj.location = head_loc
        obj.rotation_euler = head_euler
    return obj

# 1. Painted 3-color hoodie body (exact per-triangle palette matching P5 3MF!)
def build_painted_hoodie():
    raw_tris = np.fromfile(
        mesh_dir / "06_body_seated_charcoal.stl",
        offset=84,
        dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")],
    )["v"].reshape(-1, 3, 3)
    runs = json.loads((mesh_dir / "paint.json").read_text(encoding="utf-8"))
    me = bpy.data.meshes.new("06_body_seated_charcoal")
    me.from_pydata(raw_tris.reshape(-1, 3).tolist(), [], np.arange(len(raw_tris) * 3).reshape(-1, 3).tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    order = ("charcoal", "white", "cyan")
    for k in order:
        me.materials.append(mats[k])
    idx = [order.index(c) for c, n in runs for _ in range(n)]
    me.polygons.foreach_set("material_index", idx)
    me.update()
    obj = bpy.data.objects.new("06_body_seated_charcoal", me)
    col_assy.objects.link(obj)
    obj.parent = root
    return obj

build_painted_hoodie()

# 2. All remaining assembled mechanical parts + head-local hair + AMOLED face
part_specs = [
    ("01_head_shell_charcoal", "charcoal", False, False),
    ("02_rear_cover_charcoal", "charcoal", False, False),
    ("03_hair_crown_white", "white", True, True),
    ("04_headset_arch_cyan", "cyan", False, False),
    ("05a_keycap_left_orange", "orange", False, False),
    ("05b_keycap_center_cyan", "cyan", False, False),
    ("05c_keycap_right_white", "white", False, False),
    ("07a_shoe_sole_left_cyan", "cyan", True, False),
    ("07b_shoe_sole_right_cyan", "cyan", True, False),
    ("screen_glass", "glass", False, False),
    ("eye_left", "eye", False, False),
    ("eye_right", "eye", False, False),
    ("spark_left", "spark", False, False),
    ("spark_right", "spark", False, False),
    ("blush_left", "blush", False, False),
    ("blush_right", "blush", False, False),
    ("smile_mouth", "eye", False, False),
]
for pname, mkey, sm, is_head_local in part_specs:
    p = mesh_dir / f"{pname}.stl"
    if p.exists():
        import_part(p, pname, mkey, smooth=sm, local_to_head=is_head_local)

# 3. Pre-boolean raw hair locks in collection 02 (hidden by default so user can inspect/edit locks freely!)
raw_parts = build_cloud_bob_parts()
for rp in raw_parts:
    move_to_col(rp, col_raw)
    rp.parent = root
    rp.location = head_loc
    rp.rotation_euler = head_euler
    rp.data.materials.clear()
    rp.data.materials.append(mats["white"])
    for poly in rp.data.polygons:
        poly.use_smooth = True
col_raw.hide_viewport = True
col_raw.hide_render = True

# 4. Studio floor, world backdrop, 3-point softbox lighting, and camera
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.14, 0.16, 0.19, 1.0)
bg.inputs["Strength"].default_value = 0.65

bpy.ops.mesh.primitive_plane_add(size=1200.0, location=(0.0, 0.0, 0.0))
floor = bpy.context.active_object
floor.name = "Studio_Floor"
floor_mat = make_pla_mat("Studio_Floor_Mat", (0.58, 0.54, 0.49), roughness=0.72, spec=0.15, coat=0.0)
floor.data.materials.append(floor_mat)
move_to_col(floor, col_studio)

def add_area_light(name, loc, target, energy, color, size):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col_studio.objects.link(lo)

add_area_light("Key_Softbox", (-170, -145, 255), (0, 0, 56), 1350000, (1.0, 0.94, 0.87), 190)
add_area_light("Fill_Reflector", (180, -130, 148), (0, 0, 56), 460000, (0.82, 0.90, 1.0), 170)
add_area_light("Rim_Backlight", (90, 155, 230), (0, 0, 56), 1450000, (1.0, 0.97, 0.92), 160)

cam_data = bpy.data.cameras.new("Camera")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 140.0
cam_obj = bpy.data.objects.new("Camera", cam_data)
cam_obj.location = Vector((0.0, -525.0, 144.0))
cam_obj.rotation_euler = (Vector((0.0, 0.0, 60.0)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
col_studio.objects.link(cam_obj)
scene.camera = cam_obj

bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version = 0
blend_out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))
print("EXPORTED_BLEND:", blend_out, flush=True)

# Optional multi-angle studio inspection renders (including worm's-eye underside check!)
if render_dir is not None:
    render_dir.mkdir(parents=True, exist_ok=True)
    scene.cycles.samples = samples
    scene.render.resolution_x = 760
    scene.render.resolution_y = 760
    scene.render.image_settings.file_format = "PNG"
    views = [
        ("01_rear34.png", 142.0, 142.0),
        ("02_front.png", 0.0, 138.0),
        ("03_side.png", -78.0, 142.0),
        ("04_hero34.png", 26.0, 128.0),
    ]
    for fname, yaw_deg, scale in views:
        root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = scale
        bpy.context.view_layer.update()
        scene.render.filepath = str(render_dir / fname)
        bpy.ops.render.render(write_still=True)

    # Worm's-eye underside bangs check
    root.rotation_euler = (0.0, 0.0, 0.0)
    floor.hide_render = True
    cam_data.type = "PERSP"
    cam_data.lens = 65.0
    cam_obj.location = Vector((-40.0, -185.0, -10.0))
    cam_obj.rotation_euler = (Vector((0.0, -8.0, 82.0)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    scene.render.filepath = str(render_dir / "05_wormseye.png")
    bpy.ops.render.render(write_still=True)
    print("INSPECT_RENDERS_DONE:", render_dir, flush=True)
'''


def export_blend(render_dir: Path = None, samples: int = 16):
    sys.path.insert(0, str(CAD_DIR))
    import cadquery as cq
    from common import PARAMS, head_to_world, rrect_extrude_y, cyl_y
    from build_all import build_all_parts, STL_DIR
    from part_hair import BLENDER_EXE

    assert BLENDER_EXE.is_file(), f"Blender 5.2 not found: {BLENDER_EXE}"
    _, assembled_world, _, hair_local_stl, _ = build_all_parts(rebuild_hair=False)

    # AMOLED screen display geometry (matching render_hero_blender.py)
    screen_glass = head_to_world(rrect_extrude_y(42.0, 42.0, 4.2, -0.05, 0.5))
    eye_l = head_to_world(rrect_extrude_y(7.0, 12.6, 3.4, -0.22, 0.40, cx=-9.2, cz=3.0))
    eye_r = head_to_world(rrect_extrude_y(7.0, 12.6, 3.4, -0.22, 0.40, cx=9.2, cz=3.0))
    spark_l = head_to_world(rrect_extrude_y(2.4, 2.4, 1.15, -0.34, 0.36, cx=-10.6, cz=6.4))
    spark_r = head_to_world(rrect_extrude_y(2.4, 2.4, 1.15, -0.34, 0.36, cx=7.8, cz=6.4))
    blush_l = head_to_world(rrect_extrude_y(5.4, 2.4, 1.15, -0.22, 0.38, cx=-13.6, cz=-4.8))
    blush_r = head_to_world(rrect_extrude_y(5.4, 2.4, 1.15, -0.22, 0.38, cx=13.6, cz=-4.8))
    sm_outer = cyl_y(-0.22, 0.38, 4.0, cx=0.0, cz=-3.2)
    sm_inner = cyl_y(-0.30, 0.54, 2.5, cx=0.0, cz=-3.2)
    sm_clip = rrect_extrude_y(10.0, 5.0, 0.5, -0.35, 0.70, cx=0.0, cz=-6.0)
    smile_m = head_to_world(sm_outer.cut(sm_inner).intersect(sm_clip))

    with tempfile.TemporaryDirectory(prefix="anniebaby_blend_") as td:
        tmp = Path(td)
        paint = json.loads((OUT_DIR / "verification" / "build_manifest.json").read_text("utf-8"))["body_paint"]
        body_stl = STL_DIR / "06_body_seated_charcoal.stl"
        assert hashlib.sha256(body_stl.read_bytes()).hexdigest() == paint["stl_sha256"]
        shutil.copyfile(body_stl, tmp / body_stl.name)
        (tmp / "paint.json").write_text(json.dumps(paint["face_runs"]), encoding="utf-8")

        for name, shp in assembled_world.items():
            if name == "06_body_seated_charcoal":
                continue
            cq.exporters.export(shp, str(tmp / f"{name}.stl"), tolerance=0.04, angularTolerance=0.12)
        for name, shp in (
            ("screen_glass", screen_glass),
            ("eye_left", eye_l),
            ("eye_right", eye_r),
            ("spark_left", spark_l),
            ("spark_right", spark_r),
            ("blush_left", blush_l),
            ("blush_right", blush_r),
            ("smile_mouth", smile_m),
        ):
            cq.exporters.export(shp, str(tmp / f"{name}.stl"), tolerance=0.04, angularTolerance=0.12)
        shutil.copyfile(hair_local_stl, tmp / "03_hair_crown_white.stl")

        params_path = tmp / "params.json"
        params_path.write_text(json.dumps(PARAMS), encoding="utf-8")
        script_path = tmp / "make_blend.py"
        script_path.write_text(BLENDER_EXPORT_SCRIPT, encoding="utf-8")

        BLEND_DIR.mkdir(parents=True, exist_ok=True)
        cmd = [
            str(BLENDER_EXE),
            "--background",
            "--factory-startup",
            "--threads", "6",
            "--python-exit-code", "1",
            "--python", str(script_path),
            "--",
            str(tmp),
            str(BLEND_PATH),
            str(CAD_DIR),
            str(params_path),
            str(render_dir) if render_dir else "",
            str(samples),
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        if res.returncode != 0:
            print(res.stdout[-3000:], flush=True)
            raise RuntimeError("Blender .blend export failed!")
        for line in res.stdout.splitlines():
            if any(k in line for k in ("EXPORTED_BLEND", "INSPECT_RENDERS_DONE", "Saved:")):
                print(" ", line, flush=True)
    return BLEND_PATH


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-dir", type=Path, default=None)
    parser.add_argument("--samples", type=int, default=14)
    args = parser.parse_args()
    export_blend(render_dir=args.render_dir, samples=args.samples)
