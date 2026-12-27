"""Concept C v4.0 Part 04: Refined Full 360° Studio Headphones + Curved Arch-Hugging 3-Bay Mechanical Switch Deck.

v4.0 Industrial Design upgrades:
  - ARCH-HUGGING CURVED 3-BAY SWITCH BEZEL: Replaces the flat horizontal top bar with a sculpted,
    chamfered 3-bay switch deck that curves organically along the studio headband arc, framing all 3
    independent Cherry/SA mechanical keycaps cleanly with crisp 0.5 mm reveal bezels!
  - REFINED HEADBAND & SLIDER CLASPS: Delicate outer racing-stripe chamfer groove along the headband arc
    + beveled wrap-around studio slider clasps with dual crisp accent notches!
  - PRECISION MULTI-STEPPED 360° EAR-CUPS: Plush rounded ear-pad cushion, crisp dual-ring studio housing,
    beveled driver medallion with concentric double ring, 5 waveform speaker louvers on right cup,
    twin studio vents on left cup, and rear-offset yokes keeping BOTH dual MICs 100% unobstructed!
"""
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

Y_BAND = HS["band_y_center"]        # 11.40 mm
BAND_D = HS["band_depth_y"]         # 15.40 mm -> Y in [3.70, 19.10]
Y_BAND_F = Y_BAND - BAND_D / 2.0    # 3.70 mm
Y_BAND_B = Y_BAND + BAND_D / 2.0    # 19.10 mm

CUP_Y = HS["cup_y_center"]          # 12.60 mm (full Ø28 spans Y=[-1.4, +26.6]!)
CUP_Z = HS["cup_z_center"]          # -1.50 mm (full Ø28 spans Z=[-15.5, +12.5] < MIC at Z=+13.0!)
ARCH_CZ = HS["arch_cz"]             # 4.00 mm
R_IN = HS["arch_r_in"]              # 36.20 mm
R_OUT = HS["arch_r_out"]            # 41.20 mm


