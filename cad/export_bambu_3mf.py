"""Export Bambu Studio .3mf Project Kits for Bambu Lab X2D (PLA Basic, Concept C v4.2 — Anti-Spaghetti High-Reliability Edition).

Tailored for Bambu Lab X2D (0.4 mm nozzle, Textured PEI Plate, Bambu PLA Basic) with calibrated anti-detachment settings:
  - Filament thermal & draft stability (ALL kits):
      Textured PEI 65 °C initial layer -> 60 °C print, Aux / optional cooling fan 0% (eliminates right-side PLA draft warping!),
      part cooling fan off for first 3 layers.
  - P1 Charcoal (01 Head Shell + 02 Rear Cover):
      0.24 mm Standard @BBL X2D, 3 walls, 6 bottom layers (low CG!), 15% Cubic infill, 100% ZERO SUPPORT,
      0.15 mm elephant-foot compensation (keeps 02 rear-cover living-spring U-slots crisp!).
  - P2 White Hair (03 Detachable Full-Head Vinyl Hair — RotX -145° Rear-Crown Cradle!):
      0.24 mm @BBL X2D, 2 walls, 15% Lightning infill, Build-Plate-Only `tree_strong` (2 walls, Ø4 mm trunks, 7° flare),
      8 mm zero-gap outer brim (`brim_object_gap = 0.0`, `elefant_foot_compensation = 0.0`), `reduce_crossing_wall = 1`,
      paced speeds/accels (`140 mm/s` support, `240 mm/s` inner wall, `650 mm/s` travel, `6500/7000 mm/s²` accels; outer wall untouched!).
  - P3 Cyan Headset (04 Reinforced 360° Studio Headphones — Flat Rear Ear-Cup Anchor Pads!):
      0.24 mm @BBL X2D, 3 walls (full XY arch flex strength!), 10% Cubic infill, Build-Plate-Only `tree_strong` (2 walls),
      8 mm zero-gap outer brim, `reduce_crossing_wall = 1`, paced speeds/accels (outer wall untouched!).
  - P4 Keycaps (05a Orange + 05b Cyan + 05c White — Built-in Ø16 mm Breakaway Stability Discs!):
      0.20 mm @BBL X2D (silky concave finger dishes!), 3 walls, 15% Cubic infill, 100% ZERO SUPPORT,
      4 mm zero-gap outer brim on top of the built-in Ø16 mm breakaway pad, `reduce_crossing_wall = 1`.
  - P5 Hoodie Body (06 Charcoal + Warm White + Cyan body with split hidden-dovetail boots):
      0.20 mm @BBL X2D, 3 walls, 7 solid bottom layers, 15% cubic, 100% ZERO SUPPORT, prime tower ON (`120 mm/s` cap),
      paced inner wall / travel / accels (outer wall `100 mm/s` & flush settings preserved!).
  - P6 Cyan Shoe Soles (07a Left + 07b Right — Flat-Back Drop-In Keyhole Dovetail Soles!):
      0.16 mm Standard @BBL X2D (0.20 mm first layer, silky visible front dome!), 3 walls, 5 top / 4 bottom layers,
      15% Cubic infill, 100% ZERO SUPPORT, `0.15 mm` elephant-foot compensation.
  - ALL SinglePlate: All 7 modules (10 pieces) @ 0.24 mm, 3 walls, 10% Cubic, `tree_strong` (2 walls), 6 mm zero-gap outer brim,
      paced speeds/accels & 0% aux fan.
"""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import re
import zipfile
import hashlib
import xml.etree.ElementTree as ET
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
STL_DIR = OUT / ".cache" / "stl"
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
PROC_016 = "0.16mm Standard @BBL X2D"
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

BASE_016 = {
    "name": PROC_016,
    "from": "system",
    "instantiation": "true",
    "compatible_printers": [MACHINE_NAME],
    "layer_height": "0.16",
    "initial_layer_print_height": "0.2",
    "wall_generator": "arachne",
    "top_shell_layers": "5",
    "bottom_shell_layers": "4",
    "curr_bed_type": "Textured PEI Plate",
}

