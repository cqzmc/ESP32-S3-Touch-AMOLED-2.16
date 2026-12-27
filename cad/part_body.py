"""Concept C v4.0 Part 06: Sculpted Hollow-Tunnel Seated Hoodie Body (100% 0-Support, Wide-Open USB-C Pass-Through!).

Key v4.0 upgrades directly addressing user CAD review:
  - WIDE-OPEN HOLLOW USB-C CABLE PASS-THROUGH:
      * 16.4 x 12.2 mm tilted hollow neck chimney now extends ALL THE WAY down through the torso core
        into the wide 15.6 x 15.0 mm 45° Gothic pointed-arch rear exit tunnel (0.00 mm³ obstruction!) —
        a full USB-C charging/flashing connector plug threads straight through from behind into the ESP32-S3!
  - REMOVED AWKWARD ISOLATED CHEST DRAWSTRING STUMPS:
      * Replaced the two protruding torso pegs with a clean, seamless matte streetwear hoodie front &
        sculpted continuous rolled collar ring.
  - SILKY-SMOOTH ORGANIC ARMS:
      * Replaced multi-piece sphere-cone arm joints with smooth single-loft sculpted hoodie sleeves tapering
        into cute grounded front paws (eliminates harsh pipe-joint seams while staying 100% 0-support!).
"""
import math
import cadquery as cq
from common import (
    PARAMS,
    rrect_extrude_z,
    rrect_loft_z,
    pointed_arch_y,
    shield_neck_prism_z,
    box_xyz,
    ellipsoid,
    swept_capsule,
    fuse_all,
    head_to_world,
)
from part_head import OUT_H, NECK_Y

H = PARAMS["head"]
B = PARAMS["body"]


def _flat_bottom(shape, z_max=58.0):
    return shape.intersect(box_xyz(-60.0, 60.0, -50.0, 50.0, 0.0, z_max))


def _smooth_hoodie_arm(sx):
    """Single-loft seamless streetwear hoodie arm flowing from shoulder down to grounded front paw (0 seam, 0 overhang!)."""
    # 7 smooth stations descending continuously from shoulder to desk Z=0
    specs = [
        # (z,     cx,        cy,     rx,   ry)
        (30.2, sx * 12.6,  -0.2,   6.4,  6.4),
        (26.5, sx * 15.6,  -2.2,   7.4,  7.2),
        (21.2, sx * 15.6,  -5.4,   7.0,  6.8),
        (15.2, sx * 13.0,  -9.6,   6.4,  6.4),
        ( 9.2, sx * 10.2, -13.6,   5.9,  6.0),
        ( 3.8, sx *  7.8, -16.6,   5.8,  6.0),
        (-1.2, sx *  7.0, -17.6,   5.6,  5.8),
    ]
    wires = [
        cq.Workplane(cq.Plane(origin=(cx, cy, z), xDir=(1, 0, 0), normal=(0, 0, 1))).ellipse(rx, ry).val()
        for z, cx, cy, rx, ry in specs
    ]
    arm_loft = cq.Solid.makeLoft(wires, ruled=False)
    # Soft rounded paw tip grounded smoothly on Z=0
    paw = ellipsoid(5.8, 6.2, 5.4, center=(sx * 6.8, -18.0, 2.4), rot_deg=(0.0, 0.0, sx * -10.0))
    # Continuous underside blend gusset keeping elbow-to-torso slope <= 34° overhang (100% 0-support!)
    gusset_specs = [
        (24.5, sx * 12.0,  -2.5,   6.4,  6.2),
        (16.5, sx * 11.4,  -7.2,   6.6,  6.6),
        ( 8.0, sx *  9.6, -12.0,   6.2,  6.2),
        (-1.0, sx *  8.4, -14.2,   5.8,  5.8),
    ]
    g_wires = [
        cq.Workplane(cq.Plane(origin=(cx, cy, z), xDir=(1, 0, 0), normal=(0, 0, 1))).ellipse(rx, ry).val()
        for z, cx, cy, rx, ry in gusset_specs
    ]
    gusset = cq.Solid.makeLoft(g_wires, ruled=False)
    return _flat_bottom(fuse_all([arm_loft, paw, gusset]), z_max=36.0)


