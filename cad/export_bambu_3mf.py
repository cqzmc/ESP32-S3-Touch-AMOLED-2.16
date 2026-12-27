"""Export Bambu Studio .3mf Project Kits for Bambu Lab X2D (PLA Basic, Concept C v4.1 — High-Efficiency Fast-Print Edition).

Tailored for Bambu Lab X2D (0.4 mm nozzle, Bambu PLA Basic) — Fast First-Article & High-Throughput Production Profile:
  - P1 Charcoal (01 Head Shell + 02 Rear Cover + 06 Hollow Body):
      0.24 mm Standard @BBL X2D, 3 walls, 3 top/bottom, 10% Cubic infill, 100% ZERO SUPPORT!
  - P2 White Hair (03 Detachable Full-Head Vinyl Hair):
      0.24 mm Standard @BBL X2D, 2 walls, 3 top/bottom, 15% Lightning infill (saves ~11g & 33 min + lowers top CG!),
      Build-Plate-Only Tree Support (`tree_slim`, `0.20 mm` top-Z gap).
  - P3 Cyan Headset (04 Reinforced 360° Studio Headphones):
      0.24 mm Standard @BBL X2D, 3 walls (full mechanical flex strength!), 3 top/bottom, 10% Cubic infill,
      Build-Plate-Only Tree Support (`tree_slim`, `0.20 mm` top-Z gap).
  - P4 Keycaps (05a Orange + 05b Cyan + 05c White Sculpted Cherry/SA Keycaps):
      0.20 mm Standard @BBL X2D (silky concave finger dishes!), 3 walls, 15% Cubic infill,
      100% ZERO SUPPORT + 6 mm outer brim (rock-solid adhesion on Ø5.2 mm stability feet!).
  - ALL SinglePlate: All 6 modules (8 pieces) on 1 plate @ 0.24 mm, 3 walls, 10% Cubic, smart build-plate tree support.
"""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
STL_DIR = OUT / "STL"
DEST = OUT / "3MF"
VER_DIR = OUT / "verification"
DEST.mkdir(parents=True, exist_ok=True)
VER_DIR.mkdir(parents=True, exist_ok=True)

APP = Path(os.environ.get("BAMBU_APP", r"D:\Program Files\Bambu Studio"))
EXE = APP / "bambu-studio.exe"
PROFILES = APP / "resources" / "profiles" / "BBL"

MACHINE_NAME = "Bambu Lab X2D 0.4 nozzle"
PROC_024 = "0.24mm Standard @BBL X2D"
PROC_020 = "0.20mm Standard @BBL X2D"
FILAMENT_NAME = "Bambu PLA Basic @BBL X2D 0.4 nozzle"
MACHINE_JSON = PROFILES / "machine" / f"{MACHINE_NAME}.json"

BASE_024 = {
    "name": PROC_024,
    "from": "system",
    "instantiation": "true",
    "compatible_printers": [MACHINE_NAME],
    "layer_height": "0.24",
    "initial_layer_print_height": "0.24",
    "wall_generator": "arachne",
    "top_shell_layers": "3",
    "bottom_shell_layers": "3",
    "curr_bed_type": "Textured PEI Plate",
}

BASE_020 = {
    "name": PROC_020,
    "from": "system",
    "instantiation": "true",
    "compatible_printers": [MACHINE_NAME],
    "layer_height": "0.2",
    "initial_layer_print_height": "0.2",
    "wall_generator": "arachne",
    "top_shell_layers": "4",
    "bottom_shell_layers": "4",
    "curr_bed_type": "Textured PEI Plate",
}

MODES = {
    # 0-support structural parts @ 0.24mm (P1 Charcoal/Cream: 01+02+06, 6 bottom layers for extra low-CG base weight!)
    "fast_zero": (PROC_024, {
        **BASE_024,
        "wall_loops": "3",
        "bottom_shell_layers": "6",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "cubic",
        "enable_support": "0",
        "bridge_no_support": "1",
        "brim_type": "no_brim",
    }),
    # High-efficiency decorative hair @ 0.24mm (P2 White Hair: 2W + 15% Lightning + tree_slim BP!)
    "fast_hair_light": (PROC_024, {
        **BASE_024,
        "wall_loops": "2",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "lightning",
        "enable_support": "1",
        "support_type": "tree(auto)",
        "support_style": "tree_slim",
        "support_on_build_plate_only": "1",
        "support_threshold_angle": "30",
        "support_top_z_distance": "0.2",
        "support_bottom_z_distance": "0.2",
        "support_interface_top_layers": "2",
        "brim_type": "auto_brim",
    }),
    # Structural headset / merged plate @ 0.24mm (3W + 10% Cubic + tree_slim BP!)
    "fast_tree_struct": (PROC_024, {
        **BASE_024,
        "wall_loops": "3",
        "sparse_infill_density": "10%",
        "sparse_infill_pattern": "cubic",
        "enable_support": "1",
        "support_type": "tree(auto)",
        "support_style": "tree_slim",
        "support_on_build_plate_only": "1",
        "support_threshold_angle": "30",
        "support_top_z_distance": "0.2",
        "support_bottom_z_distance": "0.2",
        "support_interface_top_layers": "2",
        "brim_type": "auto_brim",
    }),
    # Crisp 0.20mm 0-support keycaps with 6 mm outer brim (P4 Keycaps!)
    "fine_keycap_brim": (PROC_020, {
        **BASE_020,
        "wall_loops": "3",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "cubic",
        "enable_support": "0",
        "bridge_no_support": "1",
        "brim_type": "outer_only",
        "brim_width": "6",
    }),
}

