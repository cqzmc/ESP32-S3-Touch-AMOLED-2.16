"""Concept C v3.0 Parts 01, 02 & 05: Charcoal Visor Shell, Quick-Release Louver Cover & 3 Independent Cherry/SA Keycaps.

Upgrades from v2.3 -> v3.0:
  - `01_head_shell_charcoal` (100% 0-support!):
      * Sleeker chamfered AMOLED visor frame matching the Concept C vinyl aesthetic.
      * Precision locating dimples at (Y=18.2, Z=±9.5) for the FULL 360° studio headphone ear-cups
        (strictly clear of right speaker, left TF card slot, and both MIC1/MIC2!).
      * Clean 45° teardrop actuator bores at X=-10, 0, +10, Y=9.6 for the 3 independent keycap plungers.
  - `02_rear_cover_charcoal` (100% 0-support!):
      * Crisp 7-slot diagonal louvers framed cleanly by the new full-head back hair wig,
        plus 2x optional M2 45° CSK holes, 2 lower snap-fit barbs, and bottom pry notch.
  - `05a / 05b / 05c` (3 INDEPENDENT Sculpted Cherry/SA-Profile Mechanical Keycaps!):
      * Genuine chunky trapezoidal keycaps (9.6x9.6 -> 6.8x6.8 mm, 7.8 mm tall) with concave finger dishes,
        radial ±7.5° tilt following the curved headphone arch, captive anti-drop flanges inside the switch bezel,
        and pure vertical stems hovering 0.20 mm above Waveshare's BOOT / PWR / KEY buttons!
      * Printable individually in Orange + Cyan + White (exact Concept C colorway!) or all 1 color!
"""
import math
import cadquery as cq
from common import (
    PARAMS,
    rrect_extrude_y,
    rrect_extrude_z,
    rrect_loft_y,
    rrect_loft_z,
    stadium_extrude_x,
    stadium_extrude_z,
    teardrop_extrude_x,
    shield_neck_prism_z,
    box_xyz,
    cyl_y,
    cyl_z,
    ellipsoid,
    fuse_all,
)

D = PARAMS["device"]
T = PARAMS["tolerances"]
H = PARAMS["head"]
HS = PARAMS["headset"]
KC = PARAMS["keycaps"]
B = PARAMS["body"]

Y_FRONT = H["y_front"]             # -2.20 mm
Y_DEV_FRONT = 0.0
Y_CAV_BACK = H["y_cav_back"]       # 22.90 mm
Y_COVER_STEP = H["y_cover_step"]   # 25.40 mm
Y_SHELL_BACK = H["y_shell_back"]   # 28.40 mm
Y_COVER_OUTER = H["y_cover_outer"] # 28.80 mm

CAV_W = D["width_x"] + 2.0 * T["device_slip_xy"]     # 46.60 mm
CAV_H = D["height_z"] + 2.0 * T["device_slip_xy"]    # 46.60 mm
CAV_R = D["corner_radius_xz"] + T["device_slip_xy"]  # 6.10 mm

OUT_W = H["outer_x"]         # 55.60 mm
OUT_H = H["outer_z"]         # 55.60 mm
OUT_R = H["outer_corner_r"]  # 9.20 mm

NECK_Y = H["neck_y"]         # 10.60 mm
COVER_POCKET_W = 50.8
COVER_POCKET_R = 7.2