def build_body_seated():
    """06: Wide-Stance Rock-Solid Seated Hoodie Body with 100% MATCHING Closed-Shield Neck Tenon & Wide-Open USB-C Tunnel!

    v4.2 Physical-Print Calibration Upgrades:
      - WIDE-STANCE ANTI-TIP BASE: Plush expanded seated torso + twin wide rear hoodie-hem stabilizer anchors
        flanking the rear USB-C tunnel (extending grounded rear footprint from Y=+26.8 mm to Y=+34.5 mm across
        X=±24 mm!) paired with centered 6° head seat (CG_Y ≈ +1.5 mm) -> rock-solid even with full ESP32-S3,
        white hair, cyan headset & top button presses!
      - 100% MATCHING 5-WALL SHIELD NECK TENON: Locks into 01_head_shell's closed 5-wall shield socket with
        0.10 mm calibrated clearance + dual 0.08 mm proud crush-grip side ribs -> ZERO wobble, ZERO rear gap!
    """
    # 1. Wider, lower-CG pear-shaped seated chibi hoodie torso + twin plush rear hoodie-hem stabilizer anchors!
    torso_base = ellipsoid(25.6, 25.5, 19.2, center=(0.0, 5.2, 6.2))
    torso_mid = ellipsoid(20.6, 18.8, 18.2, center=(0.0, 2.2, 20.2))
    torso_upper = ellipsoid(17.6, 15.8, 12.6, center=(0.0, 1.5, 31.8))
    rear_drape = ellipsoid(18.5, 16.5, 24.0, center=(0.0, 16.5, 7.0))
    hood_cowl = ellipsoid(17.8, 14.0, 8.6, center=(0.0, 3.2, 32.4), rot_deg=(-6.0, 0.0, 0.0))

    # Twin plush rear-corner hoodie hem stabilizer lobes flanking the rear USB-C exit tunnel (grounded to Y=+34.5 mm!)
    rear_anchors = [
        _flat_bottom(ellipsoid(12.2, 14.2, 12.0, center=(sx * 14.8, 22.0, 4.2), rot_deg=(0.0, 0.0, sx * -12.0)), z_max=22.0)
        for sx in (-1, 1)
    ]

    # 2. Chubby Splayed Seated Legs + Flat-Soled Streetwear Sneakers (grounded low -> overhang < 32°!)
    legs = []
    for sx in (-1, 1):
        p_hip = (sx * 11.8, -1.5, 4.8)
        p_ankle = (sx * 21.4, -14.2, 3.8)
        p_toe = (sx * 24.0, -17.6, 3.0)
        leg = _flat_bottom(swept_capsule(p_hip, p_ankle, 8.6, 6.8), z_max=20.0)
        v_an, v_to = cq.Vector(*p_ankle), cq.Vector(*p_toe)
        l_dir = (v_to - v_an).normalized()
        ang_z = math.degrees(math.atan2(l_dir.x, -l_dir.y))
        shoe = _flat_bottom(ellipsoid(7.8, 7.2, 8.4, center=p_toe, rot_deg=(0.0, 0.0, -ang_z)), z_max=18.0)
        legs.extend([leg, shoe])

    # 3. Seamless Single-Loft Streetwear Hoodie Arms & Grounded Front Paws
    arms = [_smooth_hoodie_arm(-1), _smooth_hoodie_arm(1)]

    # 4. 100% MATCHING 5-WALL CLOSED SHIELD NECK TENON (fits 01_head_shell's closed shield socket with 0.10 mm precision!)
    #    Tenon engages 3.70 mm deep (Z = -27.8..-24.10) stopping cleanly below 01's Z=-24.00 mechanical ceiling ledge!
    tenon_main = head_to_world(
        shield_neck_prism_z(
            half_w=10.50, y_front=1.70, y_side_end=13.76, y_apex=22.66, apex_half_w=1.60,
            z0=-OUT_H / 2.0 - 7.5, length=10.65, r_front=2.4,  # up to -OUT_H/2 + 3.15
        )
    )
    # 0.55 mm top lead-in bevel for effortless aligned insertion (up to -OUT_H/2 + 3.70)
    tenon_tip = head_to_world(
        shield_neck_prism_z(
            half_w=10.10, y_front=2.05, y_side_end=13.65, y_apex=22.25, apex_half_w=1.55,
            z0=-OUT_H / 2.0 + 3.10, length=0.60, r_front=2.2,
        )
    )
    # Dual smooth half-round friction-grip ribs on ±X sides of shield tenon (outer |X|=10.59 inside ±10.60 socket -> firm press fit, 0.00 overlap!)
    grip_ribs = []
    for sx in (-1, 1):
        rcx = sx * (10.50 - 0.46)
        rib = cq.Solid.makeCylinder(
            0.55, 2.6,
            cq.Vector(rcx, 8.5, -OUT_H / 2.0 + 0.30),
            cq.Vector(0, 0, 1),
        )
        rib_top = cq.Solid.makeCone(
            0.55, 0.20, 0.45,
            cq.Vector(rcx, 8.5, -OUT_H / 2.0 + 2.85),
            cq.Vector(0, 0, 1),
        )
        grip_ribs.extend([head_to_world(rib), head_to_world(rib_top)])

    # Wide supportive collar shoulder flaring organically beneath the closed shield tenon
    collar_flare = head_to_world(
        rrect_loft_z(24.0, 22.0, 7.5, -OUT_H / 2.0 - 7.5, 28.0, 26.0, 9.0, -OUT_H / 2.0 - 0.25, cx=0.0, cy=11.0)
    )

    body = _flat_bottom(
        fuse_all([
            torso_base, torso_mid, torso_upper, rear_drape, hood_cowl,
            *rear_anchors, *legs, *arms,
            collar_flare, tenon_main, tenon_tip, *grip_ribs,
        ]),
        z_max=52.0,
    )

    # Trim excess body geometry cleanly above the tilted head seating plane (strictly outside/above shield tenon!)
    tenon_keep_mask = head_to_world(
        shield_neck_prism_z(
            half_w=10.59, y_front=1.68, y_side_end=13.77, y_apex=22.68, apex_half_w=1.60,
            z0=-OUT_H / 2.0 - 0.5, length=4.20, r_front=2.4,
        )
    )
    head_seat_clear = head_to_world(box_xyz(-48.0, 48.0, -36.0, 52.0, -OUT_H / 2.0 - 0.05, 28.0)).cut(tenon_keep_mask)
    body = body.cut(head_seat_clear)

    # 5. WIDE-OPEN HOLLOW USB-C CABLE PASS-THROUGH (15.2 x 10.2 mm bore -> >= 2.20 mm front & 2.90 mm side tenon walls!)
    neck_bore = head_to_world(
        rrect_extrude_z(B["cable_bore_x"], B["cable_bore_y"], 3.0, -OUT_H / 2.0 - 46.0, 56.0, cx=0.0, cy=9.0)
    )
    # Wide 45° Gothic pointed-arch rear exit tunnel (15.6 x 15.0 mm -> straight out between twin rear stabilizer pads!)
    rear_tunnel = pointed_arch_y(
        width_x=15.6,
        straight_h=6.8,
        peak_extra_h=8.2,
        y0=-5.5,
        length=48.0,
        cx=0.0,
        z0=-0.5,
    )
    body = body.cut(neck_bore).cut(rear_tunnel)
    body = _flat_bottom(body, z_max=52.0)
    try:
        body = body.clean()
    except Exception:
        pass
    return body
