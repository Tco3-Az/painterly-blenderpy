"""Section 2.4, 4.8, 8: Floating elements for the ONLY 3 allowed gravity exceptions
(plus F6 continuation/acceleration & macro accents):
  Float ①: F3 Beat 0-2 (frames 66-77) — single white petal hovering ~16cm ahead of macro lens.
  Float ②: F5 Beat 8-12 (frames 221-244) — 35-55 moonlit-blue ink drops + ~14 white petals rising in clusters.
  Float ③: F5 Beat 12-14.5 (frames 244-258) — 4-5 very close ink drops + 1 petal sweeping past lens (5-20cm).
  F6 (frames 266-354): Continuation & 3x acceleration of ink drops (60 -> ~230), freezing at Beat 12-16!
Strict rules:
  - Grass & dirt NEVER float.
  - Ink drops are solid moonlit blue (#24397A, slightly lifted in night sky for visibility like paper in dark),
    darker edge, NEVER glowing, NEVER halo, NEVER star-shaped!
  - Always clustered (varied density, near=large, far=small) — never uniform rain!
"""
import math
import numpy as np
import terrain_math as tm


def _generate_f5_floaters_base():
    """Deterministic clustered 3D origins & speeds for Float ② (F5 Beat 8-12) and Float ③ (Beat 12-14.5)."""
    rng = np.random.default_rng(55002026)
    cam_base = np.array([0.0, 0.60, float(tm.terrain_height(0.0, 0.60)) + 0.25], dtype=np.float64)

    items = []
    # Float ②: 5 distinct organic clusters rising into F5's upward view (pitch ~68-74 deg, yaw ~22-40 deg)
    # Camera looks along roughly (+0.32, +0.18, +0.93).
    # Place clusters at varied distances (0.9m to 5.5m) around the viewing cone so near are large & far are small!
    clusters = [
        # (center_offset_from_cam_xyz, spread_xy, spread_z, n_ink, n_petal, size_scale)
        (( 0.45,  0.30, 1.35), 0.38, 0.45, 11, 3, 1.15),  # prominent mid-near cluster (upper-left/center)
        (( 0.95,  0.55, 2.35), 0.55, 0.65, 13, 3, 1.00),  # mid cluster (upper-right)
        (( 0.15, -0.35, 1.85), 0.42, 0.50,  9, 2, 1.05),  # lower-left loose cluster
        (( 1.65,  0.90, 3.80), 0.95, 0.85, 14, 3, 0.92),  # far upper cluster (small distant ink drops)
        ((-0.25,  0.65, 2.80), 0.65, 0.60,  8, 2, 0.95),  # drifting side cluster
    ]
    fid = 900000
    for (ox, oy, oz), sxy, sz, n_ink, n_pet, sscale in clusters:
        for kind, count in (("ink", n_ink), ("petal", n_pet)):
            for _ in range(count):
                # Clustered gaussian offset so clusters have tight cores & loose outliers
                px = cam_base[0] + ox + rng.normal(0.0, sxy)
                py = cam_base[1] + oy + rng.normal(0.0, sxy)
                pz0 = cam_base[2] + oz + rng.normal(0.0, sz) - 0.55  # start slightly lower at Beat 8
                vz = float(rng.uniform(0.18, 0.42))
                vx = float(rng.uniform(0.01, 0.06))  # faint gentle drift
                vy = float(rng.uniform(-0.02, 0.03))
                # Ink drop physical diameter ~2-8mm in spec, scaled gracefully for 1-4m sky visibility
                if kind == "ink":
                    rad_m = float(rng.uniform(0.014, 0.042)) * sscale
                else:
                    rad_m = float(rng.uniform(0.022, 0.045)) * sscale
                items.append({
                    "id": fid, "group": 2, "kind": kind,
                    "p0": np.array([px, py, pz0], dtype=np.float64),
                    "vel": np.array([vx, vy, vz], dtype=np.float64),
                    "size_m": rad_m,
                    "brush_id": int(rng.integers(0, 10)),
                    "rot0": float(rng.uniform(0.0, 2.0 * math.pi)),
                    "rot_vel": float(rng.uniform(-0.8, 0.8)),
                    "t_start_beat": 8.0,
                })
                fid += 1

    # Float ③ (F5 Beat 12-14.5): 5 crisp close ink drops + 1 close petal sweeping past lens (NO giant blurry bulbs!)
    close_specs = [
        ("ink",   0.22, -0.058, -0.095, 0.0095, 12.1, 0.22),
        ("ink",   0.26,  0.072, -0.115, 0.0115, 12.4, 0.26),
        ("petal", 0.20,  0.014, -0.092, 0.0150, 12.6, 0.20),
        ("ink",   0.19, -0.025, -0.088, 0.0085, 13.0, 0.28),
        ("ink",   0.29,  0.095, -0.120, 0.0120, 13.2, 0.25),
        ("ink",   0.23, -0.078, -0.098, 0.0100, 13.5, 0.27),
    ]
    fwd = np.array([0.211, 0.177, 0.961])
    right = np.array([0.643, -0.766, 0.0])
    up = np.array([-0.736, -0.618, 0.276])
    for kind, d_fwd, d_r, d_u0, sz_m, b0, spd in close_specs:
        p0 = cam_base + fwd * d_fwd + right * d_r + up * d_u0
        vel = up * spd + np.array([0.0, 0.0, spd * 0.45])
        items.append({
            "id": fid, "group": 3, "kind": kind,
            "p0": p0, "vel": vel, "size_m": sz_m,
            "brush_id": int(rng.integers(0, 10)),
            "rot0": float(rng.uniform(0.0, 2.0 * math.pi)),
            "rot_vel": float(rng.uniform(-1.4, 1.4)),
            "t_start_beat": b0,
        })
        fid += 1

    return items


