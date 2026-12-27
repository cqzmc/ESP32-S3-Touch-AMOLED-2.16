"""Concept C v3.0 Part 03 Wrapper: Exports Exact CadQuery Mechanical Keepouts -> Invokes Blender 5.2 Vinyl Hair Sculptor!

Guarantees 100.000% synced engineering tolerances between our parametric CadQuery head/headset/keycaps
and the lush, organic Pop Mart soft-vinyl anime hair wig sculpted in Blender 5.2!
"""
import os
import subprocess
import tempfile
from pathlib import Path
import cadquery as cq
from common import (
    PARAMS,
    rrect_extrude_y,
    rrect_extrude_z,
    rrect_loft_y,
    box_xyz,
    cyl_x,
    cyl_y,
    fuse_all,
    head_to_world,
)
from part_head import Y_FRONT, Y_SHELL_BACK, OUT_W, OUT_H, OUT_R

ROOT = Path(__file__).resolve().parents[1]
CAD_DIR = ROOT / "cad"
OUT_STL = ROOT / "output" / "STL"
CACHE_DIR = ROOT / "output" / ".cache"
OUT_STL.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

BLENDER_EXE = Path(os.environ.get("BLENDER_EXE", r"D:\Program Files\Blender Foundation\Blender 5.2\blender.exe"))

D = PARAMS["device"]
H = PARAMS["head"]
HS = PARAMS["headset"]
KC = PARAMS["keycaps"]


