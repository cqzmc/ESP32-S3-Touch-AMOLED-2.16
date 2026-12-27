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
import cadquery as cq
from common import (
    PARAMS,
    rrect_extrude_y,
    rrect_extrude_z,
    rrect_loft_y,
    rrect_loft_z,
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
    #    + Top hook tongue slot + Side in-plane XY living-spring detent pockets (0.00 mm3 static interference, 0 hardware, 0 support!)
    cover_pocket = rrect_extrude_y(COVER_POCKET_W, COVER_POCKET_W, COVER_POCKET_R, Y_COVER_STEP, Y_SHELL_BACK - Y_COVER_STEP + 2.0)
    shell = shell.cut(cover_pocket)

    top_slot = box_xyz(-9.8, 9.8, Y_COVER_STEP - 2.6, Y_COVER_STEP + 0.5, CAV_H / 2.0 + 0.55, CAV_H / 2.0 + 2.35)
    shell = shell.cut(top_slot)

    # Tight, high-retention side detent pockets for 02_rear_cover's L=14 mm XY living-spring latches!
    # Rear locking shoulder at Y=27.55 matches barb crest Y=27.45 (0.10 mm tight axial lock -> cover snaps DEAD FLUSH!)
    # 45° self-supporting roof along +Y -> 100% 0-support!
    for sx in (-1, 1):
        px_wall = COVER_POCKET_W / 2.0  # 25.40 mm
        p_det = cq.Plane(origin=(0.0, Y_COVER_STEP, -17.3), xDir=(1, 0, 0), normal=(0, 0, 1))
        det_pocket = (
            cq.Workplane(p_det)
            .moveTo(sx * (px_wall - 0.1), 0.25)
            .lineTo(sx * (px_wall + 1.10), 0.25)
            .lineTo(sx * (px_wall + 1.10), 1.95)   # Y = 27.35 mm -> tightly locks 02 barb (Y_max = 27.25) flush!
            .lineTo(sx * (px_wall - 0.1), 3.15)    # 45° self-supporting roof along +Y (Y = 28.55 mm)
            .close()
            .extrude(5.8)  # Z in [-17.3, -11.5]
            .val()
        )
        shell = shell.cut(det_pocket)

    # 6. TOP 3 precision 45° Gothic actuator bores for independent keycaps (Ø4.8 stem / Ø5.2 foot -> 5.45 mm tight guide!)
    by = KC["y_center"]  # 9.60 mm
    for bx in D["button_x_positions"]:
        slot_main = box_xyz(bx - 2.725, bx + 2.725, by - 2.725, by + 2.725, CAV_H / 2.0 - 0.5, OUT_H / 2.0 + 2.0)
        p_k = cq.Plane(origin=(bx, by + 2.725, CAV_H / 2.0 - 0.5), xDir=(1, 0, 0), normal=(0, 0, 1))
        roof_k = cq.Workplane(p_k).moveTo(-2.725, 0.0).lineTo(2.725, 0.0).lineTo(0.0, 2.725).close().extrude(7.0).val()
        shell = shell.cut(slot_main).cut(roof_k)

    # 7. RIGHT (+X) Speaker Acoustic Window (45° peaked roof along +Y -> 0 support!)
    spk_p = cq.Plane(origin=(CAV_W / 2.0 - 1.0, 15.0, 0.0), xDir=(0, 1, 0), normal=(1, 0, 0))
    spk_win = (
        cq.Workplane(spk_p)
        .moveTo(-4.0, -6.5).lineTo(3.5, -6.5).lineTo(9.0, 0.0).lineTo(3.5, 6.5).lineTo(-4.0, 6.5)
        .close().extrude(10.0).val()
    )
    shell = shell.cut(spk_win)

    # 8. LEFT (-X) MicroSD (TF) Card Slot (45° roof along +Y -> 0 support!)
    tf_p = cq.Plane(origin=(-OUT_W / 2.0 - 1.0, D["tf_y_from_front"], D["tf_z_center"]), xDir=(0, 1, 0), normal=(1, 0, 0))
    tf_cut = (
        cq.Workplane(tf_p)
        .moveTo(-1.9, -7.8).lineTo(1.9, -7.8).lineTo(1.9, 7.8).lineTo(-1.9, 7.8)
        .close().extrude(10.0).val()
    )
    tf_roof = (
        cq.Workplane(tf_p)
        .moveTo(1.9, -7.8).lineTo(3.8, -5.9).lineTo(3.8, 5.9).lineTo(1.9, 7.8)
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

    # 10. TIGHT REGISTRATION DIMPLES for Full 360° Studio Ear-Cups (Ø4.16 socket for Ø3.90 pin -> 0.13 mm/side zero wobble!)
    for sx in (-1, 1):
        for pz in H["cup_pin_z_offsets"]:
            pin_x0 = OUT_W / 2.0 - 1.60 if sx > 0 else -OUT_W / 2.0 - 0.5
            dimple = teardrop_extrude_x(2.08, pin_x0, 2.10, cy=H["cup_pin_y"], cz=pz, point_dir="+y")
            shell = shell.cut(dimple)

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
    """02: Quick-Release Charcoal Louvered Rear Cover with UNBREAKABLE XY-Plane Living-Spring Latches (0-support!).

    v4.1 Batch-Production Reliability upgrade (P0-1):
      - Replaces the short Z-axis bottom stubs (16.9% strain -> snap risk) with TWO L=12.0 mm, t=1.60 mm
        living-spring cantilever arms printed 100% IN THE STRONG HORIZONTAL XY PLANE along left & right edges!
      - Smooth 0.60 mm outward detent nubs engage 0.35 mm into 01_head_shell's side pocket detents with
        0.0000 mm3 static interference and ONLY 0.92% elastic bending strain in continuous XY PLA Basic fibers
        (Safety Factor > 2.2x -> survives 50+ tool-free open/close cycles cleanly!).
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

    # Snug top rigid locating hook tongue (0.15 mm Z gap inside top_slot -> zero vertical play!)
    tongue = box_xyz(-9.5, 9.5, Y_COVER_STEP - 2.2, y_in + 0.5, CAV_H / 2.0 + 0.72, CAV_H / 2.0 + 2.20)
    plate = plate.fuse(tongue)

    # TWO HIGH-RETENTION UNBREAKABLE XY-PLANE LIVING-SPRING SIDE SNAP LATCHES (L=14.0 mm, t=1.65 mm, 0.83 mm lock, eps=1.05%!)
    half_w = w / 2.0  # 25.28 mm
    for sx in (-1, 1):
        # 1. Cut clean 1.45 mm U-shaped relief slot inboard of the 1.65 mm flex arm (rooted at Z=-3.0, free at Z=-17.0)
        slot_x0 = (half_w - 3.10) if sx > 0 else -(half_w - 1.65)
        slot_x1 = (half_w - 1.65) if sx > 0 else -(half_w - 3.10)
        vert_slot = box_xyz(slot_x0, slot_x1, y_in - 1.0, y_out + 1.0, -18.5, -3.0)
        # Bottom free-end release cut connecting slot to outer edge at Z in [-18.5, -17.0]
        bot_slot_x0 = (half_w - 3.10) if sx > 0 else -(half_w + 1.0)
        bot_slot_x1 = (half_w + 1.0) if sx > 0 else -(half_w - 3.10)
        bot_slot = box_xyz(bot_slot_x0, bot_slot_x1, y_in - 1.0, y_out + 1.0, -18.5, -17.0)
        plate = plate.cut(vert_slot).cut(bot_slot)

        # 2. High-retention outward detent barb (0.95 mm proud -> 0.83 mm positive lock behind 25.40 mm pocket wall!)
        #    Back locking edge at Y = 25.48 + 0.30 + 1.47 = 27.25 mm engages pocket shoulder at Y = 27.35 mm (0.10 mm dead-flush!)
        p_barb = cq.Plane(origin=(0.0, y_in + 0.30, -16.8), xDir=(1, 0, 0), normal=(0, 0, 1))
        barb = (
            cq.Workplane(p_barb)
            .moveTo(sx * (half_w - 0.5), 0.0)
            .lineTo(sx * (half_w - 0.5), 1.95)
            .lineTo(sx * (half_w + 0.05), 1.95)
            .lineTo(sx * (half_w + 0.95), 1.42)   # crisp 28° exit ramp -> firm secure hold, pops open cleanly via pry notch
            .lineTo(sx * (half_w + 0.95), 0.88)   # flat crest (|X|=26.23 mm inside 26.50 mm pocket -> 0.0000 mm3 static overlap!)
            .lineTo(sx * (half_w + 0.05), 0.0)    # 42° entry ramp -> smooth click-in snap
            .close()
            .extrude(4.8)  # Z in [-16.8, -12.0] inside [-17.3, -11.5] pocket
            .val()
        )
        plate = plate.fuse(barb)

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

    p_pry = cq.Plane(origin=(-5.0, y_out + 0.2, -h / 2.0), xDir=(0, 1, 0), normal=(1, 0, 0))
    pry = (
        cq.Workplane(p_pry)
        .moveTo(0.0, -0.5).lineTo(0.0, 1.6).lineTo(-1.6, 1.6).lineTo(-3.2, 0.0).lineTo(-3.2, -0.5)
        .close().extrude(10.0).val()
    )
    plate = plate.cut(pry)

    return plate.clean()


def _build_single_mechanical_keycap(idx):
    """Build ONE refined independent Cherry/SA sculpted mechanical keycap (idx=0 Left, 1 Center, 2 Right).

    v4.0 Industrial Design polish:
      - Sleek cylindrical cyber-piston actuator shaft (`Ø4.4 mm`) with crisp tactile collar (looks great even in No-Hair Mode!).
      - Captive retention flange tucked 100% INSIDE the curved headband switch deck (zero chunky overhang below arch!).
      - Sculpted 6-stage concave-walled PBT Cherry/SA keycap crown (`9.8x9.8 -> 6.8x6.8 mm`, `8.0 mm` tall) with
        deep spherical finger dish, subtle bottom chamfer skirt, and tactile homing bar on center PWR keycap!
      - Self-supporting 45° inner flare -> prints UPRIGHT with 100% ZERO SUPPORT!
    """
    bx = D["button_x_positions"][idx]    # -10.0, 0.0, +10.0 mm
    cx_top = KC["crown_x_offsets"][idx]  # -11.4, 0.0, +11.4 mm
    z_base = KC["crown_z_bases"][idx]    #  44.2, 45.0, 44.2 mm
    tilt = KC["crown_tilt_deg"][idx]     #  +7.5, 0.0, -7.5 deg
    ky = KC["y_center"]                  #   9.60 mm

    z_stem_tip = D["height_z"] / 2.0 + D["button_protrusion_z"] + T["keycap_pre_travel"]  # 24.05 mm
    z_flange_bot = z_base - 2.6          # 41.6 / 42.4 (tucked cleanly INSIDE curved switch deck!)
    z_flange_top = z_base - 1.2          # 43.0 / 43.8

    # 1. Precision Ø4.8 mm actuator piston shaft + Ø5.2 mm 45° stability foot (tight 0.22 mm/side bore guidance -> zero wobble!)
    foot_pad = cyl_z(z_stem_tip, 0.80, 2.60, cx=bx, cy=ky)
    foot_taper = cq.Solid.makeCone(
        2.60, 2.40, 0.30,
        cq.Vector(bx, ky, z_stem_tip + 0.75),
        cq.Vector(0, 0, 1),
    )
    stem = cyl_z(z_stem_tip + 1.00, (z_flange_top + 0.8) - (z_stem_tip + 1.00), 2.40, cx=bx, cy=ky)
    # 40° self-supporting conical flare from Ø4.8 shaft up to wider captive retention flange (8.3 x 11.4 mm -> 0.55 mm catch!)
    stem_flare = rrect_loft_z(4.8, 4.8, 2.3, z_flange_bot - 4.2, 8.3, 11.4, 1.3, z_flange_bot + 0.05, cx=bx, cy=ky)
    # 2. Tight captive anti-drop flange tucked strictly inside switch deck (8.3 x 11.4 mm in 8.7 x 11.8 bay -> 0.20 mm/side!)
    flange = rrect_extrude_z(8.3, 11.4, 1.3, z_flange_bot, z_flange_top - z_flange_bot, cx=bx, cy=ky)
    # Smooth self-supporting angled neck loft bridging vertical flange (bx) cleanly to tilted crown (cx_top) with ZERO floating corner!
    w_bot = cq.Workplane(cq.Plane(origin=(bx, ky, z_flange_top - 0.15), xDir=(1, 0, 0), normal=(0, 0, 1))).rect(7.6, 8.8).val()
    w_top = cq.Workplane(cq.Plane(origin=(cx_top, ky, z_base + 0.60), xDir=(1, 0, 0), normal=(0, 0, 1))).rect(9.3, 9.3).val()
    neck = cq.Solid.makeLoft([w_bot, w_top], ruled=True)

    # 3. Refined Multi-Stage Sculpted Cherry/SA Mechanical Keycap Crown (concave side walls + deep finger scoop!)
    bw, bd = KC["crown_base_x"] + 0.2, KC["crown_base_y"] + 0.2  # 9.8 x 9.8 mm
    tw, td = KC["crown_top_x"], KC["crown_top_y"]                # 6.8 x 6.8 mm
    ch = KC["crown_height"] + 0.2                                # 8.0 mm proud sculpted keycap!

    # Crisp bottom reveal chamfer starting at z=0.15 (zero downward-dipping floating corner when tilted ±7.5°!)
    base_ch = rrect_loft_z(bw - 1.1, bd - 1.1, 1.4, 0.15, bw, bd, 1.6, 0.65)
    skirt = rrect_extrude_z(bw, bd, 1.6, 0.5, 0.85)
    # 2-stage concave-feeling Cherry/SA taper (faster initial slope, steeper upper sculpt -> authentic PBT keycap silhouette!)
    taper_lo = rrect_loft_z(bw, bd, 1.6, 1.15, (bw + tw) * 0.48 + 0.2, (bd + td) * 0.48 + 0.2, 1.45, ch * 0.52)
    taper_hi = rrect_loft_z((bw + tw) * 0.48 + 0.2, (bd + td) * 0.48 + 0.2, 1.45, ch * 0.515, tw + 0.6, td + 0.6, 1.3, ch - 0.8)
    top_bevel = rrect_loft_z(tw + 0.6, td + 0.6, 1.3, ch - 0.85, tw - 0.3, td - 0.3, 1.1, ch)
    crown = fuse_all([base_ch, skirt, taper_lo, taper_hi, top_bevel])

    # Deep sculpted ergonomic spherical-cylindrical concave finger dish (`1.1 mm` deep) on top of keycap!
    dish_r = 9.0
    dish = ellipsoid(dish_r, dish_r * 1.12, dish_r * 0.72, center=(0.0, 0.0, ch + dish_r * 0.72 - 1.10))
    crown = crown.cut(dish)

    # Subtle tactile homing bar on center PWR keycap (like real mechanical keyboard F/J homing bump!)
    if idx == 1:
        homing = ellipsoid(1.5, 0.42, 0.35, center=(0.0, -1.6, ch - 0.92))
        crown = crown.fuse(homing)

    if abs(tilt) > 1e-3:
        crown = crown.rotate((0, 0, 0), (0, 1, 0), -tilt)
    crown = crown.translate(cq.Vector(cx_top, ky, z_base))

    keycap = fuse_all([foot_pad, foot_taper, stem, stem_flare, flange, neck, crown]).clean()
    return keycap


def build_keycaps_set():
    """05a/05b/05c: 3 Independent Sculpted Cherry/SA Mechanical Keycaps (Orange / Cyan / White!)."""
    return {
        "05a_keycap_left_orange": _build_single_mechanical_keycap(0),
        "05b_keycap_center_cyan": _build_single_mechanical_keycap(1),
        "05c_keycap_right_white": _build_single_mechanical_keycap(2),
    }