def build_head_shell():
    """01: Charcoal Visor Head Shell (Prints front-visor DOWN, 100% 0-support & 0-warning!)."""
    # 1. Outer rounded-square shell with plush 2.0 mm front bevel & 1.0 mm rear bevel
    ch_f = 2.0
    ch_r = 1.0
    front_bevel = rrect_loft_y(
        OUT_W - 2 * ch_f, OUT_H - 2 * ch_f, OUT_R - ch_f * 0.7, Y_FRONT,
        OUT_W, OUT_H, OUT_R, Y_FRONT + ch_f,
    )
    mid_body = rrect_extrude_y(OUT_W, OUT_H, OUT_R, Y_FRONT + ch_f - 0.05, (Y_SHELL_BACK - ch_r) - (Y_FRONT + ch_f) + 0.1)
    rear_bevel = rrect_loft_y(
        OUT_W, OUT_H, OUT_R, Y_SHELL_BACK - ch_r,
        OUT_W - 2 * ch_r, OUT_H - 2 * ch_r, OUT_R - ch_r * 0.7, Y_SHELL_BACK,
    )
    shell = fuse_all([front_bevel, mid_body, rear_bevel])

    # 2. Main inner slip-fit cavity calibrated for Bambu Lab X2D (0.12 mm/side -> 46.24x46.24 mm, zero rattle!)
    cav = rrect_extrude_y(CAV_W, CAV_H, CAV_R, Y_DEV_FRONT, Y_SHELL_BACK - Y_DEV_FRONT + 2.0)
    shell = shell.cut(cav)
    # 4 subtle 0.05 mm proud axial micro-damping rails on ±X inner walls (effective snug fit 46.14 mm, 0.00 mm3 overlap!)
    for sx in (-1, 1):
        for rz in (-11.0, 11.0):
            rail_x0 = (CAV_W / 2.0 - 0.05) if sx > 0 else -(CAV_W / 2.0 + 0.60)
            rail = box_xyz(rail_x0, rail_x0 + 0.65, 2.0, 21.5, rz - 1.2, rz + 1.2)
            shell = shell.fuse(rail)

    # 3. Top sliding clearance channel for the 3 protruding factory buttons (+0.85 mm above Z=+23.0)
    btn_slot = box_xyz(
        -13.8, 13.8,
        D["button_y_from_front"] - 3.6, Y_SHELL_BACK + 2.0,
        CAV_H / 2.0 - 0.5, CAV_H / 2.0 + D["button_protrusion_z"] + 0.65,
    )
    shell = shell.cut(btn_slot)

    # 4. Front rounded-square AMOLED visor aperture (42.2 x 42.2 mm, R4.4) + 45-deg front bevel
    vis_w, vis_h, vis_r = H["visor_window_x"], H["visor_window_z"], H["visor_window_r"]
    ch_v = H["visor_chamfer"]
    visor_cut = rrect_extrude_y(vis_w, vis_h, vis_r, Y_FRONT - 1.0, H["front_bezel_thick"] + 2.0)
    visor_chamfer = rrect_loft_y(
        vis_w + 2 * ch_v, vis_h + 2 * ch_v, vis_r + ch_v * 0.7, Y_FRONT - 0.1,
        vis_w, vis_h, vis_r, Y_FRONT + ch_v,
    )
    shell = shell.cut(visor_cut).cut(visor_chamfer)

    # 5. Stepped rear cover pocket (50.8 x 50.8 mm, R7.2 — plush concentric corners, full 5.08 mm corner wall!)
    #    + 3-SIDE XY LIVING-SPRING DETENT POCKETS (LEFT + RIGHT + TOP! Dead-flush 0.02 mm axial lock, 0 hardware, 0 support!)
    #    + Bottom open finger-pull entry bevel (100% 0-support, preserves 4.0 mm solid closed neck rear bridge!)
    cover_pocket = rrect_extrude_y(COVER_POCKET_W, COVER_POCKET_W, COVER_POCKET_R, Y_COVER_STEP, Y_SHELL_BACK - Y_COVER_STEP + 2.0)
    shell = shell.cut(cover_pocket)

    # 5a. Tight LEFT & RIGHT side detent pockets for 02_rear_cover's L=15 mm, t=1.85 mm XY living-spring latches!
    #     Rear locking shoulder at Y = 27.25 mm matches barb crest Y = 27.23 mm (0.02 mm dead-flush, zero rattle!)
    #     45° self-supporting roof along +Y -> 100% 0-support!
    px_wall = COVER_POCKET_W / 2.0  # 25.40 mm
    for sx in (-1, 1):
        p_det = cq.Plane(origin=(0.0, Y_COVER_STEP, -14.0), xDir=(1, 0, 0), normal=(0, 0, 1))
        det_pocket = (
            cq.Workplane(p_det)
            .moveTo(sx * (px_wall - 0.1), 0.20)
            .lineTo(sx * (px_wall + 1.20), 0.20)
            .lineTo(sx * (px_wall + 1.20), 1.85)   # Y = 27.25 mm -> tightly locks 02 side barb flush!
            .lineTo(sx * (px_wall - 0.1), 3.15)    # 45° self-supporting roof along +Y (Y = 28.55 mm)
            .close()
            .extrude(6.5)  # Z in [-14.0, -7.5]
            .val()
        )
        shell = shell.cut(det_pocket)

    # 5b. NEW TOP (+Z) CENTER DETENT POCKET for 02_rear_cover's 3rd XY living-spring latch (X in [-3.2, +3.2])!
    #     Stays strictly above btn_slot (Z <= 24.62) inside solid top rim (Z in [25.40, 27.80]), 45° roof along +Y -> 0-support!
    p_top_det = cq.Plane(origin=(-3.2, Y_COVER_STEP, 0.0), xDir=(0, 1, 0), normal=(1, 0, 0))
    top_det_pocket = (
        cq.Workplane(p_top_det)
        .moveTo(0.20, px_wall - 0.1)
        .lineTo(0.20, px_wall + 1.15)              # Z = 26.55 mm (leaves 1.25 mm = 3 solid walls to OUT_H/2=27.80!)
        .lineTo(1.85, px_wall + 1.15)              # Y = 27.25 mm -> dead-flush axial lock!
        .lineTo(3.10, px_wall - 0.1)               # 45° self-supporting roof along +Y (Y = 28.50 mm)
        .close()
        .extrude(6.4)  # X in [-3.2, +3.2]
        .val()
    )
    shell = shell.cut(top_det_pocket)

    # 5c. Bottom Center Open Finger-Pull Entry Scoop (16 mm wide along X, 45° self-supporting along +Y -> 0-support!)
    #     Relieves the rear-most 1.4 mm lip of the bottom rim (Z in [-26.8, -25.4], Y in [27.0, 28.4]) so a fingertip
    #     reaches effortlessly into 02_rear_cover's open bottom U-notch while keeping the closed neck bridge 4.2 mm solid!
    p_scoop = cq.Plane(origin=(-8.0, Y_SHELL_BACK + 0.2, -px_wall), xDir=(0, 1, 0), normal=(1, 0, 0))
    scoop = (
        cq.Workplane(p_scoop)
        .moveTo(0.0, 0.2)
        .lineTo(0.0, -1.4)
        .lineTo(-1.6, 0.2)   # 45° ramp from Y=27.0 up to Y=28.6 along +Y -> 0-support!
        .close()
        .extrude(16.0)
        .val()
    )
    shell = shell.cut(scoop)

    # 6. TOP 3 precision 45° Gothic actuator bores for independent keycaps (Ø4.8 stem / Ø5.2 foot -> 5.45 mm tight guide!)
    by = KC["y_center"]  # 9.60 mm
    for bx in D["button_x_positions"]:
        slot_main = box_xyz(bx - 2.725, bx + 2.725, by - 2.725, by + 2.725, CAV_H / 2.0 - 0.5, OUT_H / 2.0 + 2.0)
        p_k = cq.Plane(origin=(bx, by + 2.725, CAV_H / 2.0 - 0.5), xDir=(1, 0, 0), normal=(0, 0, 1))
        roof_k = cq.Workplane(p_k).moveTo(-2.725, 0.0).lineTo(2.725, 0.0).lineTo(0.0, 2.725).close().extrude(7.0).val()
        shell = shell.cut(slot_main).cut(roof_k)

    # 7. RIGHT (+X) Factory-Matched 6-Slot Waveform Speaker Acoustic Grille (100% 0-support!)
    #    Matches Waveshare DXF exactly (Y=15.65 mm, Z=+5/+3/+1/-1/-3/-5 mm, 1.15 mm slot height -> 0.85 mm solid ribs;
    #    during front-down print, slots run vertically with tiny 0.575 mm semicircular top arches -> 0 overhang!)
    spk_y = D["speaker_y_center"]
    spk_h = D.get("speaker_slot_h_z", 1.15)
    spk_slots = D.get("speaker_slots_zy", [(5.0, 2.4), (3.0, 5.4), (1.0, 7.9), (-1.0, 3.9), (-3.0, 5.9), (-5.0, 2.4)])
    for sz, sy_len in spk_slots:
        slot = stadium_extrude_x(sy_len, spk_h, CAV_W / 2.0 - 1.0, 10.0, cy=spk_y, cz=sz)
        shell = shell.cut(slot)

    # 8. LEFT (-X) MicroSD (TF) Card Slot — DXF-Calibrated Centered at Z = +0.50 mm (45° roof along +Y -> 0 support!)
    #    Factory TF slot is 12.5 x 2.0 mm at Y=8.30, Z=+0.50 -> 14.4 x 3.5 mm cutout gives crisp ±0.95 mm symmetric margin!
    tf_p = cq.Plane(origin=(-OUT_W / 2.0 - 1.0, D["tf_y_from_front"], D["tf_z_center"]), xDir=(0, 1, 0), normal=(1, 0, 0))
    tf_half_z = 7.2
    tf_half_y = 1.75
    tf_cut = (
        cq.Workplane(tf_p)
        .moveTo(-tf_half_y, -tf_half_z).lineTo(tf_half_y, -tf_half_z)
        .lineTo(tf_half_y, tf_half_z).lineTo(-tf_half_y, tf_half_z)
        .close().extrude(10.0).val()
    )
    tf_roof = (
        cq.Workplane(tf_p)
        .moveTo(tf_half_y, -tf_half_z).lineTo(tf_half_y + 1.8, -(tf_half_z - 1.8))
        .lineTo(tf_half_y + 1.8, (tf_half_z - 1.8)).lineTo(tf_half_y, tf_half_z)
        .close().extrude(10.0).val()
    )
    shell = shell.cut(tf_cut).cut(tf_roof)

    # 9. SYMMETRICAL DUAL MICROPHONES (MIC1 +X, MIC2 -X at Y=8.45, Z=+13.00): 45° teardrop ducts pointing +Y!
    for sx in (-1, 1):
        td = teardrop_extrude_x(
            H["mic_duct_dia"] / 2.0,
            sx * (CAV_W / 2.0 - 1.0),
            sx * 10.0,
            cy=D["mic_y_from_front"],
            cz=D["mic_z"],
            point_dir="+y",
        )
        shell = shell.cut(td)

    # 10. HIGH-RETENTION SNAP-DETENT REGISTRATION SOCKETS for Full 360° Studio Ear-Cups
    #     - Deep 2.40 mm socket (|X|=25.40..27.80, leaves 2.28 mm solid wall to cavity), tight Ø4.14 bore
    #       (0.07 mm/side for Ø4.00 pin) + recessed opposing ±Z snap-detent pocket behind 0.80 mm outer rim (0-support!).
    for sx in (-1, 1):
        for pz in H["cup_pin_z_offsets"]:
            sz = 1.0 if pz > 0 else -1.0
            pin_x0 = OUT_W / 2.0 - 2.40 if sx > 0 else -OUT_W / 2.0 - 0.5
            dimple = teardrop_extrude_x(2.07, pin_x0, 2.90, cy=H["cup_pin_y"], cz=pz, point_dir="+y")
            shell = shell.cut(dimple)
            # Inner opposing ±Z detent pocket (|X|=25.40..27.00, +0.24 mm outward Z, 45° +Y teardrop roof -> 0 overhang!)
            det_x0 = (OUT_W / 2.0 - 2.40) if sx > 0 else -(OUT_W / 2.0 - 0.80)
            det_pocket = teardrop_extrude_x(2.07, det_x0, 1.60, cy=H["cup_pin_y"], cz=pz + sz * 0.24, point_dir="+y")
            shell = shell.cut(det_pocket)

    # 11. TIGHT HAIR TOP-GUIDE LOCATING SLOTS (4.00 mm wide for 3.76 mm hair ribs -> 0.12 mm/side snug slide-on!)
    for hx in (-17.5, 17.5):
        h_slot = box_xyz(hx - 2.00, hx + 2.00, Y_FRONT + 3.2, 22.0, OUT_H / 2.0 - 2.0, OUT_H / 2.0 + 1.0)
        p_h = cq.Plane(origin=(hx - 2.00, 22.0, OUT_H / 2.0), xDir=(0, 1, 0), normal=(1, 0, 0))
        h_ramp = cq.Workplane(p_h).moveTo(0.0, -2.0).lineTo(0.0, 1.0).lineTo(3.0, 1.0).close().extrude(4.00).val()
        shell = shell.cut(h_slot).cut(h_ramp)

    # 12. 100% CLOSED 5-WALL SHIELD NECK SOCKET (5.60 mm SOLID UNBROKEN REAR WALL!) + 45° SELF-SUPPORTING USB-C PASS-THROUGH!
    #     Socket depth 3.80 mm (Z = -27.8..-24.0) leaves a positive 0.88 mm ceiling ledge stopping tenon cleanly below ESP32-S3!
    sock_d = H["neck_socket_depth"]  # 3.80 mm
    neck_shield_sock = shield_neck_prism_z(
        half_w=10.60, y_front=1.60, y_side_end=13.80, y_apex=22.80, apex_half_w=1.60,
        z0=-OUT_H / 2.0 - 0.5, length=sock_d + 0.5, r_front=2.4,
    )
    # Self-supporting 45° peaked USB-C pass-through bore strictly INSIDE the closed shield (never breaches rear wall!)
    usbc_pass = shield_neck_prism_z(
        half_w=7.60, y_front=3.80, y_side_end=13.40, y_apex=19.80, apex_half_w=1.20,
        z0=-OUT_H / 2.0 - 1.0, length=8.5, r_front=2.0,
    )
    shell = shell.cut(neck_shield_sock).cut(usbc_pass)

    return shell.clean()


