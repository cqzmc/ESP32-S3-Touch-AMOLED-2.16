"""Photorealistic Blender 5.2 Cycles Studio Hero Promo Renderer for AnnieBaby Concept C v4.1.

Exports exact v4.1 world-space CadQuery B-Rep meshes + Blender vinyl hair sculpt, then renders
a 16:9 (1920x1080) dual-mode studio hero showcase (`output/previews/hero.png`) on a warm dark
walnut desk with realistic matte PLA Basic materials, soft Cycles shadows, and glowing cyan
AMOLED pixel eyes — 100% genuine CAD geometry!

Usage:
    python cad/render_hero_blender.py
"""
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAD_DIR = ROOT / "cad"
OUT_PREV = ROOT / "output" / "previews"
OUT_PREV.mkdir(parents=True, exist_ok=True)
BLENDER_EXE = Path(os.environ.get("BLENDER_EXE", r"D:\Program Files\Blender Foundation\Blender 5.2\blender.exe"))


BLENDER_SCRIPT = r'''
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler

argv = sys.argv
sep = argv.index("--")
mesh_dir = Path(argv[sep + 1])
out_png = Path(argv[sep + 2])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.025
scene.cycles.sample_clamp_direct = 10.0
scene.cycles.sample_clamp_indirect = 4.0
scene.cycles.use_denoising = False
if hasattr(scene.cycles, "use_auto_tile"):
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 512
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 1
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.55


def make_pla_mat(name, rgba, roughness=0.40, specular=0.45, subsurf=0.0, coat=0.04):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgba, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if subsurf > 0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = subsurf
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.8
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.25
    return mat


def make_glass_screen_mat():
    mat = bpy.data.materials.new("AMOLED_Glass")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.008, 0.011, 0.016, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.9
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    return mat


def make_emissive_mat(name, rgba, strength=7.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgba, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_walnut_desk_mat():
    mat = bpy.data.materials.new("Walnut_Desk")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.008, 0.065, 0.05)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    noise.inputs["Distortion"].default_value = 1.4

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 1.6
    wave.inputs["Distortion"].default_value = 6.5
    wave.inputs["Detail"].default_value = 4.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (0.068, 0.038, 0.022, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.195, 0.112, 0.062, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.3

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.34
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    return mat


def make_studio_backdrop_mat():
    mat = bpy.data.materials.new("Studio_Wall")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.024, 0.032, 0.044, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    return mat


mats = {
    "charcoal": make_pla_mat("PLA_Charcoal", (0.065, 0.078, 0.095), roughness=0.40, specular=0.45, coat=0.06),
    "white": make_pla_mat("PLA_White_Hair", (0.86, 0.87, 0.89), roughness=0.38, specular=0.42, subsurf=0.10, coat=0.05),
    "cyan": make_pla_mat("PLA_Cyan", (0.055, 0.48, 0.64), roughness=0.34, specular=0.52, coat=0.10),
    "orange": make_pla_mat("PLA_Orange", (0.86, 0.25, 0.06), roughness=0.36, specular=0.50, coat=0.08),
    "screen": make_glass_screen_mat(),
    "eye_cyan": make_emissive_mat("Eye_Cyan", (0.12, 0.88, 1.00), strength=5.5),
    "eye_warm": make_emissive_mat("Eye_Blush", (0.98, 0.42, 0.56), strength=2.6),
    "device": make_pla_mat("Factory_White", (0.78, 0.80, 0.83), roughness=0.35),
}

PART_MAT = {
    "01_head_shell_charcoal": "charcoal",
    "02_rear_cover_charcoal": "charcoal",
    "03_hair_crown_white": "white",
    "04_headset_arch_cyan": "cyan",
    "05a_keycap_left_orange": "orange",
    "05b_keycap_center_cyan": "cyan",
    "05c_keycap_right_white": "white",
    "06_body_seated_charcoal": "charcoal",
    "screen_glass": "screen",
    "eye_left": "eye_cyan",
    "eye_right": "eye_cyan",
    "blush_left": "eye_warm",
    "blush_right": "eye_warm",
    "wink_right": "eye_cyan",
}


def import_part(stl_path, name, mat_key, smooth=True):
    bpy.ops.wm.stl_import(filepath=str(stl_path))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.clear()
    obj.data.materials.append(mats[mat_key])
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = True
        if name != "03_hair_crown_white":
            mod = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
            mod.split_angle = math.radians(38.0)
    return obj


def spawn_unit(prefix, loc_xyz, rot_z_deg, include_hair=True, wink=False):
    root = bpy.data.objects.new(f"{prefix}_root", None)
    bpy.context.collection.objects.link(root)
    root.location = Vector(loc_xyz)
    root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")

    parts = [
        "01_head_shell_charcoal",
        "02_rear_cover_charcoal",
        "04_headset_arch_cyan",
        "05a_keycap_left_orange",
        "05b_keycap_center_cyan",
        "05c_keycap_right_white",
        "06_body_seated_charcoal",
        "screen_glass",
        "eye_left",
        "blush_left",
        "blush_right",
    ]
    parts.append("wink_right" if wink else "eye_right")
    if include_hair:
        parts.append("03_hair_crown_white")

    for pname in parts:
        p = mesh_dir / f"{pname}.stl"
        if not p.is_file():
            continue
        obj = import_part(p, f"{prefix}_{pname}", PART_MAT[pname], smooth=True)
        obj.parent = root
    return root


# 1. Spawn Hero Duo with generous spacing so BOTH full-body figures + desk + top keycaps frame cleanly!
#    Left-Center Hero: Mode A WITH removable white vinyl hair (primary focal subject!)
#    Right-Back Companion: Mode B WITHOUT hair (sleek Cyber-Bot twin showing dual-mode freedom!)
spawn_unit("Hero_WithHair", (-48.0, -6.0, 0.0), rot_z_deg=18.0, include_hair=True, wink=False)
spawn_unit("Twin_CyberBot", (52.0, 14.0, 0.0), rot_z_deg=-20.0, include_hair=False, wink=True)

# 2. Desk plane (Z = 0) + Curved dark studio cyclorama wall behind
bpy.ops.mesh.primitive_plane_add(size=1600.0, location=(0.0, 60.0, 0.0))
desk = bpy.context.active_object
desk.name = "Desk"
desk.data.materials.append(make_walnut_desk_mat())

bpy.ops.mesh.primitive_plane_add(size=1600.0, location=(0.0, 260.0, 220.0), rotation=(math.radians(90.0), 0.0, 0.0))
wall = bpy.context.active_object
wall.name = "BackWall"
wall.data.materials.append(make_studio_backdrop_mat())

# 3. World Ambient (subtle dark cool navy)
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.020, 0.028, 0.040, 1.0)
bg.inputs["Strength"].default_value = 0.75

# 4. Studio 3-Point + Warm Amber/Cool Cyan Rim Lighting (matching ESP32-P4-7B hero luxury aesthetic!)
def add_area_light(name, loc, target, energy, color, size_x, size_y=None):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE" if size_y else "SQUARE"
    ld.size = size_x
    if size_y:
        ld.size_y = size_y
    lo = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(lo)
    lo.location = Vector(loc)
    direction = Vector(target) - lo.location
    lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lo


# Warm golden key light (front-left-high) -> carves silky hair locks & warm wood reflections, avoids right screen glare!
add_area_light("Key_Warm", (-210.0, -180.0, 220.0), (-5.0, 0.0, 56.0), energy=185000.0, color=(1.00, 0.90, 0.78), size_x=170.0, size_y=130.0)
# High side cool fill (far right-high so it illuminates Cyber-Bot body & cyan headset WITHOUT glaring off flat glass!)
add_area_light("Fill_Cool", (265.0, -45.0, 195.0), (40.0, 10.0, 56.0), energy=95000.0, color=(0.74, 0.89, 1.00), size_x=170.0, size_y=130.0)
# Crisp overhead keycap & hair crown highlight
add_area_light("Top_Rim", (0.0, 20.0, 290.0), (0.0, 0.0, 95.0), energy=72000.0, color=(0.96, 0.98, 1.00), size_x=220.0, size_y=110.0)
# Warm amber backdrop glow on left wall + cool teal glow on right wall (echoes P4 hero backdrop!)
add_area_light("Wall_Glow_Warm", (-145.0, 165.0, 130.0), (-125.0, 260.0, 95.0), energy=95000.0, color=(1.00, 0.58, 0.28), size_x=140.0, size_y=110.0)
add_area_light("Wall_Glow_Cyan", (165.0, 165.0, 125.0), (145.0, 260.0, 90.0), energy=88000.0, color=(0.18, 0.72, 1.00), size_x=140.0, size_y=110.0)
# Dedicated rear rim lights to outline hair silhouette & charcoal hoodies cleanly against dark backdrop
add_area_light("Back_Rim_L", (-150.0, 130.0, 135.0), (-45.0, 0.0, 62.0), energy=80000.0, color=(0.88, 0.94, 1.00), size_x=110.0, size_y=110.0)
add_area_light("Back_Rim_R", (150.0, 140.0, 135.0), (50.0, 14.0, 62.0), energy=75000.0, color=(0.72, 0.90, 1.00), size_x=110.0, size_y=110.0)

# 5. Wide-Framed 58mm Studio Portrait Camera capturing FULL bodies, keycaps, desk reflections & bokeh backdrop!
cam_data = bpy.data.cameras.new("HeroCam")
cam_data.lens = 58.0
cam_data.sensor_width = 36.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 445.0
cam_data.dof.aperture_fstop = 5.6
cam_obj = bpy.data.objects.new("HeroCam", cam_data)
bpy.context.collection.objects.link(cam_obj)
scene.camera = cam_obj

cam_pos = Vector((2.0, -445.0, 122.0))
cam_tgt = Vector((2.0, 4.0, 56.0))
cam_obj.location = cam_pos
cam_obj.rotation_euler = (cam_tgt - cam_pos).to_track_quat("-Z", "Y").to_euler()

scene.render.filepath = str(out_png)
bpy.ops.render.render(write_still=True)
print(f"[HERO] Rendered studio hero banner to {out_png}", flush=True)
'''


