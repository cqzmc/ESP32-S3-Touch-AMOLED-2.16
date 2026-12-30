"""Validate open-source repository files, SHA-256 manifest, and verification reports (Python stdlib only)."""
from pathlib import Path, PurePosixPath
import hashlib
import json
from prepare_release import EXPECTED_BLENDS, EXPECTED_STEPS, EXPECTED_3MFS, EXPECTED_PREVIEWS, validate_reports

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
VER = OUT / "verification"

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
        "output/verification/build_manifest.json",
        "output/verification/engineering_verification.json",
        "output/verification/slice_validation_x2d.json",
    }
    required.update(f"output/previews/{n}" for n in EXPECTED_PREVIEWS)
    required.update(
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "cad").iterdir()
        if p.is_file() and (p.suffix in (".py", ".json") or p.name == "requirements.txt")
    )
    required.update(f"output/BLEND/{n}" for n in EXPECTED_BLENDS)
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

    assert not (OUT / "STL").exists(), "output/STL should not exist (intermediate STLs live in output/.cache/stl)"
    assert sorted(p.name for p in (OUT / "BLEND").glob("*.blend")) == sorted(EXPECTED_BLENDS), "Unexpected files in output/BLEND"
    assert sorted(p.name for p in (OUT / "STEP").glob("*.step")) == sorted(EXPECTED_STEPS), "Unexpected STEP files in output/STEP"
    assert sorted(p.name for p in (OUT / "3MF").glob("*.3mf")) == sorted(EXPECTED_3MFS), "Unexpected 3MF files in output/3MF"

    eng = read_json("engineering_verification.json")
    slc = read_json("slice_validation_x2d.json")
    validate_reports(eng, slc)

    print(
        f"RELEASE_VERIFIED: {len(manifest)} tracked files, {len(EXPECTED_BLENDS)} BLENDs, {len(EXPECTED_STEPS)} STEPs, "
        f"{len(EXPECTED_3MFS)} X2D 3MFs (0 warnings), {eng['passed']}/{eng['total_checks']} CAD checks passed"
    )


if __name__ == "__main__":
    main()