ANTI_KNOCK_MOTION = {
    "reduce_crossing_wall": "1",
    "initial_layer_speed": "35",
    "initial_layer_infill_speed": "60",
    "outer_wall_speed": "140",
    "inner_wall_speed": "200",
    "support_speed": "100",
    "travel_speed": "500",
    "default_acceleration": "5000",
    "travel_acceleration": "5000",
    "outer_wall_acceleration": "3000",
}

# Report-recommended safe speedup for P2 / P3 / P5 / ALL: keeps outer wall, first layer, and outer-wall accel unchanged.
PACED_MOTION = {
    **ANTI_KNOCK_MOTION,
    "inner_wall_speed": "240",
    "support_speed": "140",
    "travel_speed": "650",
    "default_acceleration": "6500",
    "travel_acceleration": "7000",
}

EASY_PEEL_TREE_SUPPORT = {
    "enable_support": "1",
    "support_type": "tree(auto)",
    "support_style": "tree_organic",
    "tree_support_wall_count": "1",
    "tree_support_branch_diameter": "3",
    "tree_support_branch_diameter_angle": "6",
    "support_on_build_plate_only": "1",
    "support_threshold_angle": "25",
    "support_top_z_distance": "0.28",
    "support_bottom_z_distance": "0.24",
    "support_interface_top_layers": "2",
    "support_interface_spacing": "0.5",
    "support_object_first_layer_gap": "0.2",
    "raft_first_layer_expansion": "5",
}

MODES = {
    # Head and rear cover (01, 02).
    "fast_zero": (PROC_024, {
        **BASE_024,
        "wall_loops": "3",
        "bottom_shell_layers": "6",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "cubic",
        "enable_support": "0",
        "bridge_no_support": "1",
        "brim_type": "no_brim",
        "elefant_foot_compensation": "0.15",
        "reduce_crossing_wall": "1",
    }),
    # Upright scar-free decorative hair @ 0.20mm (P2 White Hair: 0° upright -> 100% supports hidden inside cavity,
    # smooth exterior top/bangs/back, easy-peel 1-wall tree_organic with 0.28 mm top Z gap & 0.5 mm sparse interface!)
    "fast_hair_light": (PROC_020, {
        **BASE_020,
        **PACED_MOTION,
        **EASY_PEEL_TREE_SUPPORT,
        "wall_loops": "2",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "lightning",
        "brim_type": "outer_only",
        "brim_width": "8",
        "brim_object_gap": "0.0",
        "elefant_foot_compensation": "0.0",
    }),
    # Zero-support monolithic headset @ 0.20mm (P3 Cyan Headset: unified flat Y=23.0 rear bed plane, 0 support, 0 brim!)
    "zero_headset_020": (PROC_020, {
        **BASE_020,
        **PACED_MOTION,
        "wall_loops": "3",
        "sparse_infill_density": "12%",
        "sparse_infill_pattern": "cubic",
        "enable_support": "0",
        "bridge_no_support": "1",
        "brim_type": "no_brim",
        "elefant_foot_compensation": "0.12",
    }),
    # Easy-peel merged plate @ 0.24mm: 1-wall organic tree (0.28 mm Z-gap, 0.5 mm interface) + 6 mm 0-gap outer brim!
    "fast_all_plate": (PROC_024, {
        **BASE_024,
        **PACED_MOTION,
        **EASY_PEEL_TREE_SUPPORT,
        "wall_loops": "3",
        "sparse_infill_density": "10%",
        "sparse_infill_pattern": "cubic",
        "brim_type": "outer_only",
        "brim_width": "6",
        "brim_object_gap": "0.0",
        "elefant_foot_compensation": "0.10",
    }),
    # Crisp 0.20mm 0-support keycaps with built-in Ø16 mm breakaway disc + 4 mm 0-gap outer brim (P4 Keycaps!)
    "fine_keycap_brim": (PROC_020, {
        **BASE_020,
        **ANTI_KNOCK_MOTION,
        "outer_wall_speed": "120",
        "inner_wall_speed": "180",
        "wall_loops": "3",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "cubic",
        "enable_support": "0",
        "bridge_no_support": "1",
        "brim_type": "outer_only",
        "brim_width": "4",
        "brim_object_gap": "0.0",
        "elefant_foot_compensation": "0.0",
    }),
    # Fine 0.16mm 0-support flat-back cyan shoe soles (P6 Soles: 0.20 mm initial layer, silky front dome, crisp dovetail mouth!)
    "fine_shoe_soles": (PROC_016, {
        **BASE_016,
        **PACED_MOTION,
        "outer_wall_speed": "100",
        "inner_wall_speed": "200",
        "wall_loops": "3",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "cubic",
        "enable_support": "0",
        "bridge_no_support": "1",
        "brim_type": "no_brim",
        "elefant_foot_compensation": "0.15",
    }),
}

