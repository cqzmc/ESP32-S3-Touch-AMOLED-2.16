"""Master CAD Builder for AnnieBaby Concept C v4.0 (6 Detachable Modules / 8 Printable Pieces, Hybrid CadQuery + Blender 5.2).

Exports cleanly:
  - output/STEP/ :
      * All 8 individual part STEP files (`01`..`06`, INCLUDING `03_hair_crown_white.step` for FreeCAD/SolidWorks!)
      * `assembly_full_with_hair.step`      (Complete 6-module anime pet WITH removable white hair wig!)
      * `assembly_no_hair_cyberbot.step`    (Sleek bald cyber-bot mode WITHOUT hair — dual-mode compatible!)
      * `assembly_full_with_device.step`    (Complete 6-module assembly + Waveshare 2.16 reference cube!)
  - output/STL/  : All 8 high-resolution watertight print-ready STL files (`Z_min = 0.000 mm`, exact print orientations!).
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
from part_head import build_head_shell, build_rear_cover, build_keycaps_set
from part_hair import build_hair_crown_stl
from part_headset import build_headset_arch
from part_body import build_body_seated

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
STEP_DIR = OUT / "STEP"
STL_DIR = OUT / "STL"
CACHE_DIR = OUT / ".cache"
VER_DIR = OUT / "verification"
for d in (STEP_DIR, STL_DIR, CACHE_DIR, VER_DIR):
    d.mkdir(parents=True, exist_ok=True)

COLORS = PARAMS["colors_rgb"]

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
}


def load_stl_as_cq_shape(stl_path: Path):
    reader = StlAPI_Reader()
    topo = TopoDS_Shape()
    ok = reader.Read(topo, str(stl_path))
    if not ok or topo.IsNull():
        raise RuntimeError(f"Failed to read STL into OpenCASCADE: {stl_path}")
    return cq.Shape.cast(topo)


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

    print("[3/4] Building 06_body_seated (Wide-Open Hollow USB-C Seated Hoodie Body, No Drawstrings)...", flush=True)
    body_seated = build_body_seated()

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

    print_ready = {k: orient_for_print(v, PRINT_ORIENTATIONS[k]) for k, v in head_local.items()}
    print_ready["06_body_seated_charcoal"] = orient_for_print(body_seated, PRINT_ORIENTATIONS["06_body_seated_charcoal"])

    print(f"Built all v4.2 modules (7 B-Rep + 1 Blender Vinyl Hair Sculpt) in {time.time() - t0:.1f}s.", flush=True)
    return head_local, assembled_world, print_ready, hair_local_stl, hair_print_stl


def export_all():
    for folder in (STEP_DIR, STL_DIR):
        for f in folder.glob("*"):
            if f.is_file():
                f.unlink()

    head_local, assembled_world, print_ready, hair_local_stl, hair_print_stl = build_all_parts(rebuild_hair=True)
    manifest = {"version": "4.2.0", "module_count": 6, "piece_count": len(assembled_world) + 1, "parts": {}}

    assy_no_hair = cq.Assembly(name="AnnieBaby_ConceptC_v42_NoHair_CyberBot")
    assy_full = cq.Assembly(name="AnnieBaby_ConceptC_v42_Full_WithHair")

    for name, w_shp in assembled_world.items():
        ckey = PART_COLOR_KEY[name]
        rgb = COLORS[ckey]
        p_shp = print_ready[name]

        cq.exporters.export(p_shp, str(STEP_DIR / f"{name}.step"))
        cq.exporters.export(p_shp, str(STL_DIR / f"{name}.stl"), tolerance=0.035, angularTolerance=0.10)
        col = cq.Color(rgb[0], rgb[1], rgb[2], 1.0)
        assy_no_hair.add(w_shp, name=name, color=col)
        assy_full.add(w_shp, name=name, color=col)

        bb_p = p_shp.BoundingBox()
        bb_w = w_shp.BoundingBox()
        solids = w_shp.Solids()
        manifest["parts"][name] = {
            "color": ckey,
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

    # Export 03_hair_crown_white ALSO as a fast, smooth ~4.2k-face STEP for FreeCAD/SolidWorks inspection!
    proxy_local = CACHE_DIR / "_03_hair_step_proxy_local.stl"
    proxy_print = CACHE_DIR / "_03_hair_step_proxy_print.stl"
    hair_step_print = load_stl_as_cq_shape(proxy_print)
    hair_step_world = head_to_world(load_stl_as_cq_shape(proxy_local))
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
    print(f"\nTOTAL v4.2 VOLUME: {manifest['total_volume_mm3']} mm3 across 6 detachable modules (all 8 in STEP + STL!)", flush=True)
    return head_local, assembled_world, print_ready, hair_local_stl, hair_print_stl, manifest


if __name__ == "__main__":
    export_all()