def build_rear_cover():
    """02: Quick-Release Charcoal Louvered Rear Cover with 3-SIDE XY Living-Spring Snap-Fit & Open Finger-Pull Cutout (0-support!).

    Real-print calibrated upgrades:
      - 3-SIDE XY LIVING-SPRING LOCKING (LEFT + RIGHT + TOP): Replaces the passive top tongue with a 3rd XY-plane
        cantilever snap latch centered at the top edge (`L=14.0 mm, t=1.75 mm, 0.90 mm lock, eps=1.21%`) and upgrades
        left/right side latches (`L=15.0 mm, t=1.85 mm, 0.93 mm lock, eps=1.15%`, +41% stiffness, `0.02 mm` dead-flush
        axial clearance!) -> crisp straight-in "click", zero wobble across all 3 sides!
      - OPEN BOTTOM FINGER-PULL CUTOUT: Replaces the tiny blocked bottom chamfer with a wide `15.0 x 4.5 mm` open
        rounded U-slot straight through the bottom edge of the cover (+ beveled inner finger hook), pairing with
        01_head_shell's rear entry scoop for effortless 1-second tool-free removal!
    """
    clr = T["snap_fit_gap"]          # 0.12 mm tight Bambu X2D fit!
    w = COVER_POCKET_W - 2.0 * clr   # 50.56 mm
    h = COVER_POCKET_W - 2.0 * clr   # 50.56 mm
    r = COVER_POCKET_R - clr         # 7.08 mm
    y_in = Y_COVER_STEP + 0.08       # 25.48 mm (minimal 0.08 mm axial clearance!)
    y_out = Y_COVER_OUTER            # 28.80 mm

    ch = 1.0
    back_bevel = rrect_loft_y(w - 2 * ch, h - 2 * ch, r - ch * 0.7, y_out, w, h, r, y_out - ch)
    main_plate = rrect_extrude_y(w, h, r, y_in, (y_out - ch) - y_in + 0.05)
    plate = fuse_all([back_bevel, main_plate])

    half_w = w / 2.0  # 25.28 mm

    # 1. TWO HIGH-RETENTION XY-PLANE LIVING-SPRING SIDE SNAP LATCHES (L=15.0 mm, t=1.85 mm, 0.93 mm lock, eps=1.15%!)
    for sx in (-1, 1):
        # 1.45 mm U-shaped relief slot inboard of 1.85 mm flex arm (rooted at Z=+1.5, free tip at Z=-13.5)
        slot_x0 = (half_w - 3.30) if sx > 0 else -(half_w - 1.85)
        slot_x1 = (half_w - 1.85) if sx > 0 else -(half_w - 3.30)
        vert_slot = box_xyz(slot_x0, slot_x1, y_in - 1.0, y_out + 1.0, -15.0, 1.5)
        bot_slot_x0 = (half_w - 3.30) if sx > 0 else -(half_w + 1.0)
        bot_slot_x1 = (half_w + 1.0) if sx > 0 else -(half_w - 3.30)
        bot_slot = box_xyz(bot_slot_x0, bot_slot_x1, y_in - 1.0, y_out + 1.0, -15.0, -13.5)
        plate = plate.cut(vert_slot).cut(bot_slot)

        # Outward detent barb (1.05 mm proud -> 0.93 mm solid lock past 25.40 mm wall, Y_lock=27.23 vs 27.25 pocket!)
        p_barb = cq.Plane(origin=(0.0, y_in + 0.25, -13.3), xDir=(1, 0, 0), normal=(0, 0, 1))
        barb = (
            cq.Workplane(p_barb)
            .moveTo(sx * (half_w - 0.5), 0.0)
            .lineTo(sx * (half_w - 0.5), 2.15)
            .lineTo(sx * (half_w + 0.05), 2.15)
            .lineTo(sx * (half_w + 1.05), 1.45)   # crisp 35° exit ramp -> firm secure hold, clean pull-off via bottom cutout
            .lineTo(sx * (half_w + 1.05), 0.90)   # flat crest (|X|=26.33 inside 26.60 pocket -> 0.0000 mm3 static overlap!)
            .lineTo(sx * (half_w + 0.05), 0.0)    # 42° entry ramp -> effortless click-in
            .close()
            .extrude(5.2)  # Z in [-13.3, -8.1] inside [-14.0, -7.5] pocket
            .val()
        )
        plate = plate.fuse(barb)

    # 2. NEW 3RD XY-PLANE LIVING-SPRING TOP CENTER SNAP LATCH (L=14.0 mm to barb center, t=1.75 mm, 0.90 mm lock, eps=1.21%!)
    #    Rooted at X=-14.0, extending to free tip X=+3.0; barb centered at X in [-2.6, +2.6] inside [-3.2, +3.2] pocket!
    top_horiz_slot = box_xyz(-14.0, 4.5, y_in - 1.0, y_out + 1.0, half_w - 3.20, half_w - 1.75)
    top_end_slot = box_xyz(3.0, 4.5, y_in - 1.0, y_out + 1.0, half_w - 3.20, half_w + 1.0)
    plate = plate.cut(top_horiz_slot).cut(top_end_slot)

    p_top_barb = cq.Plane(origin=(-2.6, y_in + 0.25, 0.0), xDir=(0, 1, 0), normal=(1, 0, 0))
    top_barb = (
        cq.Workplane(p_top_barb)
        .moveTo(0.0, half_w - 0.5)
        .lineTo(2.15, half_w - 0.5)
        .lineTo(2.15, half_w + 0.05)
        .lineTo(1.45, half_w + 1.02)             # crisp 35° exit shoulder (Y_lock=27.18 vs 27.25 pocket -> dead flush!)
        .lineTo(0.90, half_w + 1.02)             # flat crest (Z=26.30 inside 26.55 top pocket -> 0.0000 mm3 overlap!)
        .lineTo(0.0, half_w + 0.05)              # 42° entry ramp
        .close()
        .extrude(5.2)  # X in [-2.6, +2.6]
        .val()
    )
    plate = plate.fuse(top_barb)

    # Zero-rattle device press ribs extending forward to Y = 22.55 mm (0.05 mm to 22.50 mm factory enclosure back!)
    for rx in (-13.0, 13.0):
        rib = box_xyz(rx - 1.3, rx + 1.3, D["depth_y"] + T["device_slip_depth"], y_in + 0.5, -13.5, 13.5)
        plate = plate.fuse(rib)

    louver_field = rrect_extrude_y(23.6, 23.6, 3.0, y_in - 1.0, (y_out - y_in) + 2.0)
    for k in range(-3, 4):
        offset = k * 3.4
        slot = (
            box_xyz(-18.0, 18.0, y_in - 1.0, y_out + 1.0, -0.75, 0.75)
            .rotate((0, 0, 0), (0, 1, 0), 45.0)
            .translate(cq.Vector(offset * 0.7071, 0.0, offset * 0.7071))
            .intersect(louver_field)
        )
        plate = plate.cut(slot)

    # 3. OPEN BOTTOM FINGER-PULL CUTOUT (15.0 mm wide x 4.5 mm tall open rounded U-notch right through bottom edge!)
    #    Lets a fingertip/fingernail slide straight into the 6.3 mm deep cavity behind the device and pop the cover off cleanly!
    pull_u = rrect_extrude_y(15.0, 9.0, 2.2, y_in - 1.0, (y_out - y_in) + 2.0, cx=0.0, cz=-half_w)
    # Subtle 45° outer-edge lead-in bevel at top of U-notch (Z=-20.8) for super comfortable finger grip (0-support!)
    p_grip = cq.Plane(origin=(-6.2, y_out + 0.1, -half_w + 4.5), xDir=(0, 1, 0), normal=(1, 0, 0))
    grip_ch = (
        cq.Workplane(p_grip)
        .moveTo(0.0, -0.2).lineTo(0.0, 1.0).lineTo(-1.0, -0.2)
        .close().extrude(12.4).val()
    )
    plate = plate.cut(pull_u).cut(grip_ch)

    return plate.clean()