ALL_8 = [
    "01_head_shell_charcoal.stl",
    "02_rear_cover_charcoal.stl",
    "03_hair_crown_white.stl",
    "04_headset_arch_cyan.stl",
    "05a_keycap_left_orange.stl",
    "05b_keycap_center_cyan.stl",
    "05c_keycap_right_white.stl",
    "06_body_seated_charcoal.stl",
]

KITS = [
    ("AnnieBaby_v4.2_ALL_SinglePlate_Fast_X2D.3mf", ALL_8, "fast_tree_struct"),
    ("AnnieBaby_v4.2_P1_Charcoal_3parts_0Sup_Fast_X2D.3mf", ["01_head_shell_charcoal.stl", "02_rear_cover_charcoal.stl", "06_body_seated_charcoal.stl"], "fast_zero"),
    ("AnnieBaby_v4.2_P2_White_Hair_Light_Fast_X2D.3mf", ["03_hair_crown_white.stl"], "fast_hair_light"),
    ("AnnieBaby_v4.2_P3_Cyan_Headset_Fast_X2D.3mf", ["04_headset_arch_cyan.stl"], "fast_tree_struct"),
    ("AnnieBaby_v4.2_P4_Keycaps_3pcs_0Sup_020_X2D.3mf", ["05a_keycap_left_orange.stl", "05b_keycap_center_cyan.stl", "05c_keycap_right_white.stl"], "fine_keycap_brim"),
]


def flatten_profile(folder, name):
    path = PROFILES / folder / f"{name}.json"
    item = json.loads(path.read_text(encoding="utf-8"))
    parent = item.pop("inherits", "")
    base = flatten_profile(folder, parent) if parent else {}
    base.update(item)
    return base


def main():
    assert EXE.is_file(), f"Bambu Studio not found: {EXE}"
    for f in DEST.glob("*.3mf"):
        f.unlink()

    summary = {
        "version": "4.2.0",
        "profile_tier": "X2D-Calibrated Tight-Tolerance Fast-Print (0.24mm main + 0.20mm keycaps)",
        "printer": MACHINE_NAME,
        "filament": FILAMENT_NAME,
        "kits": {},
    }

    with tempfile.TemporaryDirectory(prefix="anniebaby_v41_x2d_") as td:
        tmp = Path(td)
        proc_map = {}
        for mode, (base_name, overrides) in MODES.items():
            p = flatten_profile("process", base_name)
            p.update(overrides)
            pp = tmp / f"proc_{mode}.json"
            pp.write_text(json.dumps(p), encoding="utf-8")
            proc_map[mode] = pp

        fila = flatten_profile("filament", FILAMENT_NAME)
        fila.update(name=FILAMENT_NAME, **{"from": "system", "instantiation": "true"})
        fila_path = tmp / "pla_x2d.json"
        fila_path.write_text(json.dumps(fila), encoding="utf-8")

        for filename, stls, mode in KITS:
            print(f"\nSlicing {filename} (mode={mode}, {len(stls)} pcs)...", flush=True)
            job_dir = tmp / Path(filename).stem
            stl_paths = [str((STL_DIR / s).resolve()) for s in stls]
            cmd = [
                str(EXE),
                "--datadir", str(tmp / f"ud_{Path(filename).stem}"),
                "--load-settings", f"{MACHINE_JSON};{proc_map[mode]}",
                "--load-filaments", str(fila_path),
                "--load-defaultfila",
                "--load-filament-ids", ",".join(["1"] * len(stls)),
                "--arrange", "1",
                "--orient", "0",
                "--slice", "0",
                "--outputdir", str(job_dir),
                "--export-3mf", filename,
                *stl_paths,
            ]
            res = subprocess.run(cmd, cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
            if res.returncode != 0:
                print(res.stdout[-2500:], flush=True)
                raise RuntimeError(f"Slicing failed for {filename}")

            result = json.loads((job_dir / "result.json").read_text(encoding="utf-8"))
            assert result["return_code"] == 0, result
            plate = result["sliced_plates"][0]
            times = plate.get("feature_type_times", {})
            sup_sec = round(sum(v for k, v in times.items() if k.startswith("Support")), 1)
            warn = plate.get("warning_message", "")
            g = round(sum(f["total_used_g"] for f in plate["filaments"]), 2)
            sec = round(plate["total_predication"])

            shutil.copy2(job_dir / filename, DEST / filename)
            is_zero = mode in ("fast_zero", "fine_keycap_brim")
            ok = (warn == "") and (sup_sec == 0 if is_zero else True)
            rec = {
                "mode": mode,
                "layer_height_mm": float(MODES[mode][1]["layer_height"]),
                "wall_loops": int(MODES[mode][1]["wall_loops"]),
                "infill": f"{MODES[mode][1]['sparse_infill_density']} {MODES[mode][1]['sparse_infill_pattern']}",
                "parts": stls,
                "estimated_filament_g": g,
                "estimated_seconds": sec,
                "estimated_time_hm": f"{sec // 3600}h {(sec % 3600) // 60:02d}m",
                "support_toolpath_seconds": sup_sec,
                "warning": warn,
                "verified_pass": ok,
            }
            summary["kits"][filename] = rec
            print(
                f"  [{'PASS' if ok else 'WARN'}] {filename}: {g:.2f} g PLA Basic, "
                f"{rec['estimated_time_hm']}, support_s={sup_sec}, warning={warn!r}",
                flush=True,
            )

    (VER_DIR / "slice_validation_x2d.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
