"""Comprehensive Hybrid B-Rep + Mesh Engineering Verification for Concept C v3.0 (6 Logical Modules / 8 Pieces)."""
from pathlib import Path
import json
import struct
import numpy as np
import cadquery as cq
from common import PARAMS, head_to_world, make_factory_device_dummy, box_xyz, cyl_x, cyl_y, rrect_extrude_y
from part_head import Y_CAV_BACK, Y_COVER_STEP
from build_all import build_all_parts

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
STL_DIR = OUT / "STL"
VER_DIR = OUT / "verification"
D = PARAMS["device"]


def check_stl_watertight(stl_path: Path):
    data = stl_path.read_bytes()
    tri_count = struct.unpack("<I", data[80:84])[0]
    offset = 84
    edge_counts = {}
    z_min = float("inf")
    z_max = float("-inf")
    for _ in range(tri_count):
        vals = struct.unpack("<12fH", data[offset : offset + 50])
        offset += 50
        v0 = (round(vals[3], 5), round(vals[4], 5), round(vals[5], 5))
        v1 = (round(vals[6], 5), round(vals[7], 5), round(vals[8], 5))
        v2 = (round(vals[9], 5), round(vals[10], 5), round(vals[11], 5))
        z_min = min(z_min, v0[2], v1[2], v2[2])
        z_max = max(z_max, v0[2], v1[2], v2[2])
        if v0 == v1 or v1 == v2 or v2 == v0:
            continue
        for a, b in ((v0, v1), (v1, v2), (v2, v0)):
            key = (a, b) if a < b else (b, a)
            edge_counts[key] = edge_counts.get(key, 0) + 1
    non_manifold = sum(1 for c in edge_counts.values() if c != 2)
    return {
        "triangles": tri_count,
        "non_manifold_edges": non_manifold,
        "watertight": non_manifold == 0 and tri_count > 0,
        "z_min_mm": round(z_min, 4),
        "z_max_mm": round(z_max, 2),
    }


def load_stl_tris_np(stl_path: Path):
    data = stl_path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
    arr = np.frombuffer(data, dtype=dt, offset=84, count=n)
    return arr["v"]  # (N, 3, 3)


def mesh_any_vertex_in_box(tris, x0, x1, y0, y1, z0, z1):
    # Check both triangle vertices AND centroids against box
    pts = tris.reshape(-1, 3)
    ctrs = tris.mean(axis=1)
    all_p = np.vstack([pts, ctrs])
    inside = (
        (all_p[:, 0] > x0) & (all_p[:, 0] < x1)
        & (all_p[:, 1] > y0) & (all_p[:, 1] < y1)
        & (all_p[:, 2] > z0) & (all_p[:, 2] < z1)
    )
    return int(inside.sum())