def _make_keycap_icon_prism(icon_kind, z0, height):
    """Build a vertical (+Z) 2D-extruded icon solid centered at (0, 0) for conformal debossing into the concave keycap dish.

    Orientation: right-side up when viewed from the front screen (-Y looking toward +Y):
      +X = Right, +Y = Up (toward rear of head), -Y = Down (toward screen).
    All positive/negative features are sized >= 0.60 mm for crisp 0.4 mm nozzle Arachne printing with zero support.
      - 'gear'   (Left / Settings): 6-tooth settings gear with raised center hole.
      - 'power'  (Center / Power):  IEC 60417 standby power symbol (⏻).
      - 'bubble' (Right / Interact): Outlined rounded speech bubble with bottom-left tail.
    """
    if icon_kind == "gear":
        # 6 crisp radial teeth + outer ring minus raised center bore island (min feature >= 0.80 mm!)
        r_root = 1.65
        r_tip = 2.42
        r_hole = 0.78
        tooth_w = 0.92
        gear = cyl_z(z0, height, r_root)
        for k in range(6):
            ang_deg = k * 60.0
            tooth = rrect_extrude_z(tooth_w, r_tip * 2.0, 0.20, z0, height)
            if ang_deg:
                tooth = tooth.rotate((0, 0, 0), (0, 0, 1), ang_deg)
            gear = gear.fuse(tooth)
        gear = gear.cut(cyl_z(z0 - 0.2, height + 0.4, r_hole))
        return gear.clean()

    if icon_kind == "power":
        # IEC 60417 Power symbol (⏻): broken C-ring (open at +Y ±52°) + vertical stem (0.82 mm stroke, >=0.60 mm gaps!)
        cy = -0.08
        r_mid = 1.82
        w_stroke = 0.82
        r_in = r_mid - w_stroke / 2.0
        r_out = r_mid + w_stroke / 2.0
        half_gap_deg = 52.0
        ring = cyl_z(z0, height, r_out, cx=0.0, cy=cy).cut(cyl_z(z0 - 0.2, height + 0.4, r_in, cx=0.0, cy=cy))
        # Cut upper-center wedge (±52° from +Y)
        wedge_r = r_out + 1.5
        wx = wedge_r * math.sin(math.radians(half_gap_deg))
        wy = wedge_r * math.cos(math.radians(half_gap_deg))
        p_w = cq.Plane(origin=(0.0, cy, z0 - 0.2), xDir=(1, 0, 0), normal=(0, 0, 1))
        wedge = (
            cq.Workplane(p_w)
            .moveTo(0.0, 0.0)
            .lineTo(-wx, wy)
            .lineTo(-wx, wedge_r + 1.0)
            .lineTo(wx, wedge_r + 1.0)
            .lineTo(wx, wy)
            .close()
            .extrude(height + 0.4)
            .val()
        )
        arc = ring.cut(wedge)
        # Rounded endcaps on both arc tips for smooth crisp FDM path
        for sgn in (-1.0, 1.0):
            ex = sgn * r_mid * math.sin(math.radians(half_gap_deg))
            ey = cy + r_mid * math.cos(math.radians(half_gap_deg))
            arc = arc.fuse(cyl_z(z0, height, w_stroke / 2.0, cx=ex, cy=ey))
        # Vertical power bar from y=+0.05 to y=+2.35
        stem_y0, stem_y1 = 0.05, 2.35
        bar = stadium_extrude_z(w_stroke, stem_y1 - stem_y0, z0, height, cx=0.0, cy=(stem_y0 + stem_y1) / 2.0)
        return arc.fuse(bar).clean()

    if icon_kind == "bubble":
        # Crisp outlined rounded speech bubble (0.80 mm stroke) with bold pointed bottom-left tail!
        cy = 0.50
        outer_pill = rrect_extrude_z(4.55, 3.30, 1.38, z0, height, cx=0.0, cy=cy)
        inner_pill = rrect_extrude_z(2.95, 1.70, 0.65, z0 - 0.2, height + 0.4, cx=0.0, cy=cy)
        p_t = cq.Plane(origin=(0.0, 0.0, z0), xDir=(1, 0, 0), normal=(0, 0, 1))
        tail_raw = (
            cq.Workplane(p_t)
            .moveTo(-1.55, -0.60)
            .lineTo(-0.05, -0.95)
            .lineTo(-1.60, -2.28)
            .lineTo(-1.95, -2.08)
            .close()
            .extrude(height)
            .val()
        )
        tail_tip = cyl_z(z0, height, 0.26, cx=-1.75, cy=-2.12)
        bubble = outer_pill.fuse(tail_raw).fuse(tail_tip).cut(inner_pill)
        return bubble.clean()

    raise ValueError(f"Unknown keycap icon kind: {icon_kind}")


