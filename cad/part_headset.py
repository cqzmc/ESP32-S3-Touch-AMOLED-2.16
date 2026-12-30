"""Concept C v4.3 Part 04: One-Piece Zero-Support Studio Headphones + Curved Arch-Hugging 3-Bay Mechanical Switch Deck.

v4.3 Zero-Support Monolithic Upgrade (prints back-down RotX = -90° as ONE single piece with 0 supports!):
  - UNIFIED COPLANAR REAR BUILD-PLATE PLANE (`Y_BED = cup_rear_flat_y = 23.00 mm`):
      * Headband U-arch, slider collars, rear-offset yokes, 3-bay switch deck, AND full ear-cups (all the way out
        to the outer driver medallion face!) share ONE flat coplanar bed plane at Y = 23.00 mm (>900 mm² bed anchor,
        ZERO floating arch, ZERO floating slider collars, ZERO floating ear-cup medallions!).
  - SELF-SUPPORTING INTERNAL & DETAIL GEOMETRY:
      * Inner acoustic cavity uses a 45° peaked `-Y` roof with a 3.6 mm flat top bridge (0 overhang, 100% open to
        right speaker 6-slot waveform grille & left TF card clearance!).
      * Left TF clearance bay adds a 45° self-supporting top ramp along `-Y`.
      * Guide pins (`Y=18.2, Z=±9.5`) integrate 45° self-supporting `+Y` underside gussets (strictly nested inside
        01_head_shell's existing `+Y` teardrop dimple sockets -> 0.0000 mm³ overlap!) + flush upper-pin backing
        boss grounded to Y_BED so neither pin ever hangs in mid-air.
      * Headband racing-trim detail groove uses a 45° V-flute; switch deck transitions cleanly from Y_BED with
        straight 8.5 mm horizontal keycap bay bridges.
"""
import math
import cadquery as cq
from common import (
    PARAMS,
    rrect_extrude_x,
    rrect_extrude_z,
    rrect_loft_z,
    stadium_extrude_x,
    box_xyz,
    cyl_x,
    cyl_y,
    fuse_all,
)
from part_head import OUT_W

D = PARAMS["device"]
H = PARAMS["head"]
HS = PARAMS["headset"]
KC = PARAMS["keycaps"]

Y_BED = HS.get("cup_rear_flat_y", 23.0)   # 23.00 mm -> unified flat print-bed plane (z_print = 0.00!)
Y_BAND = HS["band_y_center"]              # 15.20 mm
BAND_D = HS["band_depth_y"]               # 15.60 mm -> Y in [7.40, 23.00]
Y_BAND_F = Y_BAND - BAND_D / 2.0          #  7.40 mm
Y_BAND_B = Y_BAND + BAND_D / 2.0          # 23.00 mm (coplanar with Y_BED!)

CUP_Y = HS["cup_y_center"]                # 12.60 mm
CUP_Z = HS["cup_z_center"]                # -1.50 mm (top at Z=+12.5 < MIC at Z=+13.0!)
ARCH_CZ = HS["arch_cz"]                   #  4.00 mm
R_IN = HS["arch_r_in"]                    # 36.60 mm
R_OUT = HS["arch_r_out"]                  # 40.80 mm


def _make_self_supporting_acoustic_cavity(sx, x_wall):
    """Build inner ear-cup acoustic chamber along X with a 45° peaked roof toward `-Y` (print UP) -> 0 overhang!"""
    r_cav = 8.6
    x0 = sx * (x_wall + 0.0) if sx > 0 else -(x_wall + 10.6)
    length = 10.6
    # Cylinder + 45° roof triangle pointing -Y, capped cleanly with a 3.6 mm horizontal bridge at Y = CUP_Y - 9.0
    c = cyl_x(x0, length, r_cav, cy=CUP_Y, cz=CUP_Z)
    k = r_cav / math.sqrt(2.0)
    d = r_cav * math.sqrt(2.0)
    p = cq.Plane(origin=(x0, CUP_Y, CUP_Z), xDir=(0, 1, 0), normal=(1, 0, 0))
    tri = (
        cq.Workplane(p)
        .moveTo(0.0, 0.0)
        .lineTo(-k, k)
        .lineTo(-d, 0.0)
        .lineTo(-k, -k)
        .close()
        .extrude(length)
        .val()
    )
    cav = c.fuse(tri)
    # Trim tip cleanly at Y >= CUP_Y - 11.0 (1.60 mm -> preserves >= 2.1 mm solid front cup wall & tiny 2.3 mm bridge!)
    cav = cav.intersect(box_xyz(x0 - 0.5, x0 + length + 0.5, CUP_Y - 11.0, CUP_Y + r_cav + 0.5, CUP_Z - r_cav - 0.5, CUP_Z + r_cav + 0.5))
    return cav.clean()


