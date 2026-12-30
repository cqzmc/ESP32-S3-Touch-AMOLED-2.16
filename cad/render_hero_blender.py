"""Photorealistic Golden-Hour Kawaii Blender 5.2 Cycles Hero Renderer for AnnieBaby Concept C v4.2.

Renders a warm, sun-drenched Pop Mart / designer-toy style 16:9 (1600x900) desktop showcase
(`output/previews/hero.png`) directly from the genuine v4.2 CadQuery + Blender CAD geometry:
  - Both units use the actual painted hoodie mesh from the print kit.
  - True deep glossy jet-black AMOLED screen with twinkling cyan eyes, rosy blush & happy curved smile.
  - Golden-hour directional morning sunbeams streaming through an oak window with dreamy backlit green/gold
    garden bokeh, warm honey-oak wood desk, and soft shallow-DOF peach succulent & warm ambient globe.

Usage:
    python cad/render_hero_blender.py
"""
import math
import os
import struct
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
import json
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv
sep = argv.index("--")
mesh_dir = Path(argv[sep + 1])
out_png = Path(argv[sep + 2])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 20
scene.cycles.debug_use_compact_bvh = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.035
scene.cycles.sample_clamp_direct = 14.0
scene.cycles.sample_clamp_indirect = 5.0
scene.cycles.use_denoising = True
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
    try:
        scene.view_settings.look = "AgX - High Contrast"
    except Exception:
        pass
scene.view_settings.exposure = 0.05


def make_pla_mat(name, rgba, roughness=0.36, specular=0.46, subsurf=0.0, coat=0.08):
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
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
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    return mat


def make_glass_screen_mat():
    """True deep piano-black AMOLED glass that stays crisp jet-black even in bright daylight!"""
    mat = bpy.data.materials.new("AMOLED_Glass")
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.001, 0.002, 0.004, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.28
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    return mat


def make_emissive_mat(name, rgba, strength=6.5):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgba, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_sunlit_oak_desk_mat():
    """Warm honey-oak sunlit desktop with subtle organic grain & satin morning sheen."""
    mat = bpy.data.materials.new("Sunlit_Honey_Oak")
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.0018, 0.011, 0.01)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 0.8

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 0.55
    wave.inputs["Distortion"].default_value = 5.5
    wave.inputs["Detail"].default_value = 3.0

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.55

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (0.44, 0.27, 0.14, 1.0)
    ramp.color_ramp.elements[1].position = 0.86
    ramp.color_ramp.elements[1].color = (0.68, 0.46, 0.25, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.022
    bump.inputs["Distance"].default_value = 0.25

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs[2])
    nt.links.new(noise.outputs["Fac"], mix.inputs[3])
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.30
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.32
        bsdf.inputs["Coat Roughness"].default_value = 0.20
    return mat


