"""Validate v4.2 release evidence and generate SHA-256 manifests (`release_sha256.json` or `SHA256SUMS.txt`)."""
from pathlib import Path
import argparse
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
    "AnnieBaby_v4.2_ALL_SinglePlate_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P1_Charcoal_3parts_0Sup_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P2_White_Hair_Light_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P3_Cyan_Headset_Fast_X2D.3mf",
    "AnnieBaby_v4.2_P4_Keycaps_3pcs_0Sup_020_X2D.3mf",
]

EXPECTED_PREVIEWS = [
    "hero.png",
    "concept_c_v4_4view.png",
    "concept_c_v4_dualmode_hollow.png",
    "concept_c_v4_sections.png",
    "concept_c_v4_exploded.png",
    "concept_c_v4_printbed.png",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-only", action="store_true", help="Write output/verification/release_sha256.json and exit")
    args = parser.parse_args()

    eng = json.loads((VER / "engineering_verification.json").read_text(encoding="utf-8"))
    slc = json.loads((VER / "slice_validation_x2d.json").read_text(encoding="utf-8"))
    assert eng["all_passed"] and eng["total_checks"] == 15, "Engineering verification must pass 15/15"
    assert len(slc["kits"]) == 5 and all(k["verified_pass"] and k["warning"] == "" for k in slc["kits"].values()), "All 5 X2D slices must pass with zero warnings"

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

    for name in EXPECTED_STLS:
        add(OUT / "STL" / name)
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
        *[OUT / "STL" / n for n in EXPECTED_STLS],
        *[OUT / "STEP" / n for n in EXPECTED_STEPS],
        *[OUT / "3MF" / n for n in EXPECTED_3MFS],
    ]
    sums = "".join(f"{sha256_file(p)}  {p.name}\n" for p in assets)
    (OUT / "SHA256SUMS.txt").write_text(sums, encoding="utf-8", newline="\n")
    print(json.dumps({"model_assets": len(assets), "checks_passed": eng["passed"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