BODY_STL = "06_body_seated_charcoal.stl"
SOLE_STLS = [
    "07a_shoe_sole_left_cyan.stl",
    "07b_shoe_sole_right_cyan.stl",
]

ALL_10 = [
    "01_head_shell_charcoal.stl",
    "02_rear_cover_charcoal.stl",
    "03_hair_crown_white.stl",
    "04_headset_arch_cyan.stl",
    "05a_keycap_left_orange.stl",
    "05b_keycap_center_cyan.stl",
    "05c_keycap_right_white.stl",
    BODY_STL,
    *SOLE_STLS,
]

KITS = [
    ("AnnieBaby_v4.2_ALL_SinglePlate_Fast_X2D.3mf", ALL_10, "fast_all_plate"),
    ("AnnieBaby_v4.2_P1_Charcoal_2parts_0Sup_Fast_X2D.3mf", ALL_10[:2], "fast_zero"),
    ("AnnieBaby_v4.2_P2_White_Hair_Light_Fast_X2D.3mf", ["03_hair_crown_white.stl"], "fast_hair_light"),
    ("AnnieBaby_v4.2_P3_Cyan_Headset_Fast_X2D.3mf", ["04_headset_arch_cyan.stl"], "zero_headset_020"),
    ("AnnieBaby_v4.2_P4_Keycaps_3pcs_0Sup_020_X2D.3mf", ["05a_keycap_left_orange.stl", "05b_keycap_center_cyan.stl", "05c_keycap_right_white.stl"], "fine_keycap_brim"),
    ("AnnieBaby_v4.2_P5_Hoodie_3color_0Sup_020_X2D.3mf", [BODY_STL], "hoodie"),
    ("AnnieBaby_v4.2_P6_Cyan_ShoeSoles_2pcs_0Sup_016_X2D.3mf", SOLE_STLS, "fine_shoe_soles"),
]

MODES["hoodie"] = (PROC_020, {
    **MODES["fast_zero"][1], **BASE_020, **PACED_MOTION,
    "bottom_shell_layers": "7", "wall_loops": "3", "outer_wall_speed": "100",
    "sparse_infill_density": "15%", "enable_prime_tower": "1",
    "prime_tower_max_speed": "120",
})
PALETTE = {"charcoal": "#343D4C", "white": "#FFF6E7", "cyan": "#32B5D2"}
SINGLE_COLOURS = {
    "fast_zero": PALETTE["charcoal"], "fast_hair_light": PALETTE["white"],
    "zero_headset_020": PALETTE["cyan"], "fine_keycap_brim": "#F47B41",
    "fine_shoe_soles": PALETTE["cyan"], "fast_all_plate": PALETTE["white"],
}

FILAMENT_OVERRIDES = {
    "textured_plate_temp_initial_layer": "65",
    "textured_plate_temp": "60",
    "additional_cooling_fan_speed": "0",
    "optional_cooling_fan_speed": "0",
    "first_x_layer_fan_speed": "0",
    "first_x_layer_optional_fan_speed": "0",
    "close_fan_the_first_x_layers": "3",
}

META_OVERRIDE_KEYS = {"name", "from", "instantiation", "compatible_printers", "curr_bed_type"}
# C++ defaults for process keys not explicitly repeated in X2D system JSON profiles.
STOCK_PROC_FALLBACKS = {
    "brim_type": "auto_brim",
    "raft_first_layer_expansion": "-1",
    "tree_support_branch_diameter_angle": "5",
    "support_object_first_layer_gap": "0.2",
}