def make_garden_sunshine_backdrop_mat():
    """Dreamy glowing morning garden backdrop seen through the sunny window (lush sunlit green foliage + warm golden sky!)."""
    mat = bpy.data.materials.new("Garden_Sunshine_Backdrop")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.65

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")

    # Use World/Object Z (0..260 mm spans the exact visible window opening!)
    mp_z = nt.nodes.new("ShaderNodeMapRange")
    mp_z.inputs["From Min"].default_value = -20.0
    mp_z.inputs["From Max"].default_value = 250.0

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.012
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.55

    mix_fac = nt.nodes.new("ShaderNodeMix")
    mix_fac.data_type = "FLOAT"
    mix_fac.inputs["Factor"].default_value = 0.30

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = (0.24, 0.44, 0.18, 1.0)  # deep sunlit warm olive-emerald garden leaves
    e1 = ramp.color_ramp.elements.new(0.38)
    e1.color = (0.72, 0.72, 0.32, 1.0)                            # sun-drenched warm golden-leaf glow
    e2 = ramp.color_ramp.elements.new(0.68)
    e2.color = (1.00, 0.80, 0.46, 1.0)                            # golden-hour warm honey sunshine
    ramp.color_ramp.elements[-1].position = 0.96
    ramp.color_ramp.elements[-1].color = (1.00, 0.93, 0.76, 1.0) # creamy warm morning sunlight sky

    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mp_z.inputs["Value"])
    nt.links.new(mp_z.outputs["Result"], mix_fac.inputs[2])
    nt.links.new(noise.outputs["Fac"], mix_fac.inputs[3])
    nt.links.new(mix_fac.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


# Adorable Pop Mart Designer-Toy Color Palette (Silky Zero-Grain Matte-Satin PLA — Warm Cream & Pastel Sky Bodies!)
mats = {
    "visor_slate": make_pla_mat("PLA_SoftSlate", (0.055, 0.075, 0.112), roughness=0.34, specular=0.48, coat=0.14),
    "body_cream": make_pla_mat("PLA_WarmMilkCream", (0.97, 0.92, 0.84), roughness=0.34, specular=0.45, subsurf=0.0, coat=0.12),
    "graphic": make_pla_mat("PLA_Graphite", (0.046, 0.062, 0.089), roughness=0.43),
    "hair_white": make_pla_mat("PLA_SnowVinylHair", (0.98, 0.96, 0.93), roughness=0.34, specular=0.42, subsurf=0.0, coat=0.10),
    "cyan": make_pla_mat("PLA_MacaronCyan", (0.032, 0.46, 0.65), roughness=0.28, specular=0.55, coat=0.20),
    "orange": make_pla_mat("PLA_TangerineCoral", (0.97, 0.34, 0.11), roughness=0.30, specular=0.52, coat=0.18),
    "key_white": make_pla_mat("PLA_PureKeyWhite", (0.97, 0.97, 0.98), roughness=0.30, specular=0.50, coat=0.14),
    "screen": make_glass_screen_mat(),
    "eye_cyan": make_emissive_mat("Eye_Cyan", (0.08, 0.88, 1.00), strength=6.8),
    "eye_spark": make_emissive_mat("Eye_Sparkle", (0.98, 1.00, 1.00), strength=10.5),
    "blush_pink": make_emissive_mat("Blush_Pink", (1.00, 0.36, 0.56), strength=3.8),
    "pot_terracotta": make_pla_mat("Pot_Terracotta", (0.86, 0.45, 0.29), roughness=0.46, coat=0.12),
    "soil": make_pla_mat("Soil", (0.12, 0.08, 0.05), roughness=0.95, coat=0.0),
    "leaf_jade": make_pla_mat("Leaf_Jade", (0.22, 0.52, 0.20), roughness=0.36, subsurf=0.0, coat=0.14),
    "wood_window": make_pla_mat("Window_WarmOak", (0.50, 0.31, 0.15), roughness=0.38, coat=0.18),
    "lamp_base": make_pla_mat("Lamp_CreamBase", (0.94, 0.88, 0.80), roughness=0.30, coat=0.22),
    "lamp_glow": make_emissive_mat("Lamp_WarmOrb", (1.00, 0.70, 0.30), strength=2.8),
    "bokeh_gold": make_emissive_mat("Bokeh_Gold", (1.00, 0.88, 0.52), strength=5.5),
    "bokeh_mint": make_emissive_mat("Bokeh_Mint", (0.88, 0.96, 0.62), strength=3.6),
    "garden_leaf_out": make_emissive_mat("Garden_Canopy", (0.26, 0.48, 0.18), strength=0.95),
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
        if "03_hair" not in name:
            mod = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
            mod.split_angle = math.radians(38.0)
    return obj


def painted_hoodie():
    # Keep the facet order. The generic STL importer may coalesce facets.
    tri = np.fromfile(mesh_dir / "06_body_seated_charcoal.stl", offset=84,
                      dtype=[("n","<3f4"),("v","<9f4"),("attr","<u2")])["v"]
    v, f = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    mesh = bpy.data.meshes.new("Hoodie")
    mesh.from_pydata(v.tolist(), [], f.reshape(-1,3).tolist())
    for key in ("graphic", "body_cream", "cyan"):
        mesh.materials.append(mats[key])
    colors = {"charcoal":0, "white":1, "cyan":2}
    runs = json.loads((mesh_dir / "paint.json").read_text())
    mesh.polygons.foreach_set("material_index", np.array([colors[k] for k,n in runs for _ in range(n)], dtype=np.int32))
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.update()
    obj = bpy.data.objects.new("Hoodie", mesh)
    bpy.context.collection.objects.link(obj)
    obj.modifiers.new("EdgeSplit", "EDGE_SPLIT").split_angle = math.radians(38)
    return obj


def spawn_unit(prefix, loc_xyz, rot_z_deg, include_hair=True, happy_wink=False):
    root = bpy.data.objects.new(f"{prefix}_root", None)
    bpy.context.collection.objects.link(root)
    root.location = Vector(loc_xyz)
    root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    painted_hoodie().parent = root

    part_mat_map = {
        "01_head_shell_charcoal": "visor_slate",
        "02_rear_cover_charcoal": "visor_slate",
        "04_headset_arch_cyan": "cyan",
        "05a_keycap_left_orange": "orange",
        "05b_keycap_center_cyan": "cyan",
        "05c_keycap_right_white": "key_white",
        "07a_shoe_sole_left_cyan": "cyan",
        "07b_shoe_sole_right_cyan": "cyan",
        "screen_glass": "screen",
        "eye_left": "eye_cyan",
        "spark_left": "eye_spark",
        "blush_left": "blush_pink",
        "blush_right": "blush_pink",
        "smile_mouth": "eye_cyan",
    }
    if happy_wink:
        part_mat_map["wink_right"] = "eye_cyan"
    else:
        part_mat_map["eye_right"] = "eye_cyan"
        part_mat_map["spark_right"] = "eye_spark"
    if include_hair:
        part_mat_map["03_hair_crown_white"] = "hair_white"

    for pname, mkey in part_mat_map.items():
        p = mesh_dir / f"{pname}.stl"
        if not p.is_file():
            continue
        obj = import_part(p, f"{prefix}_{pname}", mkey, smooth=True)
        obj.parent = root
    return root


def add_smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def build_cute_succulent_pot(loc_xyz):
    root = bpy.data.objects.new("Succulent_Root", None)
    bpy.context.collection.objects.link(root)
    root.location = Vector(loc_xyz)

    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=22.0, radius2=27.0, depth=42.0, location=(0, 0, 21.0))
    pot = add_smooth(bpy.context.active_object)
    pot.data.materials.append(mats["pot_terracotta"])
    pot.parent = root

    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=20, major_radius=26.6, minor_radius=2.8, location=(0, 0, 42.0))
    rim = add_smooth(bpy.context.active_object)
    rim.data.materials.append(mats["pot_terracotta"])
    rim.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=23.0, location=(0, 0, 38.0))
    soil = add_smooth(bpy.context.active_object)
    soil.scale = (1.0, 1.0, 0.25)
    soil.data.materials.append(mats["soil"])
    soil.parent = root

    for ring_idx, (n_petals, tilt_deg, z_off, rad, sc) in enumerate([
        (9, 58.0, 46.0, 16.5, (10.5, 18.0, 5.0)),
        (7, 36.0, 53.0, 11.0, (9.0, 15.0, 4.5)),
        (5, 16.0, 58.0,  5.2, (7.0, 11.5, 4.0)),
    ]):
        for k in range(n_petals):
            ang = math.radians((360.0 / n_petals) * k + ring_idx * 24.0)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0)
            leaf = add_smooth(bpy.context.active_object)
            leaf.scale = sc
            leaf.location = Vector((math.cos(ang) * rad, math.sin(ang) * rad, z_off))
            leaf.rotation_euler = Euler((math.radians(tilt_deg), 0.0, ang - math.pi / 2.0), "XYZ")
            leaf.data.materials.append(mats["leaf_jade"])
            leaf.parent = root


