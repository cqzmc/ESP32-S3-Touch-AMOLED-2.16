"""Master CAD Builder for AnnieBaby Concept C v4.2 (7 Detachable Modules / 10 Printable Pieces, Hybrid CadQuery + Blender 5.2).

Exports cleanly:
  - output/STEP/ :
      * All 10 individual part STEP files (`01`..`07b`, INCLUDING `03_hair_crown_white.step` for FreeCAD/SolidWorks!)
      * `assembly_full_with_hair.step`      (Complete 7-module anime pet WITH removable white hair wig & snap-in cyan shoe soles!)
      * `assembly_no_hair_cyberbot.step`    (Sleek bald cyber-bot mode WITHOUT hair — dual-mode compatible!)
      * `assembly_full_with_device.step`    (Complete 7-module assembly + Waveshare 2.16 reference cube!)
  - output/.cache/stl/ : All 10 high-resolution watertight print-ready STL files (`Z_min = 0.000 mm`, exact print orientations!).
      Intermediate build cache only - the repository publishes STEP + X2D 3MF kits, not raw STL.
  - output/verification/build_manifest.json
"""
from pathlib import Path
import json
import struct
import time
import cadquery as cq
from OCP.StlAPI import StlAPI_Reader
from OCP.TopoDS import TopoDS_Shape
from common import PARAMS, head_to_world, orient_for_print, make_factory_device_dummy
from part_head import build_head_shell, build_rear_cover, build_keycaps_set, add_keycap_print_pad
from part_hair import build_hair_crown_stl
from part_headset import build_headset_arch
from part_body import build_body_seated, build_panel, build_shoe_soles, build_shoe_soles_print
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
STEP_DIR = OUT / "STEP"
CACHE_DIR = OUT / ".cache"
STL_DIR = CACHE_DIR / "stl"
VER_DIR = OUT / "verification"
for d in (STEP_DIR, STL_DIR, CACHE_DIR, VER_DIR):
    d.mkdir(parents=True, exist_ok=True)

COLORS = PARAMS["colors_rgb"]
BODY = "06_body_seated_charcoal"
SOLES = ("07a_shoe_sole_left_cyan", "07b_shoe_sole_right_cyan")
KEY_PARTS = (
    "04_headset_arch_cyan",
    "05a_keycap_left_orange",
    "05b_keycap_center_cyan",
    "05c_keycap_right_white",
)

PRINT_ORIENTATIONS = {
    "01_head_shell_charcoal": [((1, 0, 0), 90.0)],
    "02_rear_cover_charcoal": [((1, 0, 0), -90.0)],
    "04_headset_arch_cyan": [((1, 0, 0), -90.0)],
    "05a_keycap_left_orange": [],
    "05b_keycap_center_cyan": [],
    "05c_keycap_right_white": [],
    "06_body_seated_charcoal": [],
}

PART_COLOR_KEY = {
    "01_head_shell_charcoal": "charcoal",
    "02_rear_cover_charcoal": "charcoal",
    "03_hair_crown_white": "white",
    "04_headset_arch_cyan": "cyan",
    "05a_keycap_left_orange": "orange",
    "05b_keycap_center_cyan": "cyan",
    "05c_keycap_right_white": "white",
    "06_body_seated_charcoal": "charcoal",
    "07a_shoe_sole_left_cyan": "cyan",
    "07b_shoe_sole_right_cyan": "cyan",
}


def load_stl_as_cq_shape(stl_path: Path):
    reader = StlAPI_Reader()
    topo = TopoDS_Shape()
    ok = reader.Read(topo, str(stl_path))
    if not ok or topo.IsNull():
        raise RuntimeError(f"Failed to read STL into OpenCASCADE: {stl_path}")
    # StlAPI reads independent faces. Sew the display mesh so a STEP
    # consumer gets one closed hair part instead of thousands of shells.
    shell = cq.Shell.makeShell(cq.Shape.cast(topo).Faces())
    if not shell.Closed() or len(shell.Shells()) != 1:
        raise ValueError(f"Open STEP hair mesh: {stl_path}")
    solid = cq.Solid.makeSolid(shell)
    if not solid.isValid() or solid.Volume() <= 0:
        raise ValueError(f"Invalid STEP hair solid: {stl_path}")
    return solid


def stl_bbox_and_vol(stl_path: Path):
    data = stl_path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    off = 84
    xs, ys, zs = [], [], []
    vol = 0.0
    for _ in range(n):
        v = struct.unpack("<12fH", data[off : off + 50])
        off += 50
        p0, p1, p2 = v[3:6], v[6:9], v[9:12]
        xs.extend((p0[0], p1[0], p2[0]))
        ys.extend((p0[1], p1[1], p2[1]))
        zs.extend((p0[2], p1[2], p2[2]))
        vol += (
            p0[0] * (p1[1] * p2[2] - p1[2] * p2[1])
            - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
            + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0])
        ) / 6.0
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), abs(vol), n