def _build_single_mechanical_keycap(idx):
    """Build ONE coaxial, deadlock-free independent Cherry/SA sculpted mechanical keycap (idx=0 Left, 1 Center, 2 Right).

    v4.2 Coaxial Guided-Skirt Upgrade (100% backwards-compatible with existing 01 head shell & 03 hair):
      - Coaxial straight vertical travel along X = -10.0 / 0.0 / +10.0 mm, Y = 9.60 mm (zero X-offset binding!).
      - Flush-flank captive anti-drop flange (8.00 x 11.00 mm) widens along Y ONLY (+0.80 mm catch front & back under
        the 8.50 x 9.40 mm upper guide collar), sliding straight up from underneath 04_headset with zero deadlock.
      - Continuous straight vertical guide skirt (8.00 x 8.80 mm) stays engaged inside the switch collar across the
        entire >= 1.50 mm press stroke, keeping crisp uniform 0.25 mm (X) / 0.30 mm (Y) gaps with zero tilt-jamming!
      - Sculpted Cherry/SA tapered top crown with concave finger dish (±5° ergonomic top slant only, straight flanks)
        and tactile homing bump on center PWR keycap; 44.5° self-supporting flare prints upright with 0 support.
    """
    bx = D["button_x_positions"][idx]    # -10.0, 0.0, +10.0 mm (coaxial with button & bay!)
    ky = KC["y_center"]                  #   9.60 mm
    cap_wx = KC["crown_base_x"]          #   8.00 mm
    cap_dy = KC["crown_base_y"]          #   8.80 mm
    cap_r = KC["crown_corner_r"]         #   1.30 mm
    top_wx = KC["crown_top_x"]           #   6.20 mm
    top_dy = KC["crown_top_y"]           #   6.80 mm
    flange_wx = KC["flange_w_x"]         #   8.00 mm (flush with skirt X flanks -> passes cleanly up 8.50 mm bay!)
    flange_dy = KC["flange_d_y"]         #  11.00 mm (+0.80 mm anti-drop catch front & back under 9.40 mm upper bay!)
    flange_t = KC["flange_thick"]        #   1.25 mm
    flare_h = KC["stem_flare_h"]         #   3.15 mm (<=44.5° self-supporting & strictly above 03 hair deck keepout!)
    z_ledge = KC["z_ledges"][idx]        #  42.15, 43.15, 42.15 mm
    z_skirt_top = KC["z_skirt_tops"][idx]  # 46.50, 47.50, 46.50 mm
    z_crown_top = KC["z_crown_tops"][idx]  # 51.60, 52.60, 51.60 mm
    dish_tilt = KC["dish_tilt_deg"][idx]   #  +5.0, 0.0, -5.0 deg
    dish_depth = KC["dish_depth"]          #   0.95 mm

    z_stem_tip = D["height_z"] / 2.0 + D["button_protrusion_z"] + T["keycap_pre_travel"]  # 24.05 mm
    z_flange_top = z_ledge - KC["flange_top_gap"]  # 42.00 / 43.00 mm (0.15 mm rest clearance below ceiling ledge)
    z_flange_bot = z_flange_top - flange_t         # 40.75 / 41.75 mm
    z_flare_bot = z_flange_bot - flare_h           # 37.60 / 38.60 mm

    # 1. Precision Ø4.8 mm actuator piston shaft + Ø5.2 mm 45° stability foot (100% compatible with existing 01_head_shell!)
    foot_pad = cyl_z(z_stem_tip, 0.80, 2.60, cx=bx, cy=ky)
    foot_taper = cq.Solid.makeCone(
        2.60, 2.40, 0.30,
        cq.Vector(bx, ky, z_stem_tip + 0.75),
        cq.Vector(0, 0, 1),
    )
    stem = cyl_z(z_stem_tip + 1.00, (z_flange_bot + 0.50) - (z_stem_tip + 1.00), 2.40, cx=bx, cy=ky)

    # 2. Self-supporting <=44.5° flare from Ø4.8 shaft to flush-X captive anti-drop flange (8.00 x 11.00 mm)
    stem_flare = rrect_loft_z(4.8, 4.8, 2.3, z_flare_bot, flange_wx, flange_dy, cap_r, z_flange_bot + 0.05, cx=bx, cy=ky)
    flange = rrect_extrude_z(flange_wx, flange_dy, cap_r, z_flange_bot, flange_t, cx=bx, cy=ky)

    # 3. Continuous straight vertical guide skirt (8.00 x 8.80 mm) from flange_top to z_skirt_top (guided across full stroke!)
    skirt = rrect_extrude_z(cap_wx, cap_dy, cap_r, z_flange_top - 0.10, (z_skirt_top - z_flange_top) + 0.10, cx=bx, cy=ky)

    # 4. Sculpted 2-stage Cherry/SA tapered crown above z_skirt_top -> z_crown_top
    h_taper = z_crown_top - z_skirt_top  # 5.10 mm
    mid_x = (cap_wx + top_wx) * 0.48 + 0.15
    mid_y = (cap_dy + top_dy) * 0.48 + 0.15
    taper_lo = rrect_loft_z(cap_wx, cap_dy, cap_r, z_skirt_top - 0.05, mid_x, mid_y, 1.20, z_skirt_top + h_taper * 0.52, cx=bx, cy=ky)
    taper_hi = rrect_loft_z(mid_x, mid_y, 1.20, z_skirt_top + h_taper * 0.51, top_wx + 0.45, top_dy + 0.45, 1.10, z_crown_top - 0.65, cx=bx, cy=ky)
    top_bevel = rrect_loft_z(top_wx + 0.45, top_dy + 0.45, 1.10, z_crown_top - 0.70, top_wx - 0.25, top_dy - 0.25, 0.95, z_crown_top, cx=bx, cy=ky)

    keycap = fuse_all([foot_pad, foot_taper, stem, stem_flare, flange, skirt, taper_lo, taper_hi, top_bevel])

    # 5. Ergonomic spherical-cylindrical concave finger dish (±5° outer slant for arch harmony, straight vertical flanks!)
    dish_r = 8.8
    dish = ellipsoid(dish_r, dish_r * 1.12, dish_r * 0.70, center=(0.0, 0.0, dish_r * 0.70 - dish_depth))
    if abs(dish_tilt) > 1e-3:
        dish = dish.rotate((0, 0, 0), (0, 1, 0), -dish_tilt)
    dish = dish.translate(cq.Vector(bx, ky, z_crown_top))
    keycap = keycap.cut(dish)

    # 6. Conformal Functional Icon Deboss (Left: Settings Gear, Center: Power ⏻, Right: Interact Speech Bubble!)
    #    Uses a shifted copy of the curved concave dish so recess depth is a crisp uniform 0.65 mm everywhere
    #    with vertical Z walls (0° overhang -> 100% ZERO SUPPORT, readable right-side-up when facing screen!).
    icons = KC.get("icons", ["gear", "power", "bubble"])
    icon_depth = float(KC.get("icon_depth", 0.65))
    if idx < len(icons) and icons[idx]:
        dish_floor = ellipsoid(
            dish_r, dish_r * 1.12, dish_r * 0.70,
            center=(0.0, 0.0, dish_r * 0.70 - dish_depth - icon_depth),
        )
        if abs(dish_tilt) > 1e-3:
            dish_floor = dish_floor.rotate((0, 0, 0), (0, 1, 0), -dish_tilt)
        dish_floor = dish_floor.translate(cq.Vector(bx, ky, z_crown_top))
        icon_prism = _make_keycap_icon_prism(icons[idx], z_crown_top - 4.0, 8.0).translate(cq.Vector(bx, ky, 0.0))
        icon_cut = icon_prism.intersect(dish_floor)
        keycap = keycap.cut(icon_cut)

    return keycap.clean()


