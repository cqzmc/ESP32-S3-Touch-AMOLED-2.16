"""Single solid, face-coloured seated body with bottom-load USB tunnel."""
from functools import lru_cache

import cadquery as cq
from common import (
    PARAMS, rrect_extrude_z, rrect_loft_z, pointed_arch_y, shield_neck_prism_z,
    box_xyz, fuse_all, head_to_world,
)
from hoodie import garments, Panel, build_shoe_sole_world, build_shoe_sole_print
from part_head import OUT_H

B = PARAMS["body"]


def _neck():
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

    return fuse_all([collar_flare, tenon_main, tenon_tip, *grip_ribs])


@lru_cache(maxsize=1)
def build_panel():
    pieces = garments()
    body = pieces[0]
    for garment in [*pieces[1:], Panel.solid(_neck())]:
        body = body.combine(garment)
    # Insert the plug straight up through the underside. Only the flexible
    # cable has to turn towards the rear, with the unit off the desk.
    neck_bore = head_to_world(
        rrect_extrude_z(B["cable_bore_x"], B["cable_bore_y"], 3.0,
                        -OUT_H / 2.0 - 46.0, 56.0, cx=0.0, cy=9.0)
    )
    rear_tunnel = pointed_arch_y(
        width_x=B["cable_arch_x"], straight_h=6.8, peak_extra_h=B["cable_arch_z"] - 6.3,
        y0=-5.5, length=48.0, cx=0.0, z0=-0.5,
    )
    floor = box_xyz(-50, 50, -50, 50, -20, 0)
    result = body.combine(Panel.solid(neck_bore.fuse(rear_tunnel).fuse(floor)), remove=True)
    if (len(result.shape.Solids()) != 1 or not result.shape.isValid()
            or result.shape.Volume() < 50000 or result.shape.BoundingBox().zmax < 45):
        raise ValueError(f"Invalid hoodie: {[s.Volume() for s in result.shape.Solids()]}")
    if set(result.colors.values()) != {"white", "cyan"}:
        raise ValueError("Missing hoodie face colours")
    return result


def build_body_seated():
    return build_panel().shape


@lru_cache(maxsize=1)
def build_shoe_soles():
    """Return left & right detachable cyan shoe soles in world assembly coordinates."""
    soles = {
        "07a_shoe_sole_left_cyan": build_shoe_sole_world(-1),
        "07b_shoe_sole_right_cyan": build_shoe_sole_world(1),
    }
    for name, shp in soles.items():
        if len(shp.Solids()) != 1 or not shp.isValid() or shp.Volume() < 400:
            raise ValueError(f"Invalid shoe sole {name}: solids={len(shp.Solids())}, vol={shp.Volume()}")
    return soles


@lru_cache(maxsize=1)
def build_shoe_soles_print():
    """Return symmetric flat-back print-ready shoe soles (`Z_min = 0.0000 mm`, curved dome UP)."""
    p = build_shoe_sole_print()
    return {
        "07a_shoe_sole_left_cyan": p,
        "07b_shoe_sole_right_cyan": p,
    }