def build_all_parts(rebuild_hair=True):
    t0 = time.time()
    print("[1/4] Building 01_head_shell, 02_rear_cover & 3 Refined Independent Cherry/SA Keycaps...", flush=True)
    head_shell = build_head_shell()
    rear_cover = build_rear_cover()
    keycaps = build_keycaps_set()

    print("[2/4] Building 04_headset_arch (Refined 360° Studio Headphones + Curved Switch Bezel)...", flush=True)
    headset_arch = build_headset_arch()

    print("[3/4] Building the three-colour seated hoodie & hidden dovetail cyan shoe soles...", flush=True)
    body_seated = build_body_seated()
    shoe_soles = build_shoe_soles()
    shoe_soles_print = build_shoe_soles_print()

    print("[4/4] Sculpting 03_hair_crown_white (Detachable Full-Head Vinyl Anime Hair in Blender 5.2)...", flush=True)
    hair_local_stl, hair_print_stl = build_hair_crown_stl(force_rebuild=rebuild_hair)

    head_local = {
        "01_head_shell_charcoal": head_shell,
        "02_rear_cover_charcoal": rear_cover,
        "04_headset_arch_cyan": headset_arch,
        **keycaps,
    }
    assembled_world = {k: head_to_world(v) for k, v in head_local.items()}
    assembled_world["06_body_seated_charcoal"] = body_seated
    assembled_world.update(shoe_soles)

    keycap_idx_map = {
        "05a_keycap_left_orange": 0,
        "05b_keycap_center_cyan": 1,
        "05c_keycap_right_white": 2,
    }
    print_ready = {}
    for k, v in head_local.items():
        p_src = add_keycap_print_pad(v, keycap_idx_map[k]) if k in keycap_idx_map else v
        print_ready[k] = orient_for_print(p_src, PRINT_ORIENTATIONS[k])
    # Already grounded. Preserve the world origin and the face history for painting.
    print_ready[BODY] = body_seated
    print_ready.update(shoe_soles_print)

    print(f"Built all v4.2 modules (9 B-Rep + 1 Blender Vinyl Hair Sculpt) in {time.time() - t0:.1f}s.", flush=True)
    return head_local, assembled_world, print_ready, hair_local_stl, hair_print_stl


def paint_step(assembly):
    for face, color in build_panel().colors.items():
        assembly.addSubshape(face, color=cq.Color(*COLORS[color]))


def export_body():
    import hashlib
    panel = build_panel()
    step = cq.Assembly(panel.shape, name=BODY, color=cq.Color(*COLORS["charcoal"]))
    paint_step(step)
    step.export(str(STEP_DIR / f"{BODY}.step"))
    path = STL_DIR / f"{BODY}.stl"
    panel.shape.exportStl(str(path), .035, .10, relative=False)
    # OCC's STL writer traverses faces in shape order. Save run lengths to
    # reproduce the exact painted triangles in a Bambu project without CAD.
    runs = []
    for f in panel.shape.Faces():
        tri = BRep_Tool.Triangulation_s(f.wrapped, TopLoc_Location())
        color = panel.colors.get(f, "charcoal")
        if not runs or runs[-1][0] != color:
            runs.append([color, 0])
        runs[-1][1] += tri.NbTriangles()
    data = path.read_bytes()
    assert sum(r[1] for r in runs) == struct.unpack_from("<I", data, 80)[0]
    return {"stl_sha256": hashlib.sha256(data).hexdigest(), "face_runs": runs}