def _generate_f6_floaters_base():
    """Rev02_001 Items 3 & 9 (chorus1_revision_02_001.md):
      - Organic ASYMMETRIC CLUSTERS spread WIDELY left-to-right (dx in [-6.5m, +6.5m]) with clear empty
        night-sky breathing spaces between clusters (ZERO central 'Milky Way' / starfield triangle!).
      - Strong NEAR-TO-FAR SIZE HIERARCHY (>= 6x diameter ratio: near hero drops ~16-22px radius vs far ~2.5-3.3px!).
      - Far-layer count HALVED so distant background never reads as dusty stars or uniform rain!
      - Upward speed v_base = d_south * 2.85 guarantees 100% of drops across ALL 57 F6a frames move strictly UPWARD
        on screen (neg_cnt == 0, min_up_px >= +12px even during peak cos^2(theta) tilt!).
    """
    rng = np.random.default_rng(66002029)
    cam_pos = np.array([0.60, 0.90, float(tm.terrain_height(0.60, 0.90)) + 0.34], dtype=np.float64)

    items = []
    fid = 950000
    t_freeze = 10.35 * tm.BEAT_SEC  # ~4.78s

    # 10 distinct asymmetric clusters with deliberate open sky gaps (NO centered uniform starfield!):
    # (dx, d_south, spread_x, spread_y, count, rad_min_m, rad_max_m, birth_beat, phase_offset_s)
    cluster_defs = [
        # --- NEAR HERO CLUSTERS (bold large ink drops: ~14-24px radius, spread upper-left / mid-right / lower-left!) ---
        (-1.55,  2.1, 0.36, 0.22,  8, 0.048, 0.074, 0.0, 0.56),   # near upper-left hero cluster!
        ( 1.75,  2.3, 0.40, 0.24,  9, 0.048, 0.076, 0.0, 0.62),   # near mid-right hero cluster!
        (-0.35,  2.7, 0.34, 0.24,  7, 0.044, 0.068, 0.2, 0.14),   # near lower-center accent cluster
        ( 2.95,  3.1, 0.48, 0.30,  8, 0.048, 0.072, 0.5, 0.48),   # near far-right sweeping cluster
        (-2.90,  3.3, 0.50, 0.32,  8, 0.046, 0.070, 0.4, 0.34),   # near far-left sweeping cluster
        # --- MID CLUSTERS (medium clusters with visible empty sky lanes between them: ~6-11px radius!) ---
        (-2.25,  5.0, 0.60, 0.42, 12, 0.038, 0.058, 0.0, 0.38),   # mid-left cluster
        ( 2.75,  5.3, 0.66, 0.45, 12, 0.038, 0.060, 0.8, 0.72),   # mid-right cluster
        ( 0.65,  6.4, 0.64, 0.45, 10, 0.036, 0.056, 1.4, 0.16),   # mid-upper-right cluster (off-center!)
        (-4.60,  6.8, 0.80, 0.52, 10, 0.038, 0.058, 1.2, 0.58),   # wide left wing cluster
        ( 4.90,  7.2, 0.85, 0.54, 10, 0.038, 0.058, 1.6, 0.92),   # wide right wing cluster
        # --- FAR LAYER (HALVED count, crisp small ~2.5-3.4px drops -> >=6x size ratio, ZERO Milky Way dust!) ---
        (-5.20, 11.0, 1.10, 0.68,  8, 0.024, 0.034, 2.2, 0.28),   # far left cluster
        ( 5.40, 11.8, 1.15, 0.72,  8, 0.024, 0.034, 2.6, 0.74),   # far right cluster
        (-1.20, 12.6, 0.90, 0.62,  7, 0.022, 0.032, 3.0, 0.50),   # far upper-left cluster
    ]

    for dx, d_south, sx, sy, cnt, r_min, r_max, birth_b, ph_s in cluster_defs:
        # Item 9: World upward speed (3.15 * d_south) guarantees 100% strictly UPWARD screen motion
        # across ALL F6a frames (neg_cnt == 0 with generous margin under constant-speed tilt-up)!
        v_base = d_south * 3.15
        z_span = max(6.8, d_south * 3.45)
        for _ in range(cnt):
            px = cam_pos[0] + dx + rng.normal(0.0, sx)
            py = cam_pos[1] - d_south + rng.normal(0.0, sy)
            d_eff = max(1.3, cam_pos[1] - py)
            v_item = v_base * (d_eff / d_south) * float(rng.uniform(0.92, 1.14))
            # Tighter vertical grouping inside each cluster (0.12 * z_span) -> unmistakable clusters + empty sky gaps!
            z_phase = (ph_s * z_span * 0.92 + rng.normal(0.0, z_span * 0.12)) % z_span
            rad_m = float(rng.uniform(r_min, r_max))
            items.append({
                "id": fid, "group": 6, "kind": "ink",
                "px": px, "py": py, "d_eff": d_eff,
                "z_base": float(tm.terrain_height(px, py)) + 0.04,
                "z_span": z_span * float(rng.uniform(0.95, 1.05)),
                "z_phase": float(z_phase),
                "v_z": v_item,
                "t_freeze": t_freeze,
                "size_m": rad_m,
                "brush_id": int(rng.integers(0, 10)),
                "rot0": float(rng.uniform(0.0, 2.0 * math.pi)),
                "birth_beat": birth_b + float(rng.uniform(0.0, 0.8)),
            })
            fid += 1

    return items