def main():
    sys.path.insert(0, str(CAD_DIR))
    import cadquery as cq
    from common import PARAMS, head_to_world, rrect_extrude_y
    from build_all import build_all_parts

    assert BLENDER_EXE.is_file(), f"Blender 5.2 not found: {BLENDER_EXE}"
    _, assembled_world, _, hair_local_stl, _ = build_all_parts(rebuild_hair=False)

    # Build crisp AMOLED glass plate + glowing cyan digital eyes & subtle blush marks (head-local -> world)
    screen_glass = head_to_world(rrect_extrude_y(42.0, 42.0, 4.2, -0.05, 0.5))
    eye_l = head_to_world(rrect_extrude_y(6.2, 13.0, 3.0, -0.25, 0.45, cx=-9.2, cz=2.2))
    eye_r = head_to_world(rrect_extrude_y(6.2, 13.0, 3.0, -0.25, 0.45, cx=9.2, cz=2.2))
    # Cute winking "^" right eye for the Cyber-Bot companion!
    wink_r = head_to_world(rrect_extrude_y(8.0, 2.8, 1.3, -0.25, 0.45, cx=9.2, cz=2.8))
    blush_l = head_to_world(rrect_extrude_y(4.8, 1.9, 0.9, -0.22, 0.40, cx=-13.2, cz=-6.2))
    blush_r = head_to_world(rrect_extrude_y(4.8, 1.9, 0.9, -0.22, 0.40, cx=13.2, cz=-6.2))

    # Transform hair_local_stl into world coordinates via OpenCASCADE/trimesh-free direct binary STL transform
    import struct
    import numpy as np

    tilt = math.radians(-PARAMS["head"]["tilt_deg"])
    neck_y = PARAMS["head"]["neck_y"]
    out_h = PARAMS["head"]["outer_z"]
    neck_z = PARAMS["body"]["neck_z_top"]
    ct, st = math.cos(tilt), math.sin(tilt)

    def xform_stl_head_to_world(src: Path, dst: Path):
        data = src.read_bytes()
        n = struct.unpack("<I", data[80:84])[0]
        dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        arr = np.frombuffer(data, dtype=dt, offset=84, count=n).copy()
        v = arr["v"].reshape(-1, 3).astype(np.float64)
        # Match common.head_to_world(): translate(0, -neck_y, out_h/2) -> rotateX(-tilt_deg) -> translate(0, 2.0, neck_z)
        y1 = v[:, 1] - neck_y
        z1 = v[:, 2] + out_h / 2.0
        y2 = y1 * ct - z1 * st + 2.0
        z2 = y1 * st + z1 * ct + neck_z
        v[:, 1] = y2
        v[:, 2] = z2
        arr["v"] = v.reshape(n, 3, 3).astype(np.float32)
        # Recompute normals
        p0, p1, p2 = arr["v"][:, 0], arr["v"][:, 1], arr["v"][:, 2]
        nrm = np.cross(p1 - p0, p2 - p0)
        ln = np.linalg.norm(nrm, axis=1, keepdims=True)
        arr["n"] = np.where(ln > 1e-8, nrm / np.maximum(ln, 1e-8), 0.0).astype(np.float32)
        with dst.open("wb") as f:
            f.write(b"AnnieBaby v4.1 World Hair".ljust(80, b"\x00"))
            f.write(struct.pack("<I", n))
            f.write(arr.tobytes())

    with tempfile.TemporaryDirectory(prefix="anniebaby_hero_") as td:
        tmp = Path(td)
        for name, shp in assembled_world.items():
            cq.exporters.export(shp, str(tmp / f"{name}.stl"), tolerance=0.04, angularTolerance=0.12)
        for name, shp in (
            ("screen_glass", screen_glass),
            ("eye_left", eye_l),
            ("eye_right", eye_r),
            ("wink_right", wink_r),
            ("blush_left", blush_l),
            ("blush_right", blush_r),
        ):
            cq.exporters.export(shp, str(tmp / f"{name}.stl"), tolerance=0.04, angularTolerance=0.12)
        xform_stl_head_to_world(hair_local_stl, tmp / "03_hair_crown_white.stl")

        script_path = tmp / "blender_hero.py"
        script_path.write_text(BLENDER_SCRIPT, encoding="utf-8")
        out_png = OUT_PREV / "hero.png"
        cmd = [
            str(BLENDER_EXE),
            "--background",
            "--factory-startup",
            "--threads", "8",
            "--python-exit-code", "1",
            "--python", str(script_path),
            "--",
            str(tmp),
            str(out_png),
        ]
        print("Rendering 1600x900 tiled Cycles studio hero banner in Blender 5.2...", flush=True)
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        if res.returncode != 0:
            print(res.stdout[-3000:], flush=True)
            raise RuntimeError("Blender hero render failed!")
        for line in res.stdout.splitlines():
            if "[HERO]" in line or "Time:" in line:
                print(" ", line, flush=True)


if __name__ == "__main__":
    main()
