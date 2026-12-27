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
    """06: One-Piece Sculpted Seated Hoodie Body with WIDE-OPEN Hollow USB-C Chimney & Rear Exit (100% 0-Support!)."""
    # 1. Clean pear-shaped seated chibi hoodie torso + cozy smooth rolled hood cowl (no isolated drawstring stumps!)
    torso_base = ellipsoid(23.2, 22.2, 18.8, center=(0.0, 4.2, 6.5))
    torso_mid = ellipsoid(19.6, 17.8, 17.8, center=(0.0, 2.5, 20.2))
    torso_upper = ellipsoid(17.0, 15.0, 12.2, center=(0.0, 2.2, 31.8))
    rear_drape = ellipsoid(15.2, 12.6, 23.2, center=(0.0, 14.8, 7.0))
    hood_cowl = ellipsoid(17.0, 13.0, 8.2, center=(0.0, 4.8, 32.2), rot_deg=(-10.0, 0.0, 0.0))

    # 2. Chubby Splayed Seated Legs + Flat-Soled Streetwear Sneakers (grounded low -> overhang < 32°!)
    legs = []
    for sx in (-1, 1):
        p_hip = (sx * 11.2, -1.2, 4.8)
        p_ankle = (sx * 20.6, -13.6, 3.8)
        p_toe = (sx * 23.0, -16.8, 3.0)
        leg = _flat_bottom(swept_capsule(p_hip, p_ankle, 8.4, 6.6), z_max=20.0)
        v_an, v_to = cq.Vector(*p_ankle), cq.Vector(*p_toe)
        l_dir = (v_to - v_an).normalized()
        ang_z = math.degrees(math.atan2(l_dir.x, -l_dir.y))
        shoe = _flat_bottom(ellipsoid(7.5, 6.9, 8.2, center=p_toe, rot_deg=(0.0, 0.0, -ang_z)), z_max=18.0)
        legs.extend([leg, shoe])

    # 3. Seamless Single-Loft Streetwear Hoodie Arms & Grounded Front Paws
    arms = [_smooth_hoodie_arm(-1), _smooth_hoodie_arm(1)]

    # 4. Sturdy 10°-Tilted Hollow Oval Neck Tenon (v4.1 P1-1: snug 0.15 mm/side fit + friction retention ribs + 2.15 mm walls!)
    tx, ty = B["neck_tenon_x"], B["neck_tenon_y"]  # 22.1 x 16.1 mm (0.15 mm/side snug damping fit in 22.4 x 16.4 socket!)
    tenon_base = head_to_world(rrect_extrude_z(tx, ty, 6.2, -OUT_H / 2.0 - 7.5, 10.7, cx=0.0, cy=NECK_Y))
    tenon_top = head_to_world(
        rrect_loft_z(tx, ty, 6.2, -OUT_H / 2.0 + 3.2, tx - 1.8, ty - 1.8, 5.3, -OUT_H / 2.0 + 4.2, cx=0.0, cy=NECK_Y)
    )
    # 2 smooth half-round friction-grip ribs on ±X sides of tenon (outer X=±11.17 inside ±11.20 socket -> 0 overlap, 0 sliver!)
    grip_ribs = []
    for sx in (-1, 1):
        rcx = sx * (tx / 2.0 - 0.43)
        rib = cq.Solid.makeCylinder(
            0.55, 2.8,
            cq.Vector(rcx, NECK_Y, -OUT_H / 2.0 + 0.3),
            cq.Vector(0, 0, 1),
        )
        rib_top = cq.Solid.makeCone(
            0.55, 0.20, 0.5,
            cq.Vector(rcx, NECK_Y, -OUT_H / 2.0 + 3.05),
            cq.Vector(0, 0, 1),
        )
        grip_ribs.extend([head_to_world(rib), head_to_world(rib_top)])
    collar_flare = head_to_world(
        rrect_loft_z(21.6, 16.6, 6.6, -OUT_H / 2.0 - 7.5, 27.6, 22.4, 8.5, -OUT_H / 2.0 - 0.25, cx=0.0, cy=NECK_Y)
    )

    body = _flat_bottom(
        fuse_all([
            torso_base, torso_mid, torso_upper, rear_drape, hood_cowl,
            *legs, *arms,
            collar_flare, tenon_base, tenon_top, *grip_ribs,
        ]),
        z_max=52.0,
    )

    # Trim excess body geometry cleanly above the tilted head seating plane (outside neck tenon!)
    head_seat_clear = head_to_world(box_xyz(-38.0, 38.0, -24.0, 42.0, -OUT_H / 2.0 - 0.15, 22.0)).cut(
        head_to_world(rrect_extrude_z(tx + 0.25, ty + 0.15, 6.2, -OUT_H / 2.0 - 1.0, 8.5, cx=0.0, cy=NECK_Y))
    )
    body = body.cut(head_seat_clear)

    # 5. TRUE WIDE-OPEN HOLLOW USB-C CABLE PASS-THROUGH (R3.2 bore corners + 1.95 mm front / 2.35 mm back tenon walls!)
    # Tilted neck chimney goes ALL THE WAY from above neck top down to world Z ≈ -4 mm (0% blockage at bottom!)
    neck_bore = head_to_world(
        rrect_extrude_z(B["cable_bore_x"], B["cable_bore_y"], 3.2, -OUT_H / 2.0 - 46.0, 56.0, cx=0.0, cy=NECK_Y - 0.20)
    )
    # Wide central lower chamber connecting vertical neck chimney smoothly into the rear 45° Gothic arch exit!
    # Vertical chamber with 45° pointed roof along +Y -> ZERO flat ceiling overhang!
    rear_tunnel = pointed_arch_y(
        width_x=15.6,               # 15.6 mm wide -> fits ANY overmolded USB-C plug head (typ. 11-13 mm) with ease!
        straight_h=6.8,
        peak_extra_h=8.2,           # 45° pointed Gothic roof peaking cleanly at Z = 14.5 mm -> ZERO overhang!
        y0=-4.5,                    # starts cleanly forward of neck chimney bottom so elbow turn is wide open!
        length=40.0,
        cx=0.0,
        z0=-0.5,
    )
    # Clean rear vertical cable-guide slot integrated into rear hoodie drape (Z=13.5..25.5, holds cable neatly!)
    spine_slot = box_xyz(-2.5, 2.5, 20.5, 34.0, 13.5, 25.5)

    body = body.cut(neck_bore).cut(rear_tunnel).cut(spine_slot)
    body = _flat_bottom(body, z_max=52.0)
    try:
        body = body.clean()
    except Exception:
        pass
    return body