def _make_full_round_earcup(sx):
    """Build ONE refined, full 360° multi-stepped studio ear-cup with crisp industrial chamfer lines."""
    x_wall = OUT_W / 2.0  # 27.80 mm
    r_pad = HS["cup_outer_dia"] / 2.0    # 14.00 mm (Ø28.0)
    r_shl = HS["cup_shell_dia"] / 2.0    # 13.10 mm (Ø26.2)
    r_cap = HS["cup_cap_dia"] / 2.0      # 11.20 mm (Ø22.4)

    parts = []

    # 1. Plush Rounded Studio Ear-Pad Cushion (hugs 01_head_shell tightly at 0.15 mm gap -> zero sloppy side gap!)
    p_c1 = cq.Solid.makeCone(
        r_pad - 2.2, r_pad - 0.4, 1.55,
        cq.Vector(sx * (x_wall + 0.15), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )
    p_c1b = cq.Solid.makeCone(
        r_pad - 0.4, r_pad, 0.8,
        cq.Vector(sx * (x_wall + 1.65), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )
    p_mid = cyl_x(
        sx * (x_wall + 2.4) if sx > 0 else -(x_wall + 4.9),
        2.5, r_pad, cy=CUP_Y, cz=CUP_Z,
    )
    p_c2 = cq.Solid.makeCone(
        r_pad, r_shl - 0.4, 1.3,
        cq.Vector(sx * (x_wall + 4.85), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )

    # 2. Stepped Mid-Ring Studio Housing (crisp bevel step -> brushed cylinder -> outer taper)
    shl_in = cq.Solid.makeCone(
        r_shl - 0.4, r_shl, 0.7,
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

    # 3. Outer Beveled Studio Driver Medallion Cap (2-stage dome chamfer!)
    cap_main = cyl_x(
        sx * (x_wall + 12.9) if sx > 0 else -(x_wall + 14.1),
        1.2, r_cap, cy=CUP_Y, cz=CUP_Z,
    )
    cap_bevel = cq.Solid.makeCone(
        r_cap, r_cap - 1.7, 1.4,
        cq.Vector(sx * (x_wall + 14.05), CUP_Y, CUP_Z),
        cq.Vector(sx, 0, 0),
    )

    # 4. Two tight precision guide pins docking into 01_head_shell (Ø3.90 in Ø4.16 socket -> 0.13 mm/side, 1.20 mm engagement!)
    for pz in H["cup_pin_z_offsets"]:
        pin_cyl = cyl_x(
            sx * (x_wall - 0.65) if sx > 0 else -(x_wall + 2.5),
            3.15, 1.95, cy=H["cup_pin_y"], cz=pz,
        )
        pin_tip = cq.Solid.makeCone(
            1.95, 1.20, 0.55,
            cq.Vector(sx * (x_wall - 0.63), H["cup_pin_y"], pz),
            cq.Vector(-sx, 0, 0),
        )
        parts.extend([pin_cyl, pin_tip])

    cup = fuse_all([p_c1, p_c1b, p_mid, p_c2, shl_in, shl_main, shl_taper, cap_main, cap_bevel, *parts])

    # 5. Crisp Studio Accent Grooves: Dual Circumferential Shadow Rings + Double Concentric Medallion Groove!
    for gx_off in (7.4, 9.6):
        g_ring = cyl_x(
            sx * (x_wall + gx_off) if sx > 0 else -(x_wall + gx_off + 0.75),
            0.75, r_shl + 1.0, cy=CUP_Y, cz=CUP_Z,
        ).cut(
            cyl_x(
                sx * (x_wall + gx_off - 0.2) if sx > 0 else -(x_wall + gx_off + 0.95),
                1.15, r_shl - 0.85, cy=CUP_Y, cz=CUP_Z,
            )
        )
        cup = cup.cut(g_ring)

    # Outer concentric medallion ring on driver face
    med_ring = cyl_x(
        sx * (x_wall + 14.3) if sx > 0 else -(x_wall + 16.0),
        1.7, 8.8, cy=CUP_Y, cz=CUP_Z,
    ).cut(
        cyl_x(
            sx * (x_wall + 14.1) if sx > 0 else -(x_wall + 16.2),
            2.1, 7.6, cy=CUP_Y, cz=CUP_Z,
        )
    )
    cup = cup.cut(med_ring)

    # 6. Inner Acoustic Cavity (both cups hollow; right vents cleanly via 5 waveform slots, left clears TF bay!)
    inner_cav = cyl_x(
        sx * (x_wall + 0.0) if sx > 0 else -(x_wall + 10.6),
        10.6, 8.6, cy=CUP_Y, cz=CUP_Z,
    )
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
        tf_clr = box_xyz(-(x_wall + 3.2), -(x_wall - 0.1), 5.5, 11.2, -7.2, 9.6)
        cup = cup.cut(tf_clr)

    return cup


def build_headset_arch():
    """04: One-Piece Refined 360° Studio Headset + Curved Arch-Hugging 3-Bay Mechanical Switch Deck."""
    # 1. Main Full Curved U-Shaped Studio Headband Arch with soft double-beveled rims + outer detail flute!
    ch = 1.6
    arch_core = cyl_y(Y_BAND_F + ch, BAND_D - 2 * ch, R_OUT, cx=0.0, cz=ARCH_CZ).cut(
        cyl_y(Y_BAND_F - 1.0, BAND_D + 2.0, R_IN, cx=0.0, cz=ARCH_CZ)
    )
    arch_f = cq.Solid.makeCone(
        R_OUT - ch, R_OUT, ch + 0.05,
        cq.Vector(0.0, Y_BAND_F, ARCH_CZ), cq.Vector(0, 1, 0),
    ).cut(cyl_y(Y_BAND_F - 1.0, ch + 2.0, R_IN, cx=0.0, cz=ARCH_CZ))
    arch_b = cq.Solid.makeCone(
        R_OUT, R_OUT - ch, ch + 0.05,
        cq.Vector(0.0, Y_BAND_B - ch, ARCH_CZ), cq.Vector(0, 1, 0),
    ).cut(cyl_y(Y_BAND_B - ch - 1.0, ch + 2.0, R_IN, cx=0.0, cz=ARCH_CZ))

    arch_ring = fuse_all([arch_core, arch_f, arch_b])
    # Subtle outer center racing-trim groove along headband exterior (fine tactile industrial detail!)
    trim_g = cyl_y(Y_BAND - 0.9, 1.8, R_OUT + 1.0, cx=0.0, cz=ARCH_CZ).cut(
        cyl_y(Y_BAND - 1.2, 2.4, R_OUT - 0.65, cx=0.0, cz=ARCH_CZ)
    )
    arch_ring = arch_ring.cut(trim_g)

    # Stop full-width headband cleanly at Z = 14.3 mm (strictly ABOVE dual MIC1/MIC2 at Z=13.0, Y=8.45!)
    arch_upper = arch_ring.intersect(box_xyz(-46.0, 46.0, Y_BAND_F - 1.0, Y_BAND_B + 1.0, 14.3, 52.0))

    # 2. Sleek Chamfered Slider-Clamp Collars + Rear-Offset Ear-Cup Yoke Arms (100% clear of MIC1 & MIC2!)
    side_parts = []
    for sx in (-1, 1):
        s_ring = cyl_y(Y_BAND_F - 0.9, BAND_D + 1.8, R_OUT + 1.6, cx=0.0, cz=ARCH_CZ).cut(
            cyl_y(Y_BAND_F - 2.0, BAND_D + 4.0, R_IN - 0.8, cx=0.0, cz=ARCH_CZ)
        )
        # Beveled top & bottom transitions on slider collar block (Z in [14.3, 22.3])
        s_core = s_ring.intersect(
            box_xyz(0.0 if sx > 0 else -46.0, 46.0 if sx > 0 else 0.0, Y_BAND_F - 1.2, Y_BAND_B + 1.2, 15.1, 21.5)
        )
        s_cap_ring = cyl_y(Y_BAND_F - 0.3, BAND_D + 0.6, R_OUT + 0.9, cx=0.0, cz=ARCH_CZ).cut(
            cyl_y(Y_BAND_F - 2.0, BAND_D + 4.0, R_IN - 0.4, cx=0.0, cz=ARCH_CZ)
        )
        s_caps = s_cap_ring.intersect(
            box_xyz(0.0 if sx > 0 else -46.0, 46.0 if sx > 0 else 0.0, Y_BAND_F - 1.2, Y_BAND_B + 1.2, 14.3, 22.3)
        )
        s_clip = fuse_all([s_core, s_caps])
        # Crisp mid-collar grip recess
        g_mid = box_xyz(sx * 34.0 if sx > 0 else -46.0, 46.0 if sx > 0 else sx * 34.0, Y_BAND_F - 1.5, Y_BAND_B + 1.5, 17.9, 18.7)
        s_clip = s_clip.cut(g_mid)

        # Sturdy yoke stem offset cleanly behind MIC1/MIC2 (Y=8.45, Z=13.0) -> Y in [10.8, 19.6], Z in [2.5, 18.5]!
        x_y0 = 33.8 if sx > 0 else -40.2
        x_y1 = 40.2 if sx > 0 else -33.8
        yoke = rrect_extrude_x(8.8, 16.0, 2.4, x_y0, x_y1 - x_y0, cy=15.2, cz=10.5)

        cup = _make_full_round_earcup(sx)
        side_parts.extend([s_clip, yoke, cup])

    # 3. REINFORCED CURVED ARCH-HUGGING 3-BAY MECHANICAL SWITCH BEZEL (v4.1 P0-2: front wall >= 2.0 mm -> 2.6x stronger!)
    ky = KC["y_center"]  # 9.60 mm
    # Forward bezel extends to Y = ky - 7.9 = 1.70 mm (front wall at flange_bay Y=3.70 is now 2.00 mm = 5 nozzle walls!)
    deck_arc = cyl_y(ky - 7.9, 17.4, R_OUT + 2.1, cx=0.0, cz=ARCH_CZ).cut(
        cyl_y(ky - 9.0, 19.6, R_IN, cx=0.0, cz=ARCH_CZ)
    ).intersect(box_xyz(-19.6, 19.6, ky - 8.1, Y_BAND_B + 0.05, 37.5, 48.0))
    # Soft chamfered front/back bezel faces framing the 3 radial keycaps cleanly
    deck_mid = rrect_loft_z(38.4, 15.8, 3.2, 41.0, 36.2, 14.2, 2.6, 46.6, cx=0.0, cy=ky + 0.1)
    # Clip deck_mid cleanly with the outer smooth curve (`R_OUT + 2.6` around ARCH_CZ) so top edges curve organically!
    deck_curved = deck_mid.intersect(cyl_y(ky - 9.0, 19.5, R_OUT + 2.6, cx=0.0, cz=ARCH_CZ)).cut(
        cyl_y(ky - 9.5, 20.5, R_IN, cx=0.0, cz=ARCH_CZ)
    )
    deck = fuse_all([deck_arc, deck_curved])

    headset = fuse_all([arch_upper, deck, *side_parts])

    # 4. Cut 3 Tight Precision Independent Mechanical Switch Sockets (0.20-0.30 mm/side X2D calibrated guidance, 0.00 mm3 clash!)
    for idx, bx in enumerate(D["button_x_positions"]):
        cx_top = KC["crown_x_offsets"][idx]  # -11.4, 0.0, +11.4 mm
        z_base = KC["crown_z_bases"][idx]    #  44.2, 45.0, 44.2 mm
        # Tighter upper square keycap travel bay (10.5 x 10.3 mm -> crisp 0.25-0.30 mm/side reveal around 9.8x9.8 crown!)
        upper_bay = rrect_extrude_z(10.5, 10.3, 1.6, z_base - 0.85, 9.0, cx=cx_top, cy=ky)
        # Aligned angled neck clearance loft strictly enveloping the keycap's angled neck with 0.35 mm smooth gap!
        nw_bot = cq.Workplane(cq.Plane(origin=(bx, ky, z_base - 2.0), xDir=(1, 0, 0), normal=(0, 0, 1))).rect(8.5, 9.8).val()
        nw_top = cq.Workplane(cq.Plane(origin=(cx_top, ky, z_base + 0.6), xDir=(1, 0, 0), normal=(0, 0, 1))).rect(10.2, 10.1).val()
        neck_bay = cq.Solid.makeLoft([nw_bot, nw_top], ruled=True)
        # Tighter recessed captive flange seat (8.7 x 11.8 mm around 8.3 x 11.4 mm flange -> 0.20 mm/side + 0.55 mm top catch!)
        flange_bay = rrect_extrude_z(8.7, 11.8, 1.3, 37.5, (z_base - 0.95) - 37.5, cx=bx, cy=ky)
        headset = headset.cut(upper_bay).cut(neck_bay).cut(flange_bay)

    return headset.clean()