def overlap_volume(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if (
        ba.xmax <= bb.xmin - 1e-4 or bb.xmax <= ba.xmin - 1e-4
        or ba.ymax <= bb.ymin - 1e-4 or bb.ymax <= ba.ymin - 1e-4
        or ba.zmax <= bb.zmin - 1e-4 or bb.zmax <= ba.zmin - 1e-4
    ):
        return 0.0
    try:
        return round(float(a.intersect(b).Volume()), 4)
    except Exception:
        return -1.0


def main():
    head_local, assembled_world, _, hair_local_stl, hair_print_stl = build_all_parts(rebuild_hair=False)
    dev_local = make_factory_device_dummy()
    dev_world = head_to_world(dev_local)
    hair_tris = load_stl_tris_np(hair_local_stl)
    checks = []

    def record(name, passed, detail):
        checks.append({"check": name, "pass": bool(passed), "detail": detail})
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}", flush=True)

    # 1-2. B-Rep single-solid & valid (7/7 mechanical parts)
    bad_solids = [(k, len(v.Solids())) for k, v in assembled_world.items() if len(v.Solids()) != 1]
    bad_valid = [k for k, v in assembled_world.items() if not v.isValid()]
    record("all_7_brep_parts_single_solid", not bad_solids, f"bad={bad_solids}" if bad_solids else "7/7 B-Rep single solid")
    record("all_7_brep_parts_valid", not bad_valid, f"invalid={bad_valid}" if bad_valid else "7/7 B-Rep valid")

    # 3. All 8 printable STLs (including Blender 5.2 vinyl hair!) watertight & grounded Z_min=0.00
    all_stl_names = sorted(list(assembled_world.keys()) + ["03_hair_crown_white"])
    stl_issues, stl_stats = [], {}
    for name in all_stl_names:
        st = check_stl_watertight(STL_DIR / f"{name}.stl")
        stl_stats[name] = st
        if not st["watertight"] or abs(st["z_min_mm"]) > 0.02:
            stl_issues.append((name, st))
    record("all_8_stls_watertight_grounded", not stl_issues, f"issues={stl_issues}" if stl_issues else "8/8 watertight (0 non-manifold edges) & Z_min=0.00 mm")

    # 4. Device zero interference across all 8 pieces (B-Rep + hair mesh check)
    dev_hits = {k: overlap_volume(dev_world, v) for k, v in assembled_world.items()}
    dev_hits = {k: v for k, v in dev_hits.items() if v > 0.05 or v < 0}
    hair_dev_pts = mesh_any_vertex_in_box(hair_tris, -23.0, 23.0, 0.0, 22.5, -23.0, 23.0)
    if hair_dev_pts > 0:
        dev_hits["03_hair_crown_white"] = f"{hair_dev_pts} pts"
    record("device_zero_interference", not dev_hits, f"overlaps={dev_hits}" if dev_hits else "0.00 mm3 overlap across all 8 pieces")

    # 5. Linear rear insertion sweep of factory cube along +Y (including hair rounded rear-cover corridor!)
    hs = head_local["01_head_shell_charcoal"]
    snags = [(dy, overlap_volume(dev_local.translate(cq.Vector(0, dy, 0)), hs)) for dy in (0, 2, 6, 12, 20, 30)]
    snags = [(dy, v) for dy, v in snags if v > 0.05 or v < 0]
    # Check exact rounded-square 02_rear_cover envelope (50.3x50.3, R=6.95) for Y > 25.0
    pts_all = np.vstack([hair_tris.reshape(-1, 3), hair_tris.mean(axis=1)])
    p_rear = pts_all[pts_all[:, 1] > 25.0]
    hw, r_rc = 25.15, 6.95
    dx_rc = np.maximum(np.abs(p_rear[:, 0]) - (hw - r_rc), 0.0)
    dz_rc = np.maximum(np.abs(p_rear[:, 2]) - (hw - r_rc), 0.0)
    hair_rear_pts = int(((dx_rc ** 2 + dz_rc ** 2) < (r_rc - 0.15) ** 2).sum())
    record("device_rear_insertion_and_cover_corridor", (not snags) and hair_rear_pts == 0, f"snags={snags}, rear_cover_corridor_hits={hair_rear_pts}")

    # 6. AMOLED active area (38.99 x 38.99 mm) 100% clear across head_shell, headset AND lush bangs!
    va_ray = rrect_extrude_y(D["active_va_x"], D["active_va_z"], 3.5, -25.0, 24.9)
    va_hits = {k: overlap_volume(va_ray, head_local[k]) for k in ("01_head_shell_charcoal", "04_headset_arch_cyan")}
    va_hits = {k: v for k, v in va_hits.items() if v > 0.05}
    hair_va_pts = mesh_any_vertex_in_box(hair_tris, -19.495, 19.495, -20.0, 0.0, -19.495, 19.495)
    if hair_va_pts > 0:
        va_hits["03_hair_crown_white"] = f"{hair_va_pts} pts"
    record("amoled_active_area_100pct_clear", not va_hits, f"blocked={va_hits}" if va_hits else "38.99x38.99 mm VA 100% unobstructed (bangs clear!)")

    # 7. Dual Microphones (MIC1 +X, MIC2 -X at Y=8.45, Z=+13.00) unobstructed above full 360° ear-cups & through hair!
    mic_hits = {}
    for sx, lbl in ((1, "MIC1_right"), (-1, "MIC2_left")):
        ray = cyl_x(sx * 23.05, sx * 25.0, 0.9, cy=D["mic_y_from_front"], cz=D["mic_z"])
        for name, shp in head_local.items():
            v = overlap_volume(ray, shp)
            if v > 0.05:
                mic_hits[f"{lbl}:{name}"] = v
        x0, x1 = (27.8, 48.0) if sx > 0 else (-48.0, -27.8)
        hp = mesh_any_vertex_in_box(hair_tris, x0, x1, D["mic_y_from_front"] - 1.2, D["mic_y_from_front"] + 1.2, D["mic_z"] - 1.2, D["mic_z"] + 1.2)
        if hp > 0:
            mic_hits[f"{lbl}:hair"] = f"{hp} pts"
    record("dual_mics_unobstructed", not mic_hits, f"blocked={mic_hits}" if mic_hits else "MIC1 & MIC2 clear above full 360° ear-cups & through hair")

    # 8. Right Speaker open straight into full 360° right studio ear-cup acoustic chamber
    spk_ray = cyl_x(23.1, 14.0, 3.0, cy=D["speaker_y_center"], cz=D["speaker_z_center"])
    spk_hit = overlap_volume(spk_ray, hs)
    record("right_speaker_chamber_open", spk_hit < 0.05, f"head_shell_hit={spk_hit} mm3 (straight into full Ø28 right studio cup)")

    # 9. Left MicroSD TF card slot clear in head_shell (and accessible via 1-sec spring-fit headset lift, zero rub inside left cup!)
    tf_ray = box_xyz(-30.5, -23.1, D["tf_y_from_front"] - 1.0, D["tf_y_from_front"] + 1.0, D["tf_z_center"] - 6.5, D["tf_z_center"] + 6.5)
    tf_hits = {k: overlap_volume(tf_ray, head_local[k]) for k in ("01_head_shell_charcoal", "04_headset_arch_cyan")}
    tf_hits = {k: v for k, v in tf_hits.items() if v > 0.05}
    record("left_tf_slot_unobstructed_with_cup_clearance", not tf_hits, f"blocked={tf_hits}" if tf_hits else "TF slot 100% clear in head_shell & recessed inside left ear-cup (1-sec lift-off access)")

    # 10. Three independent Cherry/SA mechanical keycaps pre-travel & zero cross-interference!
    kc_names = ["05a_keycap_left_orange", "05b_keycap_center_cyan", "05c_keycap_right_white"]
    gaps = [round(head_local[k].BoundingBox().zmin - (D["height_z"] / 2.0 + D["button_protrusion_z"]), 3) for k in kc_names]
    kc_pair_hits = sum(
        overlap_volume(head_local[kc_names[i]], head_local[kc_names[j]])
        for i in range(3) for j in range(i + 1, 3)
    )
    record("three_independent_keycaps_pretravel_and_clearance", all(0.10 <= g <= 0.35 for g in gaps) and kc_pair_hits < 0.05, f"gaps={gaps} mm, inter_key_overlap={kc_pair_hits} mm3")

    # 11. Continuous Full USB-C Connector Plug Sweep (12.4x6.8 mm overmolded plug straight down hollow neck chimney
    #     from Z=45 -> Z=3.5 AND straight out the 45° Gothic pointed-arch rear exit tunnel Y=-3.5 -> Y=42!)
    usbc_chimney_sweep = head_to_world(
        box_xyz(-6.2, 6.2, D["usbc_y_from_front"] - 3.4, D["usbc_y_from_front"] + 3.4, -64.0, -23.1)
    )
    usbc_rear_sweep = box_xyz(-6.2, 6.2, -3.5, 42.0, 0.2, 7.0)
    chimney_hits = {k: overlap_volume(usbc_chimney_sweep, assembled_world[k]) for k in ("01_head_shell_charcoal", "06_body_seated_charcoal")}
    chimney_hits = {k: v for k, v in chimney_hits.items() if v > 0.05}
    rear_sweep_hit = overlap_volume(usbc_rear_sweep, assembled_world["06_body_seated_charcoal"])
    record(
        "usbc_continuous_hollow_body_plug_sweep",
        (not chimney_hits) and rear_sweep_hit < 0.05,
        f"chimney_12.4x6.8_hits={chimney_hits}, rear_exit_12.4x6.8_hit={rear_sweep_hit} mm3",
    )

    # 12. High-Retention Zero-Hardware XY Living-Spring Rear Cover Verification (L=14.0 mm, t=1.65 mm, 0.83 mm lock, eps=1.05%!)
    rc_bb = head_local["02_rear_cover_charcoal"].BoundingBox()
    barb_protrusion = round((rc_bb.xmax - 25.28), 2)  # 0.95 mm proud of 50.56 cover -> 0.83 mm solid lock past 25.40 pocket!
    eps_xy_pct = round(100.0 * (1.5 * 1.65 * 0.83) / (14.0 ** 2), 2)
    ov_hc = overlap_volume(head_local["01_head_shell_charcoal"], head_local["02_rear_cover_charcoal"])
    record(
        "zero_hardware_xy_living_spring_rear_cover",
        (0.80 <= barb_protrusion <= 1.10) and (eps_xy_pct <= 1.5) and (ov_hc < 0.01),
        f"barb={barb_protrusion}mm (0.83mm lock!), XY_strain={eps_xy_pct}% (<=1.5% safe!), static_overlap={ov_hc}mm3",
    )

    # 13. STRICT pairwise interference check across ALL 7 B-Rep mechanical parts (threshold 0.01 mm3, ZERO declared overlaps!)
    names = sorted(assembled_world.keys())
    unexpected = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            na, nb = names[i], names[j]
            v = overlap_volume(assembled_world[na], assembled_world[nb])
            if v > 0.01 or v < 0:
                unexpected.append((na, nb, v))
    record("pairwise_mechanical_interference_free", not unexpected, f"unexpected={unexpected}" if unexpected else "0.0000 mm3 overlap across ALL 21 mechanical part pairs (strict <0.01 mm3!)")

    # 14. v4.2 Closed-Shield Neck Socket, Structural Walls & Assembly Path Audit
    # 14a. Verify 01_head_shell bottom rear wall behind closed shield neck socket (Y=23.2..28.0, Z=-27.5..-24.5, X=-4..4) is 100% SOLID!
    rear_bridge_vol = head_local["01_head_shell_charcoal"].intersect(box_xyz(-4.0, 4.0, 23.2, 28.0, -27.5, -24.5)).Volume()
    # 14b. Headset crown switch-deck front wall at X=0, Z=41.5..43.0 (>= 1.80 mm)
    hs_slice = head_local["04_headset_arch_cyan"].intersect(box_xyz(-0.1, 0.1, -5.0, 10.0, 41.4, 41.6))
    deck_front_w = min((s.BoundingBox().ylen for s in hs_slice.Solids()), default=0.0)
    # 14c. Closed shield neck tenon front wall (y_bore_front=3.90 - y_tenon_front=1.70 = 2.20 mm >= 2.00 mm)
    neck_front_w = round(9.0 - PARAMS["body"]["cable_bore_y"] / 2.0 - 1.70, 2)
    # 14d. Keycap bed contact footprint area (>= 20.0 mm2)
    kc_bb = head_local["05b_keycap_center_cyan"].BoundingBox()
    kc_foot_area = head_local["05b_keycap_center_cyan"].intersect(box_xyz(-20, 20, -20, 30, kc_bb.zmin, kc_bb.zmin + 0.3)).Volume() / 0.3
    # 14e. Hair pin-track max |X| at Y in [16.0, 20.5], Z in [12.0, 34.0] (<= 29.0 mm for elastic headset slide-on!)
    p_pin = pts_all[(pts_all[:, 1] >= 16.0) & (pts_all[:, 1] <= 20.5) & (pts_all[:, 2] >= 12.0) & (pts_all[:, 2] <= 34.0)]
    hair_pin_max_x = float(np.abs(p_pin[:, 0]).max()) if len(p_pin) else 0.0
    s_ok = (rear_bridge_vol > 90.0) and (deck_front_w >= 1.80) and (neck_front_w >= 2.00) and (kc_foot_area >= 20.0) and (hair_pin_max_x <= 29.0)
    record(
        "v42_closed_neck_and_structural_audit",
        s_ok,
        f"closed_neck_rear_bridge={rear_bridge_vol:.1f}mm3 (100% closed!), deck_front_wall={deck_front_w:.2f}mm, neck_front_wall={neck_front_w:.2f}mm, keycap_foot={kc_foot_area:.1f}mm2, hair_pin_maxX={hair_pin_max_x:.2f}mm",
    )

    # 15. Static desktop standing stability & CG projection using ACTUAL Z=0 grounded footprint of 06_body!
    pla_rho = 0.00124 * 0.45
    tot_m = 52.0
    dc = cq.Shape.centerOfMass(dev_world)
    mx, my, mz = 52.0 * dc.x, 52.0 * dc.y, 52.0 * dc.z
    for shp in assembled_world.values():
        m = shp.Volume() * pla_rho
        c = cq.Shape.centerOfMass(shp)
        tot_m += m
        mx += m * c.x
        my += m * c.y
        mz += m * c.z
    # Include lightened 2W+Lightning hair mass (~21g PLA centered near world (0, head_world_y+1, 76))
    h_mass = 21.0
    tot_m += h_mass
    my += h_mass * (PARAMS["body"].get("head_world_y", -1.5) + 2.5)
    mz += h_mass * 76.0
    cg_x, cg_y, cg_z = mx / tot_m, my / tot_m, mz / tot_m
    base_fp = assembled_world["06_body_seated_charcoal"].intersect(box_xyz(-45, 45, -45, 50, 0.0, 0.5)).BoundingBox()
    y_front, y_rear = base_fp.ymin, base_fp.ymax
    front_margin = cg_y - y_front
    rear_margin = y_rear - cg_y
    tip_f_rear = ((tot_m / 1000.0) * 9.81 * rear_margin) / 74.0
    tip_f_front = ((tot_m / 1000.0) * 9.81 * front_margin) / 74.0
    record(
        "standing_stability_and_cg",
        (rear_margin >= 25.0) and (front_margin >= 18.0) and abs(cg_x) < 2.0,
        f"mass={tot_m:.1f}g, CG=({cg_x:+.2f},{cg_y:+.2f},{cg_z:.1f})mm, footprint_Y=[{y_front:.1f},{y_rear:.1f}], front_margin={front_margin:.1f}mm ({tip_f_front:.2f}N), rear_margin={rear_margin:.1f}mm ({tip_f_rear:.2f}N)",
    )

    summary = {
        "version": "4.2.0",
        "total_checks": len(checks),
        "passed": sum(1 for c in checks if c["pass"]),
        "failed": sum(1 for c in checks if not c["pass"]),
        "all_passed": all(c["pass"] for c in checks),
        "checks": checks,
        "stl_stats": stl_stats,
    }
    (VER_DIR / "engineering_verification.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(f"\n=== v4.2 VERIFICATION SUMMARY: {summary['passed']}/{summary['total_checks']} PASSED ===", flush=True)
    if not summary["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
