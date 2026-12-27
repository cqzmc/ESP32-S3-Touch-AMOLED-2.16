"""Validate open-source repository files, SHA-256 manifest, and verification reports (Python stdlib only)."""
from pathlib import Path, PurePosixPath
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
VER = OUT / "verification"

EXPECTED_STLS = [
    "01_head_shell_charcoal.stl",
    "02_rear_cover_charcoal.stl",
    "03_hair_crown_white.stl",
    "04_headset_arch_cyan.stl",
    "05a_keycap_left_orange.stl",
    "05b_keycap_center_cyan.stl",
    "05c_keycap_right_white.stl",
    "06_body_seated_charcoal.stl",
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
    "assembly_full_with_device.step",
    "assembly_full_with_hair.step",
    "assembly_no_hair_cyberbot.step",
]

EXPECTED_3MFS = [
    "AnnieBaby_v4.1_ALL_SinglePlate_Fast_X2D.3mf",
    "AnnieBaby_v4.1_P1_Charcoal_3parts_0Sup_Fast_X2D.3mf",
    "AnnieBaby_v4.1_P2_White_Hair_Light_Fast_X2D.3mf",
    "AnnieBaby_v4.1_P3_Cyan_Headset_Fast_X2D.3mf",
    "AnnieBaby_v4.1_P4_Keycaps_3pcs_0Sup_020_X2D.3mf",
]

FORBIDDEN_PREFIXES = ("hardware/", "firmware/", "server/", "tools/", "output/.cache/", "cad/reference/")
FORBIDDEN_SUFFIXES = (".brep", ".stp", ".dwg", ".pdf", ".gcode", ".bin", ".pyc")


def read_json(name: str):
    return json.loads((VER / name).read_text(encoding="utf-8"))


def main():
    manifest = read_json("release_sha256.json")

    required = {
        "README.md",
        "LICENSE",
        ".gitignore",
        ".gitattributes",
        "docs/INSTALL_GUIDE.md",
        ".github/workflows/cad.yml",
        ".github/workflows/release.yml",
        "output/previews/hero.png",
        "output/previews/concept_c_v4_4view.png",
        "output/previews/concept_c_v4_dualmode_hollow.png",
        "output/previews/concept_c_v4_sections.png",
        "output/previews/concept_c_v4_exploded.png",
        "output/previews/concept_c_v4_printbed.png",
        "output/verification/build_manifest.json",
        "output/verification/engineering_verification.json",
        "output/verification/slice_validation_x2d.json",
    }
    required.update(
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "cad").iterdir()
        if p.is_file() and (p.suffix in (".py", ".json") or p.name == "requirements.txt")
    )
    required.update(f"output/STL/{n}" for n in EXPECTED_STLS)
    required.update(f"output/STEP/{n}" for n in EXPECTED_STEPS)
    required.update(f"output/3MF/{n}" for n in EXPECTED_3MFS)

    missing = sorted(required - set(manifest.keys()))
    assert not missing, f"Missing files in release_sha256.json: {missing}"

    for rel, expected_digest in manifest.items():
        pp = PurePosixPath(rel)
        assert not pp.is_absolute() and ".." not in pp.parts, rel
        assert not rel.startswith(FORBIDDEN_PREFIXES), f"Forbidden private/third-party path in manifest: {rel}"
        assert pp.suffix.lower() not in FORBIDDEN_SUFFIXES, f"Forbidden binary/temp suffix in manifest: {rel}"
        assert pp.name not in (".DS_Store", "Thumbs.db"), rel
        actual_digest = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert actual_digest == expected_digest, f"File changed since manifest refresh: {rel}"

    assert sorted(p.name for p in (OUT / "STL").glob("*.stl")) == sorted(EXPECTED_STLS), "Unexpected STL files in output/STL"
    assert sorted(p.name for p in (OUT / "STEP").glob("*.step")) == sorted(EXPECTED_STEPS), "Unexpected STEP files in output/STEP"
    assert sorted(p.name for p in (OUT / "3MF").glob("*.3mf")) == sorted(EXPECTED_3MFS), "Unexpected 3MF files in output/3MF"

    eng = read_json("engineering_verification.json")
    slc = read_json("slice_validation_x2d.json")
    assert eng["all_passed"] and eng["passed"] == 15 and eng["failed"] == 0, "Engineering verification not 15/15 PASS"
    assert len(slc["kits"]) == 5 and all(k["verified_pass"] and k["warning"] == "" for k in slc["kits"].values()), "X2D slicing not 5/5 PASS"

    print(
        f"RELEASE_VERIFIED: {len(manifest)} tracked files, 8 STLs, 11 STEPs, "
        f"5 X2D 3MFs (0 warnings), {eng['passed']}/{eng['total_checks']} CAD checks passed"
    )


if __name__ == "__main__":
    main()