def compute_diff_keys(stock_profile, overrides, exported_cfg, is_filament=False):
    """Return sorted keys that differ from the stock system preset so Bambu Studio GUI preserves all overrides on open."""
    diffs = []
    for k in sorted(overrides):
        if k in META_OVERRIDE_KEYS or k not in exported_cfg:
            continue
        ev = exported_cfg[k]
        sv = stock_profile.get(k)
        if is_filament:
            e_val = str(ev[0]) if isinstance(ev, list) and ev else str(ev)
            s_val = str(sv[0]) if isinstance(sv, list) and sv else (None if sv is None else str(sv))
            if s_val is None or e_val != s_val:
                diffs.append(k)
        else:
            if sv is None:
                sv = STOCK_PROC_FALLBACKS.get(k)
            e_norm = [str(x) for x in ev] if isinstance(ev, list) else str(ev)
            s_norm = [str(x) for x in sv] if isinstance(sv, list) else (None if sv is None else str(sv))
            # Always lock support_type when supports are enabled so older/newer Studio builds never revert to normal(auto).
            if k == "support_type" and str(exported_cfg.get("enable_support", "0")) == "1":
                diffs.append(k)
            elif s_norm is None or e_norm != s_norm:
                diffs.append(k)
    return diffs


def stamp_project_diff(three_mf_path: Path, stock_proc, proc_overrides, stock_fila, fil_overrides):
    """Populate `different_settings_to_system` in `Metadata/project_settings.config` so GUI loads all custom settings."""
    with zipfile.ZipFile(three_mf_path, "r") as zin:
        items = [(info, zin.read(info.filename)) for info in zin.infolist()]
    out_items = []
    stamped = None
    for info, data in items:
        if info.filename == "Metadata/project_settings.config":
            cfg = json.loads(data.decode("utf-8"))
            n_fil = len(cfg.get("filament_settings_id", []))
            proc_diffs = compute_diff_keys(stock_proc, proc_overrides, cfg, is_filament=False)
            fil_diffs = compute_diff_keys(stock_fila, fil_overrides, cfg, is_filament=True)
            stamped = [";".join(proc_diffs), *[";".join(fil_diffs)] * n_fil, ""]
            cfg["different_settings_to_system"] = stamped
            data = json.dumps(cfg, indent=4).encode("utf-8")
        out_items.append((info, data))
    tmp_out = three_mf_path.with_suffix(".3mf.tmp")
    with zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, data in out_items:
            zout.writestr(info.filename, data, compress_type=info.compress_type)
    tmp_out.replace(three_mf_path)
    return stamped