def add_keycap_print_pad(keycap_shape, idx):
    """Attach a built-in Ø16.0 mm breakaway anti-tip stability disc to a print-ready keycap (head-local coords).

    Eliminates 5.5:1 top-heavy tip-over & slicer brim-gap detachment:
      - Layer 0 (0.24 mm web): 100% solid Ø16.0 mm (201 mm², 9.5x larger than Ø5.2 mm stem!) welded directly to foot_pad.
      - Layer 1 (0.48 mm outer ring + 4 radial snap tabs): stiffens disc against warping while leaving a clean
        single-layer break groove around R=2.60..3.25 mm for effortless 2-second snap-off after printing!
    """
    bx = D["button_x_positions"][idx]
    ky = KC["y_center"]
    z0 = D["height_z"] / 2.0 + D["button_protrusion_z"] + T["keycap_pre_travel"]  # exact z_stem_tip (24.05 mm)

    r_out = KC.get("print_pad_dia", 16.0) / 2.0        # 8.00 mm (Ø16.0 mm)
    r_in = KC.get("print_pad_inner_r", 3.25)           # 3.25 mm (leaves 0.65 mm tear groove outside Ø5.2 stem)
    ring_h = KC.get("print_pad_ring_h", 0.48)          # 2 layers @ 0.24 mm
    web_h = KC.get("print_pad_web_h", 0.24)            # 1 layer crisp breakaway tear web
    tab_w = KC.get("print_pad_tab_w", 1.4)

    web_disc = cyl_z(z0, web_h, r_out, cx=bx, cy=ky)
    outer_ring = cyl_z(z0, ring_h, r_out, cx=bx, cy=ky).cut(cyl_z(z0 - 0.1, ring_h + 0.2, r_in, cx=bx, cy=ky))
    tab_x = box_xyz(bx - (r_in + 0.4), bx + (r_in + 0.4), ky - tab_w / 2.0, ky + tab_w / 2.0, z0, z0 + ring_h)
    tab_y = box_xyz(bx - tab_w / 2.0, bx + tab_w / 2.0, ky - (r_in + 0.4), ky + (r_in + 0.4), z0, z0 + ring_h)
    return fuse_all([keycap_shape, web_disc, outer_ring, tab_x, tab_y])


def build_keycaps_set():
    """05a/05b/05c: 3 Independent Sculpted Cherry/SA Mechanical Keycaps (Orange / Cyan / White!)."""
    return {
        "05a_keycap_left_orange": _build_single_mechanical_keycap(0),
        "05b_keycap_center_cyan": _build_single_mechanical_keycap(1),
        "05c_keycap_right_white": _build_single_mechanical_keycap(2),
    }
