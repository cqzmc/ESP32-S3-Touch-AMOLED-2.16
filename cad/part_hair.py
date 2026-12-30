"""Export clearance volumes in head coordinates for the detachable full-back Pop-Mart sculpted hair wig."""
import os
import subprocess
import tempfile
from pathlib import Path
import cadquery as cq
from common import (
    PARAMS,
    rrect_extrude_y,
    rrect_loft_y,
    box_xyz,
    cyl_x,
    cyl_y,
    fuse_all,
)
from part_head import Y_FRONT, Y_SHELL_BACK, Y_COVER_OUTER, OUT_W, OUT_H, OUT_R

ROOT = Path(__file__).resolve().parents[1]
CAD_DIR = ROOT / "cad"
CACHE_DIR = ROOT / "output" / ".cache"
OUT_STL = CACHE_DIR / "stl"
OUT_STL.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

BLENDER_EXE = Path(os.environ.get("BLENDER_EXE", r"D:\Program Files\Blender Foundation\Blender 5.2\blender.exe"))

D = PARAMS["device"]
H = PARAMS["head"]
HS = PARAMS["headset"]
KC = PARAMS["keycaps"]


def _u_extrude_y(wx, z_bot, z_top, r_top, y0, length):
    """Extrude a rounded-top, straight-bottom U-profile along +Y (clean single solid for downward slide-on clearance!)."""
    hw = wx / 2.0
    r = min(r_top, hw - 0.1, (z_top - z_bot) / 2.0)
    # Right-hand rule: normal=(0,1,0) x xDir=(-1,0,0) -> yDir=(0,0,+1) (+Z UP!)
    p = cq.Plane(origin=(0.0, y0, 0.0), xDir=(-1, 0, 0), normal=(0, 1, 0))
    return (
        cq.Workplane(p)
        .moveTo(-hw, z_bot)
        .lineTo(hw, z_bot)
        .lineTo(hw, z_top - r)
        .threePointArc((hw - r * 0.2928932, z_top - r * 0.2928932), (hw - r, z_top))
        .lineTo(-hw + r, z_top)
        .threePointArc((-hw + r * 0.2928932, z_top - r * 0.2928932), (-hw, z_top - r))
        .close()
        .extrude(length)
        .val()
    )