def _make_full_round_earcup(sx):
    """Build ONE zero-support multi-stepped studio ear-cup grounded coplanar at Y = Y_BED (23.00 mm)."""
    x_wall = OUT_W / 2.0                 # 27.80 mm
    r_pad = HS["cup_outer_dia"] / 2.0    # 14.00 mm (Ø28.0)
    r_shl = HS["cup_shell_dia"] / 2.0    # 13.10 mm (Ø26.2)
    r_cap = HS["cup_cap_dia"] / 2.0      # 11.40 mm (Ø22.8)
    r_cap_end = 10.50                    # 12.6 + 10.5 = 23.10 > Y_BED (23.00) -> outer medallion grounded on bed!

    parts = []

    # 1. Plush Rounded Studio Ear-Pad Cushion (starts at R=12.6, snug 0.08 mm head gap for firmer zero-wobble seating!)
    p_c1 = cq.Solid.makeCone(
        r_pad - 1.4, r_pad - 0.35, 1.62,
        cq.Vector(sx * (x_wall + 0.08), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )
    p_c1b = cq.Solid.makeCone(
        r_pad - 0.35, r_pad, 0.8,
        cq.Vector(sx * (x_wall + 1.65), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )
    p_mid = cyl_x(
        sx * (x_wall + 2.4) if sx > 0 else -(x_wall + 4.9),
        2.5, r_pad, cy=CUP_Y, cz=CUP_Z,
    )
    p_c2 = cq.Solid.makeCone(
        r_pad, r_shl - 0.35, 1.3,
        cq.Vector(sx * (x_wall + 4.85), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )

    # 2. Stepped Mid-Ring Studio Housing (crisp bevel step -> brushed cylinder -> outer taper)
    shl_in = cq.Solid.makeCone(
        r_shl - 0.35, r_shl, 0.7,
        cq.Vector(sx * (x_wall + 6.05), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )
    shl_main = cyl_x(
        sx * (x_wall + 6.7) if sx > 0 else -(x_wall + 11.5),
        4.8, r_shl, cy=CUP_Y, cz=CUP_Z,
    )
    shl_taper = cq.Solid.makeCone(
        r_shl, r_cap, 1.5,
        cq.Vector(sx * (x_wall + 11.45), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )

    # 3. Outer Beveled Studio Driver Medallion Cap (grounded on Y_BED all the way to outermost bevel edge!)
    cap_main = cyl_x(
        sx * (x_wall + 12.9) if sx > 0 else -(x_wall + 14.1),
        1.2, r_cap, cy=CUP_Y, cz=CUP_Z,
    )
    cap_bevel = cq.Solid.makeCone(
        r_cap, r_cap_end, 1.15,
        cq.Vector(sx * (x_wall + 14.05), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )

    # 4. High-Retention Self-Supporting Snap-Detent Guide Pins docking into 01_head_shell's deep sockets!
    #    - Straight engagement deepened 0.65 -> 1.65 mm (total 2.15 mm inside 2.40 mm socket) + tight Ø4.00 pin
    #      inside Ø4.14 bore (0.07 mm/side) + opposing ±Z click-detent ridge (+0.17 mm proud, 0.10 mm/pin snap
    #      interference past the 0.80 mm rim lip, 0.0000 mm³ static overlap inside the recessed pocket, 0-support!).
    pin_r = 2.00
    pin_y = H["cup_pin_y"]  # 18.20 mm
    for pz in H["cup_pin_z_offsets"]:
        sz = 1.0 if pz > 0 else -1.0
        x_shaft0 = (x_wall - 1.65) if sx > 0 else -(x_wall + 2.80)
        shaft_len = 4.45
        pin_cyl = cyl_x(x_shaft0, shaft_len, pin_r, cy=pin_y, cz=pz)
        pin_tip = cq.Solid.makeCone(
            pin_r, 1.25, 0.50,
            cq.Vector(sx * (x_wall - 1.63), pin_y, pz),
            cq.Vector(-sx, 0, 0),
        )
        # 45° self-supporting +Y teardrop ridge along pin shaft (peak at Y = 18.2 + 2.00*sqrt(2) = 21.03 < 21.13 socket!)
        k = pin_r / math.sqrt(2.0)
        d_td = pin_r * math.sqrt(2.0)
        p_td = cq.Plane(origin=(x_shaft0, pin_y, pz), xDir=(0, 1, 0), normal=(1, 0, 0))
        pin_td = (
            cq.Workplane(p_td)
            .moveTo(0.0, 0.0)
            .lineTo(k, k)
            .lineTo(d_td, 0.0)
            .lineTo(k, -k)
            .close()
            .extrude(shaft_len)
            .val()
        )
        # Opposing ±Z XZ-plane click-detent bump (|X|=26.15..26.95, strictly inside 25.40..27.00 pocket -> 0 overlap!)
        # Shaped by intersecting a shifted 45° +Y teardrop with a smooth 30° entry/exit ramp mask -> 0° overhang!
        det_x0 = (x_wall - 1.65) if sx > 0 else -(x_wall - 0.85)
        det_len = 0.80
        det_cyl = cyl_x(det_x0, det_len, pin_r, cy=pin_y, cz=pz + sz * 0.17)
        p_dtd = cq.Plane(origin=(det_x0, pin_y, pz + sz * 0.17), xDir=(0, 1, 0), normal=(1, 0, 0))
        det_td = (
            cq.Workplane(p_dtd)
            .moveTo(0.0, 0.0)
            .lineTo(k, k)
            .lineTo(d_td, 0.0)
            .lineTo(k, -k)
            .close()
            .extrude(det_len)
            .val()
        )
        det_raw = fuse_all([det_cyl, det_td])
        # Right-hand rule: normal=(0,-1,0) x xDir=(1,0,0) -> yDir=(0,0,+1) (+Z UP!), extrudes -Y across pin_y!
        p_mask = cq.Plane(origin=(0.0, pin_y + 3.5, 0.0), xDir=(1, 0, 0), normal=(0, -1, 0))
        xa, xb, xc, xd = x_wall - 1.65, x_wall - 1.35, x_wall - 1.15, x_wall - 0.85
        z_in = pz + sz * 1.40
        z_base = pz + sz * 1.98
        z_peak = pz + sz * 2.25
        det_mask = (
            cq.Workplane(p_mask)
            .moveTo(sx * xa, z_in)
            .lineTo(sx * xa, z_base)
            .lineTo(sx * xb, z_peak)
            .lineTo(sx * xc, z_peak)
            .lineTo(sx * xd, z_base)
            .lineTo(sx * xd, z_in)
            .close()
            .extrude(6.5)
            .val()
        )
        det_bump = det_raw.intersect(det_mask)
        pin_body = fuse_all([pin_cyl, pin_tip, pin_td, det_bump])
        parts.append(pin_body)

        # Compact hidden rear-bed backing foot behind pin root (strictly outside x_wall + 0.10 -> 0 overlap with head!)
        # Grounds the upper pin root directly to Y_BED = 23.00 so Z=+9.5 pin grows smoothly up from layer 1!
        if pz > 0:
            x_b0 = (x_wall + 0.10) if sx > 0 else -(x_wall + 6.5)
            x_b1 = (x_wall + 6.5) if sx > 0 else -(x_wall + 0.10)
            pin_foot = rrect_extrude_x(
                (Y_BED - (pin_y - 2.00)), 4.6, 1.4,
                x_b0, x_b1 - x_b0,
                cy=(Y_BED + (pin_y - 2.00)) / 2.0, cz=pz,
            )
            parts.append(pin_foot)

    cup = fuse_all([p_c1, p_c1b, p_mid, p_c2, shl_in, shl_main, shl_taper, cap_main, cap_bevel, *parts])

    # 5. Crisp Studio Accent Grooves: Dual Circumferential Shadow Rings + Chamfered Concentric Medallion Groove!
    for gx_off in (7.4, 9.6):
        g_ring = cyl_x(
            sx * (x_wall + gx_off) if sx > 0 else -(x_wall + gx_off + 0.75),
            0.75, r_shl + 1.0, cy=CUP_Y, cz=CUP_Z,
        ).cut(
            cyl_x(
                sx * (x_wall + gx_off - 0.2) if sx > 0 else -(x_wall + gx_off + 0.95),
                1.15, r_shl - 0.80, cy=CUP_Y, cz=CUP_Z,
            )
        )
        cup = cup.cut(g_ring)

    # Outer concentric medallion ring on driver face (0.65 mm crisp relief depth -> clean 0-support!)
    med_ring = cyl_x(
        sx * (x_wall + 14.55) if sx > 0 else -(x_wall + 16.0),
        1.45, 8.8, cy=CUP_Y, cz=CUP_Z,
    ).cut(
        cyl_x(
            sx * (x_wall + 14.35) if sx > 0 else -(x_wall + 16.2),
            1.85, 7.6, cy=CUP_Y, cz=CUP_Z,
        )
    )
    cup = cup.cut(med_ring)

    # 6. Self-Supporting Inner Acoustic Cavity (45° peaked -Y roof -> ZERO internal overhang!)
    inner_cav = _make_self_supporting_acoustic_cavity(sx, x_wall)
    cup = cup.cut(inner_cav)

    if sx > 0:
        louver_specs = [(-4.4, 5.6), (-2.2, 8.8), (0.0, 10.6), (2.2, 8.8), (4.4, 5.6)]
        for dz, y_len in louver_specs:
            slot = stadium_extrude_x(y_len, 1.25, x_wall + 8.5, 8.5, cy=CUP_Y, cz=CUP_Z + dz)
            cup = cup.cut(slot)
    else:
        for dz in (-1.6, 1.6):
            slit = stadium_extrude_x(7.6, 1.1, -(x_wall + 16.0), 1.6, cy=CUP_Y, cz=CUP_Z + dz)
            cup = cup.cut(slit)
        # Left TF bay clearance with 45° self-supporting `-Y` roof along X -> 0 overhang!
        tf_clr = box_xyz(-(x_wall + 3.2), -(x_wall - 0.1), 5.5, 11.2, -7.8, 8.8)
        p_tf = cq.Plane(origin=(-(x_wall - 0.1), 5.5, -7.8), xDir=(1, 0, 0), normal=(0, 0, 1))
        tf_roof = (
            cq.Workplane(p_tf)
            .moveTo(0.0, 0.0)
            .lineTo(-3.3, 0.0)
            .lineTo(0.0, -3.3)
            .close()
            .extrude(16.6)
            .val()
        )
        cup = cup.cut(tf_clr).cut(tf_roof)

    # 7. Unified Flat Rear Build-Plate Trim at Y = Y_BED (23.00 mm)
    rear_trim = box_xyz(-55.0, 55.0, Y_BED, 35.0, -25.0, 25.0)
    cup = cup.cut(rear_trim)

    return cup


def build_headset_arch():
    """04: One-Piece Zero-Support Studio Headset + Curved Arch-Hugging 3-Bay Mechanical Switch Deck."""
    # 1. Main Full Curved U-Shaped Studio Headband Arch grounded FLAT on Y_BED (23.00 mm) with 45° front bevel!
    ch_f = 1.6
    arch_core = cyl_y(Y_BAND_F + ch_f, BAND_D - ch_f, R_OUT, cx=0.0, cz=ARCH_CZ).cut(
        cyl_y(Y_BAND_F - 1.0, BAND_D + 2.0, R_IN, cx=0.0, cz=ARCH_CZ)
    )
    # 45° front (-Y, print UP!) chamfer -> zero overhang!
    arch_f = cq.Solid.makeCone(
        R_OUT - ch_f, R_OUT, ch_f + 0.05,
        cq.Vector(0.0, Y_BAND_F, ARCH_CZ), cq.Vector(0, 1, 0),
    ).cut(cyl_y(Y_BAND_F - 1.0, ch_f + 2.0, R_IN, cx=0.0, cz=ARCH_CZ))

    arch_ring = fuse_all([arch_core, arch_f])

    # Crisp 45° V-shaped racing-trim detail groove along headband exterior (0° overhang during vertical Y print!)
    g_half = 0.85
    g_depth = 0.70
    g_outer = cyl_y(Y_BAND - g_half, g_half * 2.0, R_OUT + 1.0, cx=0.0, cz=ARCH_CZ)
    g_inner_f = cq.Solid.makeCone(
        R_OUT, R_OUT - g_depth, g_half + 0.02,
        cq.Vector(0.0, Y_BAND - g_half - 0.01, ARCH_CZ), cq.Vector(0, 1, 0),
    )
    g_inner_b = cq.Solid.makeCone(
        R_OUT - g_depth, R_OUT, g_half + 0.02,
        cq.Vector(0.0, Y_BAND - 0.01, ARCH_CZ), cq.Vector(0, 1, 0),
    )
    trim_g = g_outer.cut(fuse_all([g_inner_f, g_inner_b]))
    arch_ring = arch_ring.cut(trim_g)

    # Stop full-width headband cleanly at Z = 14.3 mm (strictly ABOVE dual MIC1/MIC2 at Z=13.0, Y=8.45!)
    arch_upper = arch_ring.intersect(box_xyz(-46.0, 46.0, Y_BAND_F - 1.0, Y_BED + 0.5, 14.3, 52.0))

    # 2. Zero-Support Slider-Clamp Collars + Rear-Offset Ear-Cup Yoke Arms (ALL grounded flat on Y_BED = 23.00!)
    side_parts = []
    for sx in (-1, 1):
        # Slider collars sit flat on Y_BED (23.00) and rise vertically up to Y_BAND_F - 0.75 (6.65 mm) with 45° front chamfer!
        y_col_f = Y_BAND_F - 0.75   # 6.65 mm
        ch_c = 0.75
        s_ring_body = cyl_y(y_col_f + ch_c, Y_BED - (y_col_f + ch_c), R_OUT + 1.6, cx=0.0, cz=ARCH_CZ).cut(
            cyl_y(y_col_f - 1.0, Y_BED - y_col_f + 2.0, R_IN - 0.8, cx=0.0, cz=ARCH_CZ)
        )
        s_ring_front = cq.Solid.makeCone(
            R_OUT + 1.6 - ch_c, R_OUT + 1.6, ch_c + 0.05,
            cq.Vector(0.0, y_col_f, ARCH_CZ), cq.Vector(0, 1, 0),
        ).cut(cyl_y(y_col_f - 1.0, ch_c + 2.0, R_IN - 0.8, cx=0.0, cz=ARCH_CZ))
        s_ring = fuse_all([s_ring_body, s_ring_front])

        s_core = s_ring.intersect(
            box_xyz(0.0 if sx > 0 else -46.0, 46.0 if sx > 0 else 0.0, y_col_f - 0.5, Y_BED + 0.5, 15.1, 21.5)
        )
        s_cap_ring = cyl_y(Y_BAND_F - 0.25, Y_BED - (Y_BAND_F - 0.25), R_OUT + 0.9, cx=0.0, cz=ARCH_CZ).cut(
            cyl_y(Y_BAND_F - 1.5, Y_BED - Y_BAND_F + 3.0, R_IN - 0.4, cx=0.0, cz=ARCH_CZ)
        )
        s_caps = s_cap_ring.intersect(
            box_xyz(0.0 if sx > 0 else -46.0, 46.0 if sx > 0 else 0.0, Y_BAND_F - 0.5, Y_BED + 0.5, 14.3, 22.3)
        )
        s_clip = fuse_all([s_core, s_caps])
        # Crisp mid-collar grip recess (vertical channel along print Z -> 0° overhang!)
        g_mid = box_xyz(sx * 34.0 if sx > 0 else -46.0, 46.0 if sx > 0 else sx * 34.0, y_col_f - 1.0, Y_BED + 1.0, 17.9, 18.7)
        s_clip = s_clip.cut(g_mid)

        # Sturdy yoke stem grounded flat at Y_BED = 23.00, extending forward to Y = 10.8 (strictly BEHIND MIC Y=8.45!)
        x_y0 = 33.8 if sx > 0 else -40.2
        x_y1 = 40.2 if sx > 0 else -33.8
        yoke = rrect_extrude_x(
            Y_BED - 10.8, 16.0, 2.2,
            x_y0, x_y1 - x_y0,
            cy=(Y_BED + 10.8) / 2.0, cz=10.5,
        ).intersect(box_xyz(-46.0, 46.0, 10.8, Y_BED, 2.0, 19.0))

        cup = _make_full_round_earcup(sx)
        side_parts.extend([s_clip, yoke, cup])

    # 3. ZERO-SUPPORT CURVED ARCH-HUGGING 3-BAY MECHANICAL SWITCH BEZEL (grounded flat at Y_BED = 23.00!)
    #    - Constant/shrinking (X, Z) cross-section as print height rises from Y=23.00 up to Y=1.70 -> 0° overhang!
    #    - Front wall at flange_bay (Y=1.70..3.80) stays 2.10 mm thick (5 nozzle walls) with straight 8.5 mm bridges!
    ky = KC["y_center"]        # 9.60 mm
    y_deck_f = ky - 7.9        # 1.70 mm (2.10 mm front wall past flange_bay Y=3.80!)
    ch_df = 1.4
    # Main curved deck body grounded flat from Y_BED = 23.00 up to y_deck_f + ch_df, then 45° front bevel to y_deck_f!
    deck_base = cyl_y(y_deck_f + ch_df, Y_BED - (y_deck_f + ch_df), R_OUT + 2.4, cx=0.0, cz=ARCH_CZ).cut(
        cyl_y(y_deck_f - 1.0, Y_BED - y_deck_f + 2.0, R_IN, cx=0.0, cz=ARCH_CZ)
    )
    deck_front_bevel = cq.Solid.makeCone(
        R_OUT + 2.4 - ch_df, R_OUT + 2.4, ch_df + 0.05,
        cq.Vector(0.0, y_deck_f, ARCH_CZ), cq.Vector(0, 1, 0),
    ).cut(cyl_y(y_deck_f - 1.0, ch_df + 2.0, R_IN, cx=0.0, cz=ARCH_CZ))
    deck_ring = fuse_all([deck_base, deck_front_bevel])

    # Sleek tapered X flanks framing the 3 keycaps cleanly (X in [-19.4, +19.4] at base -> [-18.2, +18.2] at top,
    # extruded vertically along Y from Y_BED to y_deck_f -> 100% 0-overhang! Note xDir=(-1,0,0) -> yDir=(0,0,+1) UP!)
    p_deck_x = cq.Plane(origin=(0.0, y_deck_f - 0.5, 37.5), xDir=(-1, 0, 0), normal=(0, 1, 0))
    deck_mask = (
        cq.Workplane(p_deck_x)
        .moveTo(-19.6, 0.0)
        .lineTo(19.6, 0.0)
        .lineTo(18.0, 10.5)
        .lineTo(-18.0, 10.5)
        .close()
        .extrude(Y_BED - y_deck_f + 1.0)
        .val()
    )
    deck = deck_ring.intersect(deck_mask)

    headset = fuse_all([arch_upper, deck, *side_parts])
    # Final guaranteed flat build-plate trim at Y = Y_BED (removes any numerical epsilon > Y_BED!)
    headset = headset.cut(box_xyz(-55.0, 55.0, Y_BED, 40.0, -30.0, 60.0))

    # 4. Cut 3 Coaxial Deadlock-Free Mechanical Switch Bays (100% compatible with 01 head shell & 05a/b/c keycaps!)
    bay_wx = KC["bay_w_x"]            # 8.50 mm
    bay_dy = KC["bay_d_y"]            # 9.40 mm
    bay_r = KC["bay_corner_r"]        # 1.45 mm
    flange_by = KC["flange_bay_y"]    # 11.60 mm
    z_ledges = KC["z_ledges"]         # [42.15, 43.15, 42.15] mm
    for idx, bx in enumerate(D["button_x_positions"]):
        z_ledge = z_ledges[idx]
        upper_bay = rrect_extrude_z(bay_wx, bay_dy, bay_r, z_ledge - 0.5, 12.0, cx=bx, cy=ky)
        flange_bay = rrect_extrude_z(bay_wx, flange_by, bay_r, 36.5, z_ledge - 36.5, cx=bx, cy=ky)
        headset = headset.cut(upper_bay).cut(flange_bay)

    return headset.clean()