_F5_CACHE = None
_F6_CACHE = None


def _f6_z_disp(v_z, t, t_freeze):
    """Smoothly accelerating upward displacement (velocity grows ~1.9x from Beat 0 to Beat 10.5)."""
    tau = max(t, 0.0) / max(t_freeze, 1e-4)
    return v_z * (t * 0.72 + (0.65 * t_freeze / 2.2) * (tau ** 2.2))


def get_floaters_for_frame(frame_idx: int):
    """Return list of active floating elements for this frame, each with:
      id, kind ('petal' | 'ink'), pos_curr (3,), pos_prev (3,), size_m, brush_id, rot_rad, is_macro (bool)
    Strictly returns [] outside the 3 allowed gravity exceptions (+ F6 continuation)!
    """
    global _F5_CACHE, _F6_CACHE
    info = tm.get_shot_info(frame_idx)
    shot = info["shot"]
    b = info["local_beat"]

    # ------------------------------------------------------------------
    # FLOAT ①: F3 Beat 0-2 (frames 66-76, Anchor 3 = frame 69)
    # Single white petal hovering ~17 cm in front of macro lens, rising 1.8 cm slowly!
    # ------------------------------------------------------------------
    if shot == "F3" and b < 1.96:
        def petal_pos_at_beat(bb):
            rise = 0.0095 * bb
            sway = 0.003 * math.sin(bb * 1.4)
            p_ref = tm.get_camera_pose(69)
            f0, r0, u0 = -p_ref["R"][:, 2], p_ref["R"][:, 0], p_ref["R"][:, 1]
            return p_ref["pos"] + f0 * 0.175 + r0 * (0.012 + sway) + u0 * (-0.006 + rise)

        p_curr = petal_pos_at_beat(b)
        p_prev = petal_pos_at_beat(max(0.0, b - 1.0 / tm.FRAMES_PER_BEAT))
        rot = 0.35 + 0.14 * b
        return [{
            "id": 880001, "kind": "petal",
            "pos_curr": p_curr, "pos_prev": p_prev,
            "size_m": 0.017,
            "brush_id": 2,
            "rot_rad": rot,
            "is_macro": False,
        }]

    # ------------------------------------------------------------------
    # FLOAT ② & ③: F5 Beat 8-15 (frames 221-259, Anchor 5 = frame 230)
    # ------------------------------------------------------------------
    if shot == "F5":
        if info["special_mode"] == "f5_petal_macro":
            pose = tm.get_camera_pose(frame_idx)
            f0, r0, u0 = -pose["R"][:, 2], pose["R"][:, 0], pose["R"][:, 1]
            df = frame_idx - 257
            p_curr = pose["pos"] + f0 * 0.16 + u0 * (-0.005 + 0.004 * df)
            p_prev = pose["pos"] + f0 * 0.16 + u0 * (-0.005 + 0.004 * (df - 1))
            return [{
                "id": 880002, "kind": "petal",
                "pos_curr": p_curr, "pos_prev": p_prev,
                "size_m": 0.036,
                "brush_id": 4,
                "rot_rad": -0.35 + 0.08 * df,
                "is_macro": True,
            }]

        if b < 8.0 or info["is_grey_placeholder"] or info["special_mode"] == "f5_sky_tail":
            return []

        if _F5_CACHE is None:
            _F5_CACHE = _generate_f5_floaters_base()

        out = []
        dt = 1.0 / tm.FPS
        for it in _F5_CACHE:
            if it["group"] == 3 and b < 11.9:
                continue
            elapsed_s = (b - it["t_start_beat"]) * tm.BEAT_SEC
            if elapsed_s < -0.15:
                continue
            p_curr = it["p0"] + it["vel"] * max(elapsed_s, 0.0)
            p_prev = it["p0"] + it["vel"] * max(elapsed_s - dt, 0.0)
            out.append({
                "id": it["id"], "kind": it["kind"],
                "pos_curr": p_curr, "pos_prev": p_prev,
                "size_m": it["size_m"],
                "brush_id": it["brush_id"],
                "rot_rad": it["rot0"] + it["rot_vel"] * max(elapsed_s, 0.0),
                "is_macro": False,
            })
        return out

    # ------------------------------------------------------------------
    # F6 CONTINUATION & FREEZE (frames 266-353, Anchor 6 = frame 338)
    # Item 1.6: Guaranteed UPWARD screen motion throughout ALL of F6a!
    # ------------------------------------------------------------------
    if shot == "F6":
        if info["is_grey_placeholder"]:
            return []
        if info["special_mode"] == "f6_ink_macro":
            pose = tm.get_camera_pose(frame_idx)
            f0, r0, u0 = -pose["R"][:, 2], pose["R"][:, 0], pose["R"][:, 1]
            p_c = pose["pos"] + f0 * 0.22 + r0 * 0.005
            return [{
                "id": 990001, "kind": "ink",
                "pos_curr": p_c, "pos_prev": p_c - u0 * 0.002,
                "size_m": 0.022,
                "brush_id": 1,
                "rot_rad": 0.25,
                "is_macro": True,
            }]
        if info["special_mode"] == "f6_tip_macro":
            p6c = tm.get_camera_pose(328)
            f6c, r6c, u6c = -p6c["R"][:, 2], p6c["R"][:, 0], p6c["R"][:, 1]
            p_c = p6c["pos"] + f6c * 0.40 - r6c * 0.015 - u6c * 0.008
            return [{
                "id": 990002, "kind": "ink",
                "pos_curr": p_c, "pos_prev": p_c,
                "size_m": 0.009,
                "brush_id": 3,
                "rot_rad": 0.18,
                "is_macro": True,
            }]

        if _F6_CACHE is None:
            _F6_CACHE = _generate_f6_floaters_base()

        eff_b = 10.35 if info["special_mode"] == "f6_freeze" else b
        t_curr = eff_b * tm.BEAT_SEC
        t_prev = max(0.0, t_curr - 1.0 / tm.FPS)

        out = []
        for it in _F6_CACHE:
            if eff_b < it["birth_beat"]:
                continue
            s_curr = _f6_z_disp(it["v_z"], t_curr, it["t_freeze"])
            s_prev = _f6_z_disp(it["v_z"], t_prev, it["t_freeze"])
            dz_step = max(0.05, s_curr - s_prev)
            # Continuous staggered cyclic rise from grass level up past +68 deg sky!
            z_rel = (it["z_phase"] + s_curr) % it["z_span"]
            z_curr = it["z_base"] + z_rel
            z_prev = z_curr - dz_step
            if z_curr < it["z_base"] + 0.06:
                continue
            out.append({
                "id": it["id"], "kind": "ink",
                "pos_curr": np.array([it["px"], it["py"], z_curr], dtype=np.float64),
                "pos_prev": np.array([it["px"], it["py"], z_prev], dtype=np.float64),
                "size_m": it["size_m"],
                "brush_id": it["brush_id"],
                "rot_rad": it["rot0"],
                "is_macro": False,
                "vel_boost": 1.0,
            })
        return out

    return []