def _export_keepouts(ko_dir: Path):
    """Export exact CadQuery mechanical keepout meshes (head-local coords) for Blender MANIFOLD boolean subtraction."""
    # 1. Snug Bambu X2D calibrated head_shell + 02_rear_cover outer envelope (0.16 mm front/sides/top, 0.20 mm rear!).
    #    - Hair inner walls hug BOTH the front visor face (Y = -2.36 mm -> built-in hidden front-embrace lip!)
    #      AND the side walls (|X| = 27.96 mm) AND the rear cover (Y = 29.00 mm), eliminating ALL front/side/rear air gaps!
    #    - Downward U-extrusions stop strictly at Y >= -2.36 mm so front bangs & cheek-embrace lips in front of Y = -2.36
    #      frame the dark bezel closely while still sliding straight down smoothly from above!
    clr = 0.16
    clr_rear = 0.20
    ch_f = 2.0
    hs_front = rrect_loft_y(
        OUT_W - 2 * ch_f + 2 * clr, OUT_H - 2 * ch_f + 2 * clr, OUT_R - ch_f * 0.7 + clr, Y_FRONT - clr,
        OUT_W + 2 * clr, OUT_H + 2 * clr, OUT_R + clr, Y_FRONT + ch_f,
    )
    hs_main_u = _u_extrude_y(
        OUT_W + 2 * clr, -36.0, OUT_H / 2.0 + clr, OUT_R + clr,
        Y_FRONT + ch_f - 0.1, (Y_SHELL_BACK + clr_rear) - (Y_FRONT + ch_f - 0.1),
    )
    # Front bevel downward slide-on clearance (kept behind Y_FRONT - clr = -2.36 so front embrace lip stays snug!)
    hs_front_slide = _u_extrude_y(
        OUT_W + 2 * clr, -36.0, 2.0, 1.0,
        Y_FRONT - clr + 0.05, ch_f + 0.5,
    )
    # Unified snug 02_rear_cover envelope (50.56 + 0.40 = 50.96 mm wide, R7.28 top corners, Y up to 29.00 mm!)
    rc_w = 50.56 + 2 * clr_rear
    rc_r = 7.08 + clr_rear
    hs_rear_u = _u_extrude_y(
        rc_w, -36.0, rc_w / 2.0, rc_r,
        Y_SHELL_BACK - 3.0, (Y_COVER_OUTER + clr_rear) - (Y_SHELL_BACK - 3.0),
    )
    ko_head = fuse_all([hs_front, hs_main_u, hs_front_slide, hs_rear_u])
    cq.exporters.export(ko_head, str(ko_dir / "ko_01_head_shell.stl"), tolerance=0.04, angularTolerance=0.12)

    # 2. Tight Front AMOLED Active-VA Sightline Safety Keepout (39.6 x 39.6 mm, R0.8 -> strictly protects 38.99 mm active VA
    #    even at sharp corners WITHOUT slicing an ugly flat horizontal shelf across the forehead bezel or bangs!)
    ko_va = rrect_extrude_y(39.6, 39.6, 0.8, Y_FRONT - 25.0, 27.0, cx=0.0, cz=0.0)
    cq.exporters.export(ko_va, str(ko_dir / "ko_02_screen_va.stl"), tolerance=0.04, angularTolerance=0.12)

    # 4. GENEROUS REAL-PRINT CALIBRATED HEADSET & SWITCH-DECK CLEARANCE (fixes headset failing to press fully down!):
    #    - Radial clearance under headband arch widened from 0.55 mm -> 1.25 mm (R_IN - 1.25 = 35.35 mm)
    #    - Front/rear band margins widened to 1.25 mm (Y in [6.15, 24.25])
    #    - Switch deck clearance widened to X in [-21.0, +21.0], Y in [0.20, 24.25], Z >= 35.20 mm so the blue
    #      headset & keycap deck drop straight down effortlessly with zero forehead pinch or keycap binding!
    y_bed = HS.get("cup_rear_flat_y", 23.0)
    y_b = HS["band_y_center"]        # 15.20 mm
    b_d = HS["band_depth_y"]         # 15.60 mm -> Y in [7.40, 23.00]
    y_bf = y_b - b_d / 2.0           #  7.40 mm
    arch_ko = cyl_y(y_bf - 1.25, (y_bed + 1.25) - (y_bf - 1.25), HS["arch_r_out"] + 8.0, cx=0.0, cz=HS["arch_cz"]).cut(
        cyl_y(y_bf - 2.25, (y_bed + 2.25) - (y_bf - 2.25), HS["arch_r_in"] - 1.25, cx=0.0, cz=HS["arch_cz"])
    ).intersect(box_xyz(-55.0, 55.0, y_bf - 1.5, y_bed + 1.5, 9.0, 56.0))

    # Slider collars extend to Y_BAND_F - 0.75 on front and flat Y_BED on back; give generous >=1.2 mm clearance!
    collar = cyl_y(y_bf - 1.95, (y_bed + 1.25) - (y_bf - 1.95), HS["arch_r_out"] + 7.0, cz=HS["arch_cz"]).cut(
        cyl_y(y_bf - 2.95, (y_bed + 2.25) - (y_bf - 2.95), HS["arch_r_in"] - 1.85, cz=HS["arch_cz"])
    ).intersect(box_xyz(-48.0, 48.0, 3.0, y_bed + 1.5, 13.4, 23.4))

    cup_parts = [arch_ko, collar]
    cup_y, cup_z = HS["cup_y_center"], HS["cup_z_center"]
    # Pad-conformal ear-cup keepout (>=0.65 mm radial clearance everywhere, following the real ear-pad taper from
    # R12.6 at |X|=27.95 to R14.0 at |X|=30.2..32.7 and R13.1 shell outside) -> frees ~1.7 mm of cheek room right
    # beside the dark visor wall so side hair hugs the outer bezel naturally instead of bulging in front of the screen!
    x_wall = OUT_W / 2.0  # 27.80 mm
    cup_r_pad = HS["cup_outer_dia"] / 2.0 + 0.65   # 14.65 mm
    cup_r_shl = HS["cup_shell_dia"] / 2.0 + 0.70   # 13.80 mm
    cup_trim = box_xyz(-52.0, 52.0, -10.0, y_bed + 1.10, -24.0, 20.0)
    for sx in (-1, 1):
        # Conical inner ear-pad entry (|X| = 27.60..30.15, R = 13.15 -> 14.65)
        c_entry = cq.Solid.makeCone(
            13.15, cup_r_pad, 2.55,
            cq.Vector(sx * (x_wall - 0.20), cup_y, cup_z),
            cq.Vector(sx, 0, 0),
        )
        # Main ear-pad cushion band (|X| = 30.10..33.65, R = 14.65)
        c_pad = cyl_x(
            sx * (x_wall + 2.30) if sx > 0 else -(x_wall + 5.85),
            3.55, cup_r_pad, cy=cup_y, cz=cup_z,
        )
        # Taper into studio driver shell (|X| = 33.60..34.45, R = 14.65 -> 13.80)
        c_step = cq.Solid.makeCone(
            cup_r_pad, cup_r_shl, 0.85,
            cq.Vector(sx * (x_wall + 5.80), cup_y, cup_z),
            cq.Vector(sx, 0, 0),
        )
        # Outer studio housing & driver cap (|X| = 34.40..50.0, R = 13.80)
        c_outer = cyl_x(
            sx * (x_wall + 6.60) if sx > 0 else -50.0,
            50.0 - (x_wall + 6.60), cup_r_shl, cy=cup_y, cz=cup_z,
        )
        # Ear-cup pocket trimmed cleanly at Y <= y_bed + 1.10 so rear hair wraps tightly behind flat-backed ear-cup!
        c_ko = fuse_all([c_entry, c_pad, c_step, c_outer]).intersect(cup_trim)
        # Rear-offset yoke + upper-pin backing foot clearance (strictly BEHIND MIC Y=8.45!)
        y_ko = box_xyz(
            sx * 31.5 if sx > 0 else -50.0,
            50.0 if sx > 0 else sx * 31.5,
            10.0, y_bed + 1.15,
            2.0, 24.5,
        )
        pin_foot_ko = box_xyz(
            sx * 25.5 if sx > 0 else -38.0,
            38.0 if sx > 0 else sx * 25.5,
            15.2, y_bed + 1.15,
            6.2, 13.5,
        )
        # Hidden vertical slip-relief channel in pin track (Y in [15.0, y_bed+1.10], Z in [8.0, 36.0]) -> effortless headset mount!
        pin_track = box_xyz(
            sx * 28.3 if sx > 0 else -50.0,
            50.0 if sx > 0 else sx * 28.3,
            15.0, y_bed + 1.10,
            8.0, 36.0,
        )
        cup_parts.extend([c_ko, y_ko, pin_foot_ko, pin_track])

    # Generous 3-bay switch deck + front-bezel approach corridor (Y in [0.2, 24.25], Z >= 35.2, X in [-21.0, +21.0])
    # Actual switch deck front face is at Y = +1.70 mm -> Y >= -0.80 keeps 2.50 mm front drop-in clearance while
    # letting the front cloud-dome bangs rise smoothly to Z ~ 40 mm in front of the deck (hiding keycap stems!).
    deck_ko = box_xyz(-21.0, 21.0, KC["y_center"] - 9.4, y_bed + 1.25, 35.2, 54.0)
    deck_front_approach = box_xyz(-21.5, 21.5, -0.8, KC["y_center"] - 8.5, 36.8, 54.0)
    cup_parts.extend([deck_ko, deck_front_approach])
    cq.exporters.export(fuse_all(cup_parts), str(ko_dir / "ko_04_headset_cups.stl"), tolerance=0.04, angularTolerance=0.12)

    # 5. Three Independent Mechanical Keycap Plunger Channels (X=-10, 0, +10, Y=9.60, slightly roomier +-3.3 mm!)
    stems = [
        box_xyz(bx - 3.3, bx + 3.3, KC["y_center"] - 3.3, KC["y_center"] + 3.3, 22.0, 48.0)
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
    ko_bot = box_xyz(-45.0, 45.0, -35.0, 45.0, -45.0, -24.0)
    cq.exporters.export(ko_bot, str(ko_dir / "ko_07_bottom_clear.stl"), tolerance=0.04, angularTolerance=0.12)

    # 8. Hidden Top Locating Ribs (3.76 mm wide inside 4.00 mm head_shell slots -> 0.12 mm/side rattle-free fit!)
    ribs = [
        box_xyz(hx - 1.88, hx + 1.88, Y_FRONT + 4.2, 21.6, OUT_H / 2.0 - 1.82, OUT_H / 2.0 + 2.4)
        for hx in (-17.5, 17.5)
    ]
    cq.exporters.export(fuse_all(ribs), str(ko_dir / "add_hair_ribs.stl"), tolerance=0.04, angularTolerance=0.12)

    # Coarse-tessellated relief for the ~5k-tri STEP proxy (exact shell + headset + VA + stem clearance, fast OCCT sewing!).
    proxy_relief = fuse_all([ko_head, ko_va, fuse_all(cup_parts), fuse_all(stems), fuse_all(mics), ko_bot])
    for hx in (-17.5, 17.5):
        proxy_relief = proxy_relief.cut(box_xyz(hx - 1.85, hx + 1.85, 1.46, 21.55, 26.05, 32.0))
    cq.exporters.export(proxy_relief, str(ko_dir / "proxy_cavity.stl"), tolerance=0.16, angularTolerance=0.28)


def build_hair_crown_stl(force_rebuild=True):
    """Build `03_hair_crown_white` via Blender 5.2 and return `(head_local_stl_path, print_stl_path)`."""
    local_stl = CACHE_DIR / "_03_hair_crown_white_head_local.stl"
    print_stl = OUT_STL / "03_hair_crown_white.stl"
    if not force_rebuild and local_stl.exists() and print_stl.exists():
        return local_stl, print_stl

    assert BLENDER_EXE.is_file(), f"Blender 5.2 not found: {BLENDER_EXE}"
    tilt_x_deg = float(PARAMS.get("hair", {}).get("print_tilt_x_deg", 0.0))
    with tempfile.TemporaryDirectory(prefix="anniebaby_v44_hair_") as td:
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
            str(tilt_x_deg),
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        if res.returncode != 0:
            print(res.stdout[-3000:], flush=True)
            raise RuntimeError("Blender 5.2 hair sculpting failed!")
        for line in res.stdout.splitlines():
            if "[BLENDER HAIR]" in line:
                print(" ", line, flush=True)
    return local_stl, print_stl