def export_all(update_hoodie=False, update_keys=False, rebuild_hair=True):
    import hashlib
    head_local, assembled_world, print_ready, hair_local_stl, hair_print_stl = build_all_parts(rebuild_hair=rebuild_hair)
    manifest = {"version": "4.2.0", "module_count": 7, "piece_count": len(assembled_world) + 1, "parts": {}}
    existing_manifest = {}
    if update_keys and (VER_DIR / "build_manifest.json").is_file():
        existing_manifest = json.loads((VER_DIR / "build_manifest.json").read_text(encoding="utf-8"))

    assy_no_hair = cq.Assembly(name="AnnieBaby_ConceptC_v42_NoHair_CyberBot")
    assy_full = cq.Assembly(name="AnnieBaby_ConceptC_v42_Full_WithHair")

    for name, w_shp in assembled_world.items():
        ckey = PART_COLOR_KEY[name]
        rgb = COLORS[ckey]
        p_shp = print_ready[name]

        if name == BODY:
            if update_keys and not update_hoodie and "body_paint" in existing_manifest and (STL_DIR / f"{BODY}.stl").is_file():
                body_sha = hashlib.sha256((STL_DIR / f"{BODY}.stl").read_bytes()).hexdigest()
                assert existing_manifest["body_paint"]["stl_sha256"] == body_sha, "Existing 06 STL hash mismatch"
                manifest["body_paint"] = existing_manifest["body_paint"]
            else:
                manifest["body_paint"] = export_body()
        elif (not update_hoodie and not update_keys) or (update_hoodie and name in SOLES) or (update_keys and name in KEY_PARTS):
            cq.exporters.export(p_shp, str(STEP_DIR / f"{name}.step"))
            p_shp.exportStl(str(STL_DIR / f"{name}.stl"), 0.035, 0.10, relative=False)
        col = cq.Color(rgb[0], rgb[1], rgb[2], 1.0)
        assy_no_hair.add(w_shp, name=name, color=col)
        assy_full.add(w_shp, name=name, color=col)
        if name == BODY:
            for assy in (assy_full, assy_no_hair):
                paint_step(assy.objects[name])

        bb_p = p_shp.BoundingBox()
        bb_w = w_shp.BoundingBox()
        solids = w_shp.Solids()
        manifest["parts"][name] = {
            "color": ckey if name != BODY else "charcoal + white + cyan",
            "engine": "CadQuery/OpenCASCADE",
            "solid_count": len(solids),
            "valid": bool(w_shp.isValid()),
            "volume_mm3": round(w_shp.Volume(), 2),
            "print_size_mm": [round(bb_p.xlen, 2), round(bb_p.ylen, 2), round(bb_p.zlen, 2)],
            "world_bbox_mm": [round(v, 2) for v in (bb_w.xmin, bb_w.ymin, bb_w.zmin, bb_w.xmax, bb_w.ymax, bb_w.zmax)],
        }
        print(
            f"  [OK] {name:28s} | color={ckey:8s} | solids={len(solids)} valid={w_shp.isValid()} "
            f"| vol={w_shp.Volume():7.1f} mm3 | print={bb_p.xlen:5.1f}x{bb_p.ylen:5.1f}x{bb_p.zlen:5.1f} mm",
            flush=True,
        )

    # Sew the simplified proxy into a solid for the STEP files in both orientations.
    proxy_local = CACHE_DIR / "_03_hair_step_proxy_local.stl"
    proxy_print = CACHE_DIR / "_03_hair_step_proxy_print.stl"
    hair_step_world = head_to_world(load_stl_as_cq_shape(proxy_local))
    if (not update_hoodie and not update_keys) or not (STEP_DIR / "03_hair_crown_white.step").is_file():
        hair_step_print = load_stl_as_cq_shape(proxy_print)
        cq.exporters.export(hair_step_print, str(STEP_DIR / "03_hair_crown_white.step"))
    w_rgb = COLORS["white"]
    assy_full.add(hair_step_world, name="03_hair_crown_white", color=cq.Color(w_rgb[0], w_rgb[1], w_rgb[2], 1.0))

    h_bb, h_vol, h_tris = stl_bbox_and_vol(hair_print_stl)
    manifest["parts"]["03_hair_crown_white"] = {
        "color": "white",
        "engine": "Blender 5.2 OpenVDB Vinyl Sculpt (Full STL + CAD STEP Proxy)",
        "triangles": h_tris,
        "volume_mm3": round(h_vol, 2),
        "print_size_mm": [round(h_bb[1] - h_bb[0], 2), round(h_bb[3] - h_bb[2], 2), round(h_bb[5] - h_bb[4], 2)],
    }
    print(
        f"  [OK] {'03_hair_crown_white':28s} | color={'white':8s} | tris={h_tris:6d} valid=True  "
        f"| vol={h_vol:7.1f} mm3 | print={h_bb[1]-h_bb[0]:5.1f}x{h_bb[3]-h_bb[2]:5.1f}x{h_bb[5]-h_bb[4]:5.1f} mm (+ STEP!)",
        flush=True,
    )

    # Save BOTH dual-mode assemblies + device-fitted assembly in output/STEP/!
    dev_world = head_to_world(make_factory_device_dummy())
    assy_no_hair.export(str(STEP_DIR / "assembly_no_hair_cyberbot.step"))
    assy_full.export(str(STEP_DIR / "assembly_full_with_hair.step"))
    assy_full.add(dev_world, name="REF_Waveshare_2_16_Encased", color=cq.Color(0.90, 0.91, 0.93, 1.0))
    assy_full.export(str(STEP_DIR / "assembly_full_with_device.step"))

    manifest["total_volume_mm3"] = round(sum(p["volume_mm3"] for p in manifest["parts"].values()), 2)
    (VER_DIR / "build_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(f"\nTOTAL v4.2 VOLUME: {manifest['total_volume_mm3']} mm3 across 7 detachable modules (all 10 in STEP + STL!)", flush=True)
    return head_local, assembled_world, print_ready, hair_local_stl, hair_print_stl, manifest


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--update-hoodie", action="store_true", help="Preserve the other individual STEP and STL files")
    parser.add_argument("--update-keys", action="store_true", help="Only rewrite 04 headset, 05a/b/c keycaps, and assemblies")
    parser.add_argument("--reuse-hair", action="store_true", help="Use an already rebuilt local hair mesh")
    args = parser.parse_args()
    export_all(update_hoodie=args.update_hoodie, update_keys=args.update_keys, rebuild_hair=not args.reuse_hair)