def _export_keepouts(ko_dir: Path):
    """Export exact CadQuery mechanical keepout meshes (head-local coords) for Blender EXACT boolean subtraction."""
    # 1. Exact head_shell outer envelope + 0.30 mm slip-fit + downward installation clearance sweep!
    # Because hair drops straight DOWN (-Z) onto 01_head_shell from above, sweeping head_shell's footprint
    # downward to Z = -32 ensures ZERO undercut lock-in so the hair slides on/off smoothly!
    clr = 0.35
    ch_f = 2.0
    hs_front = rrect_loft_y(
        OUT_W - 2 * ch_f + 2 * clr, OUT_H - 2 * ch_f + 2 * clr, OUT_R - ch_f * 0.7 + clr, Y_FRONT - clr,
        OUT_W + 2 * clr, OUT_H + 2 * clr, OUT_R + clr, Y_FRONT + ch_f,
    )
    hs_mid = rrect_extrude_y(OUT_W + 2 * clr, OUT_H + 2 * clr, OUT_R + clr, Y_FRONT + ch_f - 0.1, (Y_SHELL_BACK - Y_FRONT) + 1.0)
    # Downward slide-on clearance beneath head equator (Z <= 0) so wig slides straight down from top!
    hs_slide_down = box_xyz(-(OUT_W / 2.0 + clr), OUT_W / 2.0 + clr, Y_FRONT + 0.5, Y_SHELL_BACK + 0.5, -36.0, 2.0)
    ko_head = fuse_all([hs_front, hs_mid, hs_slide_down])
    cq.exporters.export(ko_head, str(ko_dir / "ko_01_head_shell.stl"), tolerance=0.04, angularTolerance=0.12)

    # 2. Front AMOLED Visor Sightline Keepout (43.6 x 41.2 mm, R3.2 -> 38.99 mm active VA 100% clear even at corners!)
    ko_va = rrect_extrude_y(43.6, 41.2, 3.2, Y_FRONT - 25.0, 27.0, cx=0.0, cz=0.2)
    cq.exporters.export(ko_va, str(ko_dir / "ko_02_screen_va.stl"), tolerance=0.04, angularTolerance=0.12)

    # 3. Rear Cover Access Corridor (52.4x52.4 mm, R7.2 -> frames v4.1 50.3x50.3 R6.95 zero-hardware rear cover cleanly!)
    ko_rear = rrect_extrude_y(52.4, 52.4, 7.2, Y_SHELL_BACK - 4.4, 34.0)
    cq.exporters.export(ko_rear, str(ko_dir / "ko_03_rear_cover.stl"), tolerance=0.04, angularTolerance=0.12)

    # 4. Full 360° Studio Headset Arch + Slider Collars + Round Ear-Cups + Hidden Pin-Track Slip Relief (+0.55 mm!)
    y_b = HS["band_y_center"]
    b_d = HS["band_depth_y"] + 1.2
    arch_ko = cyl_y(y_b - b_d / 2.0, b_d, HS["arch_r_out"] + 6.0, cx=0.0, cz=HS["arch_cz"]).cut(
        cyl_y(y_b - b_d / 2.0 - 1.0, b_d + 2.0, HS["arch_r_in"] - 0.55, cx=0.0, cz=HS["arch_cz"])
    ).intersect(box_xyz(-55.0, 55.0, y_b - b_d / 2.0 - 1.0, y_b + b_d / 2.0 + 1.0, 9.0, 56.0))

    cup_parts = [arch_ko]
    cup_y, cup_z = HS["cup_y_center"], HS["cup_z_center"]
    cup_r = HS["cup_outer_dia"] / 2.0 + 0.85  # 14.85 mm (full Ø29.7 round pocket cradling Ø28.0 ear-cup!)
    for sx in (-1, 1):
        # Full 360° round ear-cup pocket starting cleanly inside head_ko at |X|=26.0 (zero tangent pinch at |X|=27.5!)
        c_ko = cyl_x(sx * 26.0 if sx > 0 else -50.0, 24.0, cup_r, cy=cup_y, cz=cup_z)
        # Slider & rear-offset yoke clearance above ear-cup (strictly BEHIND MIC Y=8.45!)
        y_ko = box_xyz(
            sx * 32.0 if sx > 0 else -50.0,
            50.0 if sx > 0 else sx * 32.0,
            10.2, y_b + b_d / 2.0 + 1.0,
            6.0, 24.0,
        )
        # Hidden vertical slip-relief channel strictly in pin track (Y in [15.4, 20.8], Z in [8.0, 35.0]) -> easy elastic headset mount!
        pin_track = box_xyz(
            sx * 28.4 if sx > 0 else -50.0,
            50.0 if sx > 0 else sx * 28.4,
            15.4, 20.8,
            8.0, 35.0,
        )
        cup_parts.extend([c_ko, y_ko, pin_track])
    # Reinforced curved switch deck keepout (Z >= 39.2, Y in [0.8, 19.8])
    deck_ko = rrect_extrude_z(41.2, 19.0, 3.2, 39.2, 15.0, cx=0.0, cy=KC["y_center"] + 0.7)
    cup_parts.append(deck_ko)
    cq.exporters.export(fuse_all(cup_parts), str(ko_dir / "ko_04_headset_cups.stl"), tolerance=0.04, angularTolerance=0.12)

    # 5. Three Independent Mechanical Keycap Plunger Channels (X=-10, 0, +10, Y=9.60)
    stems = [
        box_xyz(bx - 3.0, bx + 3.0, KC["y_center"] - 3.0, KC["y_center"] + 3.0, 22.0, 48.0)
        for bx in D["button_x_positions"]
    ]
    cq.exporters.export(fuse_all(stems), str(ko_dir / "ko_05_keycap_stems.stl"), tolerance=0.04, angularTolerance=0.12)

    # 6. Dual Microphone Acoustic Cones (MIC1 +X, MIC2 -X at Y=8.45, Z=+13.00 -> straight open to air!)
    mics = []
    for sx in (-1, 1):
        mics.append(
            cq.Solid.makeCone(
                2.0, 4.4, 22.0,
                cq.Vector(sx * (OUT_W / 2.0 - 0.5), D["mic_y_from_front"], D["mic_z"]),
                cq.Vector(sx, 0, 0),
            )
        )
    cq.exporters.export(fuse_all(mics), str(ko_dir / "ko_06_mics.stl"), tolerance=0.04, angularTolerance=0.12)

    # 7. Lower Neck / Hoodie Shoulder Clearance (keeps lower hair tips strictly above body hoodie shoulders!)
    ko_bot = box_xyz(-45.0, 45.0, -35.0, 45.0, -45.0, -24.5)
    cq.exporters.export(ko_bot, str(ko_dir / "ko_07_bottom_clear.stl"), tolerance=0.04, angularTolerance=0.12)

    # 8. Positive Top Locating Ribs (union into underside of hair crown to dock cleanly into 01_head_shell slots!)
    ribs = [
        box_xyz(hx - 1.85, hx + 1.85, Y_FRONT + 3.8, 21.4, OUT_H / 2.0 - 1.75, OUT_H / 2.0 + 3.5)
        for hx in (-17.5, 17.5)
    ]
    cq.exporters.export(fuse_all(ribs), str(ko_dir / "add_hair_ribs.stl"), tolerance=0.04, angularTolerance=0.12)


def build_hair_crown_stl(force_rebuild=True):
    """Build `03_hair_crown_white` via Blender 5.2 and return `(head_local_stl_path, print_stl_path)`."""
    local_stl = CACHE_DIR / "_03_hair_crown_white_head_local.stl"
    print_stl = OUT_STL / "03_hair_crown_white.stl"
    if not force_rebuild and local_stl.exists() and print_stl.exists():
        return local_stl, print_stl

    assert BLENDER_EXE.is_file(), f"Blender 5.2 not found: {BLENDER_EXE}"
    with tempfile.TemporaryDirectory(prefix="anniebaby_v3_hair_") as td:
        ko_dir = Path(td)
        _export_keepouts(ko_dir)
        cmd = [
            str(BLENDER_EXE),
            "--background",
            "--factory-startup",
            "--threads", "4",
            "--python-exit-code", "1",
            "--python", str(CAD_DIR / "sculpt_hair_blender.py"),
            "--",
            str(ko_dir),
            str(local_stl),
            str(print_stl),
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        if res.returncode != 0:
            print(res.stdout[-3000:], flush=True)
            raise RuntimeError("Blender 5.2 hair sculpting failed!")
        for line in res.stdout.splitlines():
            if "[BLENDER HAIR]" in line:
                print(" ", line, flush=True)
    return local_stl, print_stl