def build_cozy_glow_orb_lamp(loc_xyz):
    """Cute minimal round warm-amber glass orb lamp softly blurred in right background with warm desk pool!"""
    root = bpy.data.objects.new("OrbLamp_Root", None)
    bpy.context.collection.objects.link(root)
    root.location = Vector(loc_xyz)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=17.0, depth=13.0, location=(0, 0, 6.5))
    base = add_smooth(bpy.context.active_object)
    base.data.materials.append(mats["lamp_base"])
    base.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=22.0, location=(0, 0, 32.0))
    orb = add_smooth(bpy.context.active_object)
    orb.data.materials.append(mats["lamp_glow"])
    orb.parent = root

    # Soft warm bedside light glow right around orb
    pt = bpy.data.lights.new("Orb_WarmPool", type="POINT")
    pt.energy = 14000.0
    pt.color = (1.00, 0.76, 0.42)
    pt.shadow_soft_size = 22.0
    pto = bpy.data.objects.new("Orb_WarmPool", pt)
    bpy.context.collection.objects.link(pto)
    pto.location = Vector((loc_xyz[0] - 8.0, loc_xyz[1] - 10.0, 42.0))


def build_sunlit_window_and_bokeh():
    """Warm oak window mullions framing a glowing sunlit outdoor garden with dreamy leaves & circular bokeh!"""
    # Sunlit glowing garden plane behind the window (Y = 380, centered at Z=0 so Object Z matches world Z!)
    bpy.ops.mesh.primitive_plane_add(size=1800.0, location=(0.0, 380.0, 0.0), rotation=(math.radians(90.0), 0.0, 0.0))
    garden = bpy.context.active_object
    garden.name = "SunlitGarden"
    garden.data.materials.append(make_garden_sunshine_backdrop_mat())

    # Warm oak window frame & sill at Y = 260
    bars = [
        ((-255.0, 260.0, 140.0), (18.0, 18.0, 340.0)),
        (( -14.0, 260.0, 140.0), (10.0, 14.0, 340.0)),
        (( 255.0, 260.0, 140.0), (18.0, 18.0, 340.0)),
        ((   0.0, 252.0,  10.0), (620.0, 32.0, 20.0)),
        ((   0.0, 260.0, 178.0), (540.0, 14.0, 10.0)),
    ]
    for idx, (loc, sc) in enumerate(bars):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        b = bpy.context.active_object
        b.name = f"WinBar_{idx}"
        b.scale = sc
        b.data.materials.append(mats["wood_window"])

    # Soft blurred sunlit garden tree-canopy leaf puffs right outside the window (Y=315..355 -> dreamy Ghibli foliage!)
    canopy_puffs = [
        ((-180, 330,  85), (42, 22, 34)),
        ((-125, 340,  55), (48, 22, 30)),
        ((-65,  335,  40), (45, 22, 28)),
        (( 85,  338,  48), (52, 22, 32)),
        ((155,  332,  75), (48, 22, 36)),
        ((205,  336, 115), (44, 22, 38)),
        ((-195, 342, 155), (40, 22, 32)),
    ]
    for idx, (loc, sc) in enumerate(canopy_puffs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=loc)
        pf = add_smooth(bpy.context.active_object)
        pf.name = f"Canopy_{idx}"
        pf.scale = sc
        pf.data.materials.append(mats["garden_leaf_out"])

    # Dreamy sunlit out-of-focus bokeh sparkles (smaller real-scale pinpoints that bloom into creamy bokeh disks!)
    bokeh_specs = [
        ((-175, 345, 148), 5.5, "bokeh_gold"),
        ((-122, 355, 118), 4.0, "bokeh_gold"),
        ((-72,  350, 168), 4.8, "bokeh_gold"),
        ((-28,  358, 134), 3.6, "bokeh_mint"),
        (( 52,  352, 162), 5.2, "bokeh_gold"),
        (( 98,  348, 128), 4.4, "bokeh_mint"),
        ((148,  355, 166), 5.8, "bokeh_gold"),
        ((192,  350, 112), 3.8, "bokeh_gold"),
        ((-98,  358,  78), 4.2, "bokeh_mint"),
        ((122,  358,  82), 4.8, "bokeh_gold"),
    ]
    for idx, (loc, r, mk) in enumerate(bokeh_specs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=loc)
        sp = add_smooth(bpy.context.active_object)
        sp.name = f"Bokeh_{idx}"
        sp.data.materials.append(mats[mk])


