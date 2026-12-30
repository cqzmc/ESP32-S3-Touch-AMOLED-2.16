"""Validate v4.2 release evidence and generate SHA-256 manifests (`release_sha256.json` or `SHA256SUMS.txt`)."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
VER = OUT / "verification"

EXPECTED_BLENDS = [
    "AnnieBaby_v4.2_Assembly.blend",
]

EXPECTED_STLS = [
    "01_head_shell_charcoal.stl",
    "02_rear_cover_charcoal.stl",
    "03_hair_crown_white.stl",
    "04_headset_arch_cyan.stl",
    "05a_keycap_left_orange.stl",
    "05b_keycap_center_cyan.stl",
    "05c_keycap_right_white.stl",
    "06_body_seated_charcoal.stl",
    "07a_shoe_sole_left_cyan.stl",
    "07b_shoe_sole_right_cyan.stl",
]

EXPECTED_STEPS = [
    "01_head_shell_charcoal.step",
    "02_rear_cover_charcoal.step",
    "03_hair_crown_white.step",
    "04_headset_arch_cyan.step",
    "05a_keycap_left_orange.step",
    "05b_keycap_center_cyan.step",
    "05c_keycap_right_white.step",
    "06_body_seated_charcoal.step",
    "07a_shoe_sole_left_cyan.step",
    "07b_shoe_sole_right_cyan.step",
    "assembly_full_with_device.step",
    "assembly_full_with_hair.step",
    "assembly_no_hair_cyberbot.step",
]

EXPECTED_3MFS = [
    "AnnieBaby_v4.2_ALL_SinglePlate_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P1_Charcoal_2parts_0Sup_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P2_White_Hair_Light_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P3_Cyan_Headset_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P4_Keycaps_3pcs_0Sup_020_X2D.3mf",
    "AnnieBaby_v4.2_P5_Hoodie_3color_0Sup_020_X2D.3mf",
    "AnnieBaby_v4.2_P6_Cyan_ShoeSoles_2pcs_0Sup_016_X2D.3mf",
]

EXPECTED_PREVIEWS = [
    "hero.png",
    "hoodie.png",
    "concept_c_v4_4view.png",
    "concept_c_v4_dualmode_hollow.png",
    "concept_c_v4_sections.png",
    "concept_c_v4_exploded.png",
    "concept_c_v4_printbed.png",
    "concept_c_v4_sole_joint.png",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_reports(eng, slc):
    assert eng["all_passed"] and eng["passed"] == eng["total_checks"] == len(eng["checks"]) == 23
    assert not eng["failed"] and all(c["pass"] for c in eng["checks"])
    assert set(slc["kits"]) == set(EXPECTED_3MFS)
    paint = json.loads((VER / "build_manifest.json").read_text(encoding="utf-8"))["body_paint"]
    cached_body = OUT / ".cache" / "stl" / "06_body_seated_charcoal.stl"
    if cached_body.is_file():
        # Local build cache only: absent in a clean checkout, so CI skips the cross-check.
        assert paint["stl_sha256"] == sha256_file(cached_body)
    split = []
    for name in EXPECTED_3MFS:
        kit = slc["kits"][name]
        assert kit["verified_pass"] and not kit["warning"], name
        if "_ALL_" not in name:
            split.extend(kit["parts"])
        with zipfile.ZipFile(OUT / "3MF" / name) as project:
            assert project.testzip() is None
            info = ET.fromstring(project.read("Metadata/slice_info.config"))
            names = [obj.get("name") for obj in info.findall("plate/object") if obj.get("skipped") == "false"]
            assert sorted(names) == sorted(kit["parts"]), name
            if "_ALL_" in name:
                assert sorted(names) == sorted(EXPECTED_STLS)
            for obj in ET.fromstring(project.read("Metadata/model_settings.config")).findall("object/part"):
                item = Path(obj.find("metadata[@key='source_file']").get("value")).stem
                fc = int(obj.find("mesh_stat").get("face_count"))
                tris = eng["stl_stats"][item]["triangles"]
                if item.startswith(("03_", "04_", "06_", "07")):
                    assert fc == tris, (name, item, fc, tris)
                elif item.startswith("05"):
                    assert 0 <= tris - fc <= 4, (name, item, fc, tris)
            cfg = json.loads(project.read("Metadata/project_settings.config"))
            assert all(cfg[k] for k in ("machine_start_gcode", "machine_end_gcode", "change_filament_gcode"))
            diffs = cfg.get("different_settings_to_system", [])
            assert len(diffs) == len(cfg.get("filament_settings_id", [])) + 2, name
            proc_diff = set(filter(None, diffs[0].split(";")))
            assert proc_diff, f"Empty process diff in {name}"
            for fd in diffs[1:-1]:
                fset = set(filter(None, fd.split(";")))
                assert {"textured_plate_temp_initial_layer", "textured_plate_temp", "optional_cooling_fan_speed", "close_fan_the_first_x_layers"} <= fset, (name, fset)
            if any(k in name for k in ("_P2_", "_ALL_")):
                assert {"enable_support", "support_type", "support_style", "support_threshold_angle", "support_on_build_plate_only", "tree_support_wall_count", "brim_width"} <= proc_diff, (name, proc_diff)
            if "_P5_" in name:
                assert {"bottom_shell_layers", "prime_tower_max_speed", "wall_loops"} <= proc_diff, (name, proc_diff)
            assert project.getinfo("Metadata/plate_1.gcode").file_size > 10000
            if any(k in name for k in ("_P1_", "_P3_", "_P4_", "_P5_", "_P6_")):
                assert kit["support_toolpath_seconds"] == 0 and cfg["enable_support"] == "0"
            if "_P5_" in name:
                assert kit["parts"] == ["06_body_seated_charcoal.stl"]
                assert cfg["filament_colour"] == list(kit["palette"].values())
                assert cfg["enable_prime_tower"] == "1" and kit["prime_tower_seconds"] > 0
                assert len(kit["filament_usage"]) == 3 and all(f["main_used_g"] > 0 for f in kit["filament_usage"])
                model = project.read("3D/Objects/object_1.model")
                labels = re.findall(rb'paint_color="([^"]+)"', model)
                codes = {"charcoal": b"4", "white": b"8", "cyan": b"0C"}
                assert set(labels) == set(codes.values())
                assert labels == [codes[c] for c, count in paint["face_runs"] for _ in range(count)]
                assert len(labels) == kit["painted_triangles"] == eng["stl_stats"]["06_body_seated_charcoal"]["triangles"]
                with project.open("Metadata/plate_1.gcode") as stream:
                    assert sum(line.startswith(b"M620 ") for line in stream) >= kit["filament_changes"] > 0
            if "_P6_" in name:
                assert kit["parts"] == ["07a_shoe_sole_left_cyan.stl", "07b_shoe_sole_right_cyan.stl"]
                assert cfg["layer_height"] == "0.16"
    assert sorted(split) == sorted(EXPECTED_STLS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-only", action="store_true", help="Write output/verification/release_sha256.json and exit")
    args = parser.parse_args()

    eng = json.loads((VER / "engineering_verification.json").read_text(encoding="utf-8"))
    slc = json.loads((VER / "slice_validation_x2d.json").read_text(encoding="utf-8"))
    validate_reports(eng, slc)

    files = {}

    def add(p: Path):
        assert p.is_file(), f"Missing required release file: {p}"
        files[p.relative_to(ROOT).as_posix()] = p

    for rel in [
        "README.md",
        "LICENSE",
        ".gitignore",
        ".gitattributes",
        "docs/INSTALL_GUIDE.md",
        ".github/workflows/cad.yml",
        ".github/workflows/release.yml",
    ]:
        add(ROOT / rel)

    for p in sorted((ROOT / "cad").iterdir()):
        if p.is_file() and (p.suffix in (".py", ".json") or p.name == "requirements.txt"):
            add(p)

    for name in EXPECTED_BLENDS:
        add(OUT / "BLEND" / name)
    for name in EXPECTED_STEPS:
        add(OUT / "STEP" / name)
    for name in EXPECTED_3MFS:
        add(OUT / "3MF" / name)
    for name in EXPECTED_PREVIEWS:
        add(OUT / "previews" / name)
    for name in ("build_manifest.json", "engineering_verification.json", "slice_validation_x2d.json"):
        add(VER / name)

    manifest = {rel: sha256_file(path) for rel, path in sorted(files.items())}
    if args.manifest_only:
        mp = VER / "release_sha256.json"
        mp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(json.dumps({"manifest_files": len(manifest), "status": "ok"}, ensure_ascii=False))
        return

    assets = [
        *[OUT / "BLEND" / n for n in EXPECTED_BLENDS],
        *[OUT / "STEP" / n for n in EXPECTED_STEPS],
        *[OUT / "3MF" / n for n in EXPECTED_3MFS],
    ]
    sums = "".join(f"{sha256_file(p)}  {p.name}\n" for p in assets)
    (OUT / "SHA256SUMS.txt").write_text(sums, encoding="utf-8", newline="\n")
    print(json.dumps({"model_assets": len(assets), "checks_passed": eng["passed"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