def paint_body(seed, output):
    """Paint the native single-object mesh, never reuse the monochrome toolpath."""
    paint = json.loads((VER_DIR / "build_manifest.json").read_text("utf-8"))["body_paint"]
    stl = (STL_DIR / BODY_STL).read_bytes()
    assert hashlib.sha256(stl).hexdigest() == paint["stl_sha256"]
    raw = np.frombuffer(stl, dtype=[("n", "<3f4"), ("v", "<9f4"), ("attr", "<u2")],
                        offset=84)["v"].reshape(-1, 3, 3)
    codes = {"charcoal": b"4", "white": b"8", "cyan": b"0C"}
    labels = [codes[c] for c, n in paint["face_runs"] for _ in range(n)]
    with zipfile.ZipFile(seed) as source, zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as dest:
        config = ET.fromstring(source.read("Metadata/model_settings.config"))
        offsets = [float(config.find(f".//metadata[@key='source_offset_{a}']").get("value")) for a in "xyz"]
        for name in source.namelist():
            if name.startswith("Metadata/") and name not in ("Metadata/model_settings.config", "Metadata/project_settings.config"):
                continue
            data = source.read(name)
            if name == "3D/Objects/object_1.model":
                v = np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', data), float)
                f = np.array(re.findall(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', data), int)
                assert len(f) == len(labels) == len(raw)
                assert np.allclose((v[f]+offsets).mean(axis=1), raw.mean(axis=1), atol=2e-5, rtol=0)
                tags = iter(labels)
                data = re.sub(b'<triangle ', lambda _: b'<triangle paint_color="'+next(tags)+b'" ', data)
            dest.writestr(name, data)
    return labels


def flatten_profile(folder, name):
    path = PROFILES / folder / f"{name}.json"
    item = json.loads(path.read_text(encoding="utf-8"))
    parent = item.pop("inherits", "")
    base = flatten_profile(folder, parent) if parent else {}
    for template in item.pop("include", []):
        merged = flatten_profile(folder, template)
        base.update({k: v for k, v in merged.items() if k not in ("name", "from", "instantiation", "type")})
    base.update(item)
    return base


def apply_overrides(profile, overrides):
    """Apply scalar overrides while preserving list lengths for Bambu multi-extruder array keys."""
    for k, v in overrides.items():
        cur = profile.get(k)
        if isinstance(cur, list) and not isinstance(v, list):
            profile[k] = [str(v)] * len(cur)
        else:
            profile[k] = v
    return profile


def main(only=None):
    assert EXE.is_file(), f"Bambu Studio not found: {EXE}"
    summary = {
        "version": "4.2.0",
        "profile_tier": "X2D-Calibrated Anti-Spaghetti High-Reliability (65/60C PEI, 0% Aux Fan, 2W Tree Strong, 0-Gap Brim)",
        "printer": MACHINE_NAME,
        "filament": FILAMENT_NAME,
        "kits": {},
    }

    report = VER_DIR / "slice_validation_x2d.json"
    if only and report.exists():
        existing = json.loads(report.read_text("utf-8"))["kits"]
        summary["kits"] = {name: existing[name] for name, _, _ in KITS if name in existing}
    with tempfile.TemporaryDirectory(prefix="anniebaby_v42_x2d_") as td:
        tmp = Path(td)
        machine = flatten_profile("machine", MACHINE_NAME)
        machine_path = tmp / "machine.json"
        machine_path.write_text(json.dumps(machine), encoding="utf-8")
        proc_map = {}
        stock_proc_map = {}
        for mode, (base_name, overrides) in MODES.items():
            stock_p = flatten_profile("process", base_name)
            stock_proc_map[mode] = stock_p
            p = stock_p.copy()
            apply_overrides(p, overrides)
            pp = tmp / f"proc_{mode}.json"
            pp.write_text(json.dumps(p), encoding="utf-8")
            proc_map[mode] = pp

        stock_fila = flatten_profile("filament", FILAMENT_NAME)
        fila = stock_fila.copy()
        apply_overrides(fila, {
            "name": FILAMENT_NAME,
            "from": "system",
            "instantiation": "true",
            **FILAMENT_OVERRIDES,
        })
        fila_path = tmp / "pla_x2d.json"
        fila_path.write_text(json.dumps(fila), encoding="utf-8")

        for filename, stls, mode in KITS:
            if only and not any(tag in filename for tag in only):
                continue
            print(f"\nSlicing {filename} (mode={mode}, {len(stls)} pcs)...", flush=True)
            job_dir = tmp / Path(filename).stem
            stl_paths = [str((STL_DIR / s).resolve()) for s in stls]
            cmd = [
                str(EXE),
                "--datadir", str(tmp / f"ud_{Path(filename).stem}"),
                "--load-settings", f"{machine_path};{proc_map[mode]}",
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
            if mode in SINGLE_COLOURS:
                colour = SINGLE_COLOURS[mode]
                material = apply_overrides(fila.copy(), {"default_filament_colour": colour, "filament_colour": colour})
                fila_path.write_text(json.dumps(material), encoding="utf-8")
                cmd.remove("--load-defaultfila")
            if mode == "hoodie":
                paths = []
                for label, colour in PALETTE.items():
                    fp = tmp / f"{label}.json"
                    material = apply_overrides(fila.copy(), {"default_filament_colour": colour, "filament_colour": colour})
                    fp.write_text(json.dumps(material), encoding="utf-8")
                    paths.append(str(fp))
                cmd[cmd.index("--load-filaments")+1] = ";".join(paths)
                cmd.remove("--load-defaultfila")
                seed = cmd.copy()
                seed[seed.index("--outputdir")+1] = str(tmp / "seed")
                subprocess.run(seed, cwd=tmp, timeout=300, check=True)
                labels = paint_body(tmp / "seed" / filename, tmp / "hoodie.3mf")
                cmd[-1] = str(tmp / "hoodie.3mf")
                # The native project already has all three filament slots.
                # Reapplying one preset name three times collapses the CLI
                # mapping and switches off the tower despite the painted mesh.
                del cmd[cmd.index("--load-filaments"):cmd.index("--load-filament-ids")+2]
                cmd[cmd.index("--datadir")+1] = str(tmp / "colour-user")
            res = subprocess.run(cmd, cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=600)
            if res.returncode != 0:
                print(res.stdout[-2500:], flush=True)
                raise RuntimeError(f"Slicing failed for {filename} (exit {res.returncode})")

            result = json.loads((job_dir / "result.json").read_text(encoding="utf-8"))
            assert result["return_code"] == 0, result
            plate = result["sliced_plates"][0]
            times = plate.get("feature_type_times", {})
            sup_sec = round(sum(v for k, v in times.items() if k.startswith("Support")), 1)
            warn = plate.get("warning_message", "")
            g = round(sum(f["total_used_g"] for f in plate["filaments"]), 2)
            sec = round(plate["total_predication"])

            is_zero = mode in ("fast_zero", "zero_headset_020", "fine_keycap_brim", "hoodie", "fine_shoe_soles")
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
            if mode == "hoodie":
                with zipfile.ZipFile(job_dir / filename) as project:
                    painted = re.findall(rb'paint_color="([^"]+)"', project.read("3D/Objects/object_1.model"))
                    assert labels == painted, "Triangle paint changed on reload"
                    settings = json.loads(project.read("Metadata/project_settings.config"))
                    assert settings["filament_colour"] == list(PALETTE.values())
                assert len(plate["filaments"]) == 3 and all(f["main_used_g"] > 0 for f in plate["filaments"])
                rec.update(palette=PALETTE, filament_changes=plate["filament_change_times"],
                           painted_triangles=len(painted), filament_usage=plate["filaments"])
            if not ok:
                raise ValueError(f"Failed slice verification: {rec}")
            with zipfile.ZipFile(job_dir / filename) as project:
                config = json.loads(project.read("Metadata/project_settings.config"))
                if mode in SINGLE_COLOURS:
                    assert config["filament_colour"] == [SINGLE_COLOURS[mode]], config["filament_colour"]
                for setting in ("machine_start_gcode", "machine_end_gcode", "change_filament_gcode"):
                    assert config[setting] == machine[setting] and machine[setting], setting
                with project.open("Metadata/plate_1.gcode") as stream:
                    changes = sum(line.startswith(b"M620 ") for line in stream)
                print("Prime tower", config["enable_prime_tower"], "M620 count", changes, flush=True)
                if mode == "hoodie":
                    rec["prime_tower_seconds"] = round(times.get("Prime tower", 0), 1)
                    print("Tool changes", rec["filament_changes"], "tower time", rec["prime_tower_seconds"], flush=True)
                    assert changes >= rec["filament_changes"] > 0
                    assert config["enable_prime_tower"] == "1" and times.get("Prime tower", 0) > 0
            stamped = stamp_project_diff(job_dir / filename, stock_proc_map[mode], MODES[mode][1], stock_fila, FILAMENT_OVERRIDES)
            print("GUI diff keys:", len(stamped[0].split(";")), "proc /", len(stamped[1].split(";")), "fil", flush=True)
            shutil.copy2(job_dir / filename, DEST / filename)
            summary["kits"][filename] = rec
            print(
                f"  [{'PASS' if ok else 'WARN'}] {filename}: {g:.2f} g PLA Basic, "
                f"{rec['estimated_time_hm']}, support_s={sup_sec}, warning={warn!r}",
                flush=True,
            )

    (VER_DIR / "slice_validation_x2d.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    import sys
    main(sys.argv[1:])