# 1. Dynamic Hero-and-Companion Composition with Generous Framing Margin!
spawn_unit("Hero_WithHair", (-42.0, -18.0, 0.0), rot_z_deg=20.0, include_hair=True, happy_wink=False)
spawn_unit("Twin_CyberBot", ( 48.0,  16.0, 0.0), rot_z_deg=-19.0, include_hair=False, happy_wink=True)

# 2. Sunlit Desktop Props + Golden Garden Window Bokeh (framed cleanly inside 16:9 edges!)
build_cute_succulent_pot((-148.0, 42.0, 0.0))
build_cozy_glow_orb_lamp((152.0, 62.0, 0.0))
build_sunlit_window_and_bokeh()

# 3. Warm Sunlit Honey-Oak Desk Surface (Z = 0)
bpy.ops.mesh.primitive_plane_add(size=1800.0, location=(0.0, 60.0, 0.0))
desk = bpy.context.active_object
desk.name = "Desk"
desk.data.materials.append(make_sunlit_oak_desk_mat())

# 4. Crisp Golden-Hour Lighting (Directional Morning Sunbeam + Gentle Cool Sky Fill -> Rich 3D Modeling!)
world = bpy.data.worlds.new("MorningSkyWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.72, 0.84, 1.00, 1.0)
bg.inputs["Strength"].default_value = 0.28  # Low ambient so directional morning sun creates crisp warm 3D shadows!

# Real Golden Morning Sun streaming diagonally from upper-left-back -> luminous hair rim & warm diagonal desk shadows!
sun_data = bpy.data.lights.new("Golden_Morning_Sun", type="SUN")
sun_data.energy = 4.2
sun_data.color = (1.00, 0.88, 0.70)
sun_data.angle = math.radians(4.5)  # soft creamy morning sun shadow edges
sun_obj = bpy.data.objects.new("Golden_Morning_Sun", sun_data)
bpy.context.collection.objects.link(sun_obj)
sun_dir = Vector((0.55, -0.45, -0.70)).normalized()
sun_obj.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()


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


# Warm front-left key bounce (sculpts cream hoodie sleeves, snow bangs & cyan ear-cups brightly!)
add_area_light("Warm_Key_Bounce", (-235.0, -180.0, 190.0), (-15.0, -10.0, 52.0), energy=685000.0, color=(1.00, 0.94, 0.84), size_x=150.0, size_y=130.0)
# Soft pastel sky fill from far right-high (keeps shadows airy & cute without screen glare)
add_area_light("Pastel_Sky_Fill", (275.0, -55.0, 180.0), (40.0, 10.0, 52.0), energy=320000.0, color=(0.80, 0.92, 1.00), size_x=180.0, size_y=140.0)
# Golden hair backlight rim from window direction (gives silky Pop Mart vinyl halo on white hair & keycaps!)
add_area_light("Window_Hair_Rim", (-60.0, 180.0, 165.0), (0.0, 0.0, 68.0), energy=260000.0, color=(1.00, 0.90, 0.72), size_x=220.0, size_y=120.0)

# 5. Balanced 60mm Portrait DSLR Lens (mm-scaled f/0.0055 -> TRUE real-life shallow DSLR creamy bokeh!)
cam_data = bpy.data.cameras.new("HeroCam")
cam_data.lens = 60.0
cam_data.sensor_width = 36.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 472.0  # Locked precisely on Hero's sparkling eyes!
cam_data.dof.aperture_fstop = 0.0055
cam_data.dof.aperture_blades = 9
cam_obj = bpy.data.objects.new("HeroCam", cam_data)
bpy.context.collection.objects.link(cam_obj)
scene.camera = cam_obj

cam_pos = Vector((4.0, -490.0, 118.0))
cam_tgt = Vector((3.0, 2.0, 56.0))
cam_obj.location = cam_pos
cam_obj.rotation_euler = (cam_tgt - cam_pos).to_track_quat("-Z", "Y").to_euler()

scene.render.filepath = str(out_png)
bpy.ops.render.render(write_still=True)
if not out_png.is_file():
    raise RuntimeError("Missing Cycles render")
print(f"[HERO] Rendered golden-hour kawaii hero banner to {out_png}", flush=True)

# Studio portrait using exactly the same geometry and paint without props.
for obj in list(scene.objects):
    parent = obj
    while parent.parent:
        parent = parent.parent
    if obj != cam_obj and parent.name != "Hero_WithHair_root":
        obj.hide_render = True
root = bpy.data.objects["Hero_WithHair_root"]
root.location = (0, 0, 0)
root.rotation_euler.z = math.radians(22)
bpy.ops.mesh.primitive_plane_add(size=3500, location=(0, 0, -.03))
bpy.context.object.data.materials.append(make_pla_mat("Studio", (.64,.623,.599), .82, coat=0))
bg.inputs["Color"].default_value = (.85,.89,1,1)
bg.inputs["Strength"].default_value = .37
add_area_light("Softbox", (-180,-210,292), (0,0,53), 1850000, (1,.91,.79), 190)
add_area_light("Reflector", (165,-105,170), (0,0,53), 430000, (.72,.87,1), 160)
add_area_light("Edge", (36,158,218), (0,0,53), 940000, (1,.955,.86), 147)
cam_data.type = "ORTHO"
cam_data.ortho_scale = 138
cam_data.dof.use_dof = False
cam_obj.location = Vector((0, -525, 140))
cam_obj.rotation_euler = (Vector((0,0,59)) - cam_obj.location).to_track_quat("-Z","Y").to_euler()
scene.view_settings.exposure = -.56
scene.render.resolution_x = 920
scene.render.resolution_y = 1140
scene.render.filepath = str(out_png.with_name("hoodie.png"))
bpy.ops.render.render(write_still=True)
'''


def main():
    sys.path.insert(0, str(CAD_DIR))
    import cadquery as cq
    import numpy as np
    from common import PARAMS, head_to_world, rrect_extrude_y, cyl_y
    from build_all import build_all_parts

    assert BLENDER_EXE.is_file(), f"Blender 5.2 not found: {BLENDER_EXE}"
    _, assembled_world, _, hair_local_stl, _ = build_all_parts(rebuild_hair=False)

    # Expressive Kawaii AMOLED Screen Face (rounded luminous cyan eyes + white catchlights + rosy blush + happy curved ◡ smile!)
    screen_glass = head_to_world(rrect_extrude_y(42.0, 42.0, 4.2, -0.05, 0.5))
    eye_l = head_to_world(rrect_extrude_y(7.0, 12.6, 3.4, -0.22, 0.40, cx=-9.2, cz=3.0))
    eye_r = head_to_world(rrect_extrude_y(7.0, 12.6, 3.4, -0.22, 0.40, cx=9.2, cz=3.0))
    spark_l = head_to_world(rrect_extrude_y(2.4, 2.4, 1.15, -0.34, 0.36, cx=-10.6, cz=6.4))
    spark_r = head_to_world(rrect_extrude_y(2.4, 2.4, 1.15, -0.34, 0.36, cx=7.8, cz=6.4))
    # Cute happy curved winking arc for Cyber-Bot companion (`^` curved right eye!)
    wink_outer = cyl_y(-0.22, 0.40, 4.6, cx=9.2, cz=1.2)
    wink_inner = cyl_y(-0.30, 0.56, 2.8, cx=9.2, cz=1.2)
    wink_clip = rrect_extrude_y(12.0, 6.0, 0.5, -0.35, 0.70, cx=9.2, cz=4.4)
    wink_r = head_to_world(wink_outer.cut(wink_inner).intersect(wink_clip))
    # Rosy pastel-pink cheek blush ovals
    blush_l = head_to_world(rrect_extrude_y(5.4, 2.4, 1.15, -0.22, 0.38, cx=-13.6, cz=-4.8))
    blush_r = head_to_world(rrect_extrude_y(5.4, 2.4, 1.15, -0.22, 0.38, cx=13.6, cz=-4.8))
    # Cute genuine curved happy smile arc (`◡`) right between cheeks!
    sm_outer = cyl_y(-0.22, 0.38, 4.0, cx=0.0, cz=-3.2)
    sm_inner = cyl_y(-0.30, 0.54, 2.5, cx=0.0, cz=-3.2)
    sm_clip = rrect_extrude_y(10.0, 5.0, 0.5, -0.35, 0.70, cx=0.0, cz=-6.0)
    smile_m = head_to_world(sm_outer.cut(sm_inner).intersect(sm_clip))

    tilt = math.radians(-PARAMS["head"]["tilt_deg"])
    neck_y = PARAMS["head"]["neck_y"]
    out_h = PARAMS["head"]["outer_z"]
    neck_z = PARAMS["body"]["neck_z_top"]
    head_y = PARAMS["body"].get("head_world_y", -1.5)
    ct, st = math.cos(tilt), math.sin(tilt)

    def xform_stl_head_to_world(src: Path, dst: Path):
        data = src.read_bytes()
        n = struct.unpack("<I", data[80:84])[0]
        dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        arr = np.frombuffer(data, dtype=dt, offset=84, count=n).copy()
        v = arr["v"].reshape(-1, 3).astype(np.float64)
        y1 = v[:, 1] - neck_y
        z1 = v[:, 2] + out_h / 2.0
        v[:, 1] = y1 * ct - z1 * st + head_y
        v[:, 2] = y1 * st + z1 * ct + neck_z
        arr["v"] = v.reshape(n, 3, 3).astype(np.float32)
        p0, p1, p2 = arr["v"][:, 0], arr["v"][:, 1], arr["v"][:, 2]
        nrm = np.cross(p1 - p0, p2 - p0)
        ln = np.linalg.norm(nrm, axis=1, keepdims=True)
        arr["n"] = np.where(ln > 1e-8, nrm / np.maximum(ln, 1e-8), 0.0).astype(np.float32)
        with dst.open("wb") as f:
            f.write(b"AnnieBaby v4.2 World Hair".ljust(80, b"\x00"))
            f.write(struct.pack("<I", n))
            f.write(arr.tobytes())

    with tempfile.TemporaryDirectory(prefix="anniebaby_hero_") as td:
        tmp = Path(td)
        import json, shutil, hashlib
        paint = json.loads((ROOT / "output/verification/build_manifest.json").read_text("utf-8"))["body_paint"]
        body = ROOT / "output/.cache/stl/06_body_seated_charcoal.stl"
        assert hashlib.sha256(body.read_bytes()).hexdigest() == paint["stl_sha256"]
        shutil.copyfile(body, tmp / body.name)
        (tmp / "paint.json").write_text(json.dumps(paint["face_runs"]))
        for name, shp in assembled_world.items():
            if name == body.stem:
                continue
            cq.exporters.export(shp, str(tmp / f"{name}.stl"), tolerance=0.04, angularTolerance=0.12)
        for name, shp in (
            ("screen_glass", screen_glass),
            ("eye_left", eye_l),
            ("eye_right", eye_r),
            ("spark_left", spark_l),
            ("spark_right", spark_r),
            ("wink_right", wink_r),
            ("blush_left", blush_l),
            ("blush_right", blush_r),
            ("smile_mouth", smile_m),
        ):
            cq.exporters.export(shp, str(tmp / f"{name}.stl"), tolerance=0.04, angularTolerance=0.12)
        xform_stl_head_to_world(hair_local_stl, tmp / "03_hair_crown_white.stl")

        script_path = tmp / "blender_hero.py"
        script_path.write_text(BLENDER_SCRIPT, encoding="utf-8")
        out_png = tmp / "hero.png"
        cmd = [
            str(BLENDER_EXE),
            "--background",
            "--factory-startup",
            "--threads", "4",
            "--python-exit-code", "1",
            "--python", str(script_path),
            "--",
            str(tmp),
            str(out_png),
        ]
        print("Rendering 1600x900 golden-hour kawaii Cycles hero banner in Blender 5.2...", flush=True)
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        if res.returncode != 0 or "out of memory" in res.stdout.lower() or "Error:" in res.stdout:
            print(res.stdout[-3000:], flush=True)
            raise RuntimeError("Blender hero render failed!")
        from PIL import Image, ImageStat
        for name in ("hero.png", "hoodie.png"):
            with Image.open(tmp / name) as image:
                if ImageStat.Stat(image.convert("L")).mean[0] < 40:
                    raise RuntimeError(f"Underexposed or incomplete render: {name}")
        for name in ("hero.png", "hoodie.png"):
            shutil.copyfile(tmp / name, OUT_PREV / name)
        for line in res.stdout.splitlines():
            if "[HERO]" in line or "Time:" in line:
                print(" ", line, flush=True)


if __name__ == "__main__":
    main()