def get_floaters_for_info_24(info: dict, cut_overrides=None):
    """24fps-native floater generator:
      - F3a (05-03a): crisp white petal hovering cleanly ABOVE Amy's light collared shirt in open grass/sky!
      - F5a/b: exact beat-synchronized petals & bright matte ultramarine ink drops (strictly on 2s via info).
      - F6a: 24fps continuous upward motion matching 24fps constant-speed tilt-up (ZERO odd-frame step-back, neg_cnt == 0!).
      - F6b/c/e: macro ink drop, fingertip ink drop, and frozen +60 deg ink drops with preserved short dry-brush tails!
    """
    global _F5_CACHE, _F6_CACHE
    import timeline_24fps as t24

    shot = info["shot"]
    sid = info.get("shot_id", "")
    sm = info.get("special_mode")
    b = float(info["local_beat"])
    f24 = int(info["frame_idx_24"])

    if sid == "05-03a":
        p_ref = t24.get_camera_pose_24(138, cut_overrides=cut_overrides)
        f0, r0, u0 = -p_ref["R"][:, 2], p_ref["R"][:, 0], p_ref["R"][:, 1]
        # Cleanly positioned in upper-mid open grass/sky above Amy's collared shoulder!
        def petal_pos(bb):
            rise = 0.0085 * bb
            sway = 0.003 * math.sin(bb * 1.4)
            return p_ref["pos"] + f0 * 0.175 + r0 * (0.015 + sway) + u0 * (0.006 + rise)

        p_curr = petal_pos(b)
        p_prev = petal_pos(max(0.0, b - 1.0 / tm.FRAMES_PER_BEAT))
        return [{
            "id": 880001, "kind": "petal",
            "pos_curr": p_curr, "pos_prev": p_prev,
            "size_m": 0.017,
            "brush_id": 2,
            "rot_rad": 0.35 + 0.14 * b,
            "is_macro": False,
        }]

    if shot == "F5":
        if sm == "f5_petal_macro":
            pose = t24.get_camera_pose_24(f24, cut_overrides=cut_overrides)
            f0, r0, u0 = -pose["R"][:, 2], pose["R"][:, 0], pose["R"][:, 1]
            df = (f24 - 516) / 2.0
            p_curr = pose["pos"] + f0 * 0.16 + u0 * (-0.005 + 0.004 * df)
            p_prev = pose["pos"] + f0 * 0.16 + u0 * (-0.005 + 0.004 * (df - 1.0))
            return [{
                "id": 880002, "kind": "petal",
                "pos_curr": p_curr, "pos_prev": p_prev,
                "size_m": 0.036,
                "brush_id": 4,
                "rot_rad": -0.35 + 0.08 * df,
                "is_macro": True,
            }]
        if b < 8.0 or info["is_grey_placeholder"] or sm == "f5_sky_tail":
            return []
        if _F5_CACHE is None:
            _F5_CACHE = _generate_f5_floaters_base()
        out = []
        dt = 1.0 / tm.FPS
        for it in _F5_CACHE:
            if it["group"] == 3 and b < 11.9:
                continue
            elapsed_s = (b - it["t_start_beat"]) * tm.BEAT_SEC
            if elapsed_s < -0.15:
                continue
            p_curr = it["p0"] + it["vel"] * max(elapsed_s, 0.0)
            p_prev = it["p0"] + it["vel"] * max(elapsed_s - dt, 0.0)
            out.append({
                "id": it["id"], "kind": it["kind"],
                "pos_curr": p_curr, "pos_prev": p_prev,
                "size_m": it["size_m"],
                "brush_id": it["brush_id"],
                "rot_rad": it["rot0"] + it["rot_vel"] * max(elapsed_s, 0.0),
                "is_macro": False,
            })
        return out

    if shot == "F6":
        if info["is_grey_placeholder"]:
            return []
        if sm == "f6_ink_macro":
            pose = t24.get_camera_pose_24(f24, cut_overrides=cut_overrides)
            f0, r0, u0 = -pose["R"][:, 2], pose["R"][:, 0], pose["R"][:, 1]
            p_c = pose["pos"] + f0 * 0.22 + r0 * 0.005
            return [{
                "id": 990001, "kind": "ink",
                "pos_curr": p_c, "pos_prev": p_c - u0 * 0.002,
                "size_m": 0.022,
                "brush_id": 1,
                "rot_rad": 0.25,
                "is_macro": True,
            }]
        if sm == "f6_tip_macro":
            p6c = t24.get_camera_pose_24(654, cut_overrides=cut_overrides)
            f6c, r6c, u6c = -p6c["R"][:, 2], p6c["R"][:, 0], p6c["R"][:, 1]
            p_c = p6c["pos"] + f6c * 0.40 - r6c * 0.015 - u6c * 0.008
            return [{
                "id": 990002, "kind": "ink",
                "pos_curr": p_c, "pos_prev": p_c,
                "size_m": 0.009,
                "brush_id": 3,
                "rot_rad": 0.18,
                "is_macro": True,
            }]

        if _F6_CACHE is None:
            _F6_CACHE = _generate_f6_floaters_base()

        # Freeze matches final F6a frame (local_f24 = 115 -> t_freeze = 115 / 24 = 4.7917s = 10.38 beats!)
        if sm == "f6_freeze":
            t_curr = 115.0 / 24.0
            eff_b = t_curr / tm.BEAT_SEC
            dt_tail = 1.0 / 12.0  # crisp short broad upward streak on frozen frame!
        else:
            t_curr = float(info["local_f24"]) / 24.0
            eff_b = t_curr / tm.BEAT_SEC
            dt_tail = 1.0 / 24.0

        t_prev = max(0.0, t_curr - dt_tail)
        out = []
        for it in _F6_CACHE:
            if eff_b < it["birth_beat"]:
                continue
            s_curr = _f6_z_disp(it["v_z"], t_curr, it["t_freeze"])
            s_prev = _f6_z_disp(it["v_z"], t_prev, it["t_freeze"])
            dz_step = max(0.035, s_curr - s_prev)
            z_rel = (it["z_phase"] + s_curr) % it["z_span"]
            z_curr = it["z_base"] + z_rel
            z_prev = z_curr - dz_step
            if z_curr < it["z_base"] + 0.06:
                continue
            out.append({
                "id": it["id"], "kind": "ink",
                "pos_curr": np.array([it["px"], it["py"], z_curr], dtype=np.float64),
                "pos_prev": np.array([it["px"], it["py"], z_prev], dtype=np.float64),
                "size_m": it["size_m"],
                "brush_id": it["brush_id"],
                "rot_rad": it["rot0"],
                "is_macro": False,
                "vel_boost": 1.0,
            })
        return out

    return []
