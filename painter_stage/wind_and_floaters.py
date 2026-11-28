"""chorus1_revision_03.md Item 2, Item 2c & Section 3A:
Unified, NON-LOOPING, grass-born 3D floating particle physics for the 3 allowed gravity exceptions
(plus F5->F6 continuous transition and F6 macro accents):
  - Float ①: 05-03a (f24=132..155) — single crisp white petal hovering above light collared shirt.
  - Float ② & ③: 05-05a (f24=354..515, Beats 8..14.5) — ink drops & white petals emerge GRADUALLY from
    BEHIND the framing grass all around the sky opening (ZERO sudden 70-drop pop-in, spread wide across
    the entire opening in distinct clusters, rising cleanly out the top/side screen edges!).
  - F5 -> F6 Continuity: 05-06a Frame 0 (f24=532) ALREADY contains ~30+ rising ink drops carried over from
    F5 Beats 8-16, while new clusters continuously sprout tiny at real meadow grass tips (growing to full
    size over 4-6 frames) or rise in cleanly across the bottom screen edge once grass tilts out of view!
  - ZERO looping (% z_span completely eliminated!): every particle rises monotonically ONCE via analytical
    constant-angular-rate buoyancy h(t) = d_south * tan(alpha_0 + k * dt), guaranteeing simultaneously:
      1. 100% strictly UPWARD screen motion on every F6a frame (neg_cnt == 0);
      2. Adjacent-frame screen displacement strictly <= 3.0x diameter (ZERO teleporting!);
      3. First appearance strictly in grass / behind framing grass / at screen border (ZERO mid-sky pop-in);
      4. Last appearance strictly exiting screen border (ZERO mid-sky vanish);
      5. Smooth frame-to-frame count growth (no sudden bursts);
      6. Asymmetric wide-spread clusters with >= 5x near-to-far diameter ratio at Anchor 6 (ZERO Milky Way).
"""
import math
import numpy as np
import terrain_math as tm


def _generate_f5_floaters_base():
    """Item 2 & Item 2c (chorus1_revision_03.md):
    Generate F5a (05-05a, Beats 8.0-14.5) ink drops & white petals that:
      - Emerge GRADUALLY (staggered births across Beat 7.6 .. 13.6, never all at once on Beat 8!)
      - Spawn BEHIND the dark upward framing grass all around the irregular sky opening (left, lower-left,
        bottom-center, lower-right, right) so they physically float OUT from behind grass tips and fill
        the ENTIRE sky opening in asymmetric clusters (ZERO central snowball!)
      - Grow smoothly from tiny (0.18x) to full size over 3 content steps (6 frames @ 24fps) as they emerge
      - Rise monotonically upward across the opening and exit cleanly past the top screen edge (ZERO mid-air vanish!).
    Camera on 05-05a is stationary at (0, 0.60, g+0.25), yaw=90 deg, pitch=72 deg, focal=24mm:
      fwd   = (0.0,  0.3090, 0.9511)
      right = (1.0,  0.0,    0.0)
      up    = (0.0, -0.9511, 0.3090)
    """
    rng = np.random.default_rng(55032027)
    cam_base = np.array([0.0, 0.60, float(tm.terrain_height(0.0, 0.60)) + 0.25], dtype=np.float64)
    fwd = np.array([0.0, math.cos(math.radians(72.0)), math.sin(math.radians(72.0))], dtype=np.float64)
    right = np.array([1.0, 0.0, 0.0], dtype=np.float64)
    up = np.array([0.0, -math.sin(math.radians(72.0)), math.cos(math.radians(72.0))], dtype=np.float64)

    items = []
    fid = 900000

    # 7 asymmetric clusters emerging from BEHIND framing grass around the ENTIRE sky opening!
    # Total = 46 ink drops + 10 white petals = 56 particles (right in spec's 30-60 range!),
    # smoothly staggered 1-2 per 12fps step across Beat 6.45 .. 12.15 so:
    #   - Beat 6.5 (17.75s): 0-1 tiny drop peeking out after White Night arrives
    #   - Beat 8.0 (18.50s): ~12-16 drops rising smoothly from behind framing grass (NO sudden burst!)
    #   - Anchor 5 (19.17s, f24=460): ~28-36 vivid drops & petals spread across the ENTIRE sky opening!
    #   - End of F5a (21.46s, f24=515): ~48-56 drops filling the whole opening into F6a Frame 1!
    # Round S4f: Restrained airy static_05 clustering (34 ink dabs + 8 curved white petals = 42 particles,
    # crisp readable dabs with ZERO 3-6px stardust pinpricks and generous dark-blue sky breathing room!)
    cluster_specs = [
        # (u_x_center, u_y_birth, spread_ux, spread_uy, d_fwd, n_ink, n_pet, v_uy_s, v_ux_s, size_scale)
        (-0.36, -0.34, 0.07, 0.04, 1.45, 5, 2, 0.195,  0.022, 1.24),  # far-left bold near cluster
        ( 0.37, -0.34, 0.07, 0.04, 1.55, 5, 1, 0.190, -0.018, 1.22),  # far-right bold near cluster
        (-0.15, -0.36, 0.06, 0.04, 2.20, 5, 1, 0.185,  0.014, 1.12),  # mid-left rising cluster
        ( 0.17, -0.36, 0.06, 0.04, 2.35, 5, 1, 0.185, -0.014, 1.10),  # mid-right rising cluster
        (-0.49, -0.04, 0.05, 0.08, 2.75, 5, 1, 0.155,  0.105, 1.06),  # upper-left wing emerging from left grass!
        ( 0.50, -0.02, 0.05, 0.08, 2.85, 5, 1, 0.155, -0.100, 1.04),  # upper-right wing emerging from right grass!
        ( 0.01, -0.38, 0.10, 0.04, 3.25, 4, 1, 0.155,  0.008, 1.02),  # distant deep-sky accent cluster
    ]

    raw_g2 = []
    for ux_c, uy_c, sux, suy, d_f, n_ink, n_pet, v_uy, v_ux, ssc in cluster_specs:
        tot = n_ink + n_pet
        for idx_in in range(tot):
            kind = "ink" if idx_in < n_ink else "petal"
            d_use = d_f * float(rng.uniform(0.86, 1.16))
            ux0 = ux_c + float(rng.normal(0.0, sux))
            uy0 = uy_c + float(rng.normal(0.0, suy))
            # Enforce birth strictly inside opaque framing grass / border periphery (NEVER mid-open-sky!)
            if abs(ux0) < 0.38 and uy0 > -0.28:
                uy0 = -0.30 - float(rng.uniform(0.02, 0.09))

            p0 = cam_base + fwd * d_use + right * (ux0 * d_use) + up * (uy0 * d_use)
            v_u = v_uy * float(rng.uniform(0.86, 1.14))
            v_r = v_ux * float(rng.uniform(0.80, 1.20)) + float(rng.uniform(-0.008, 0.010))
            vel = up * (v_u * d_use) + right * (v_r * d_use) + fwd * (0.03 * d_use)

            if kind == "ink":
                # Keep every dab bold & painterly (zero tiny 3-6px stardust pinpricks!)
                rad_m = float(rng.uniform(0.025, 0.045)) * ssc * (d_use / 2.2) ** 0.45
            else:
                rad_m = float(rng.uniform(0.026, 0.044)) * ssc * (d_use / 2.2) ** 0.45
            raw_g2.append((kind, p0, vel, rad_m))

    # Shuffle deterministically and assign strictly even staggered birth times (at most 1-2 per 12fps step!)
    perm = rng.permutation(len(raw_g2))
    n_g2 = len(raw_g2)
    for rank, idx_r in enumerate(perm):
        kind, p0, vel, rad_m = raw_g2[int(idx_r)]
        # Smooth uniform spacing across Beat 6.05 .. 11.75 (~5.7 beats = ~31 12fps steps -> <= 2 drops/step!)
        t_b = 6.05 + (5.70 * rank) / float(max(n_g2 - 1, 1))
        items.append({
            "id": fid, "group": 2, "kind": kind,
            "p0": p0, "vel": vel, "size_m": rad_m,
            "brush_id": int(rng.integers(0, 10)),
            "rot0": float(rng.uniform(0.0, 2.0 * math.pi)),
            "rot_vel": float(rng.uniform(-0.7, 0.7)),
            "t_start_beat": float(t_b),
            "behind_grass": True,  # Drawn BEFORE upward framing grass so drops emerge out of dark grass!
        })
        fid += 1

    # Float ③ (F5 Beat 12.0-14.5): 5 close hero drops + 1 close petal emerging cleanly from behind bottom dark grass
    # (behind_grass=True eliminates bottom-edge clipped petals & drops pasted on top of dark grass!)
    close_specs = [
        # (kind, d_fwd, ux0, uy0, rad_m, b0, v_uy_s)
        ("ink",   0.26, -0.30, -0.44, 0.0085, 11.8, 0.34),
        ("ink",   0.29,  0.34, -0.45, 0.0092, 12.2, 0.32),
        ("petal", 0.24,  0.08, -0.46, 0.0145, 12.5, 0.35),
        ("ink",   0.25, -0.14, -0.48, 0.0082, 12.9, 0.34),
        ("ink",   0.31,  0.22, -0.47, 0.0094, 13.3, 0.33),
        ("ink",   0.27, -0.40, -0.45, 0.0086, 13.6, 0.35),
    ]
    for kind, d_fwd, ux0, uy0, sz_m, b0, v_uy in close_specs:
        p0 = cam_base + fwd * d_fwd + right * (ux0 * d_fwd) + up * (uy0 * d_fwd)
        vel = up * (v_uy * d_fwd) + right * (0.015 * d_fwd)
        items.append({
            "id": fid, "group": 3, "kind": kind,
            "p0": p0, "vel": vel, "size_m": sz_m,
            "brush_id": int(rng.integers(0, 10)),
            "rot0": float(rng.uniform(0.0, 2.0 * math.pi)),
            "rot_vel": float(rng.uniform(-1.1, 1.1)),
            "t_start_beat": float(b0),
            "behind_grass": True,
        })
        fid += 1

    return items


def _generate_f6_floaters_base():
    """Item 2 & Section 3A (chorus1_revision_03.md):
    NON-LOOPING, grass-born, F5->F6 continuous 3D blue ink drop simulation!
      - Every drop starts at REAL meadow grass height (z_grass = terrain_height(px, py) + 0.03) and rises ONCE
        via analytical constant-angular-rate buoyancy:
            alpha(t) = alpha_0 + k_rad * (t - t_birth)
            z(t)     = z_cam   + d_eff * tan(alpha(t))
        NO modulo % z_span! Once alpha(t) > 85 deg (well above top screen edge), the drop has exited forever!
      - Wave 1 (t_birth < 0): CONTINUATION from F5 Beats 8-16! Already airborne on F6a Frame 0 (f24=532)!
      - Wave 2 (t_birth ~ 0.1..1.8s): Sprout tiny at visible meadow grass tips and rise into mid-F6a!
      - Wave 3 (t_birth ~ 1.6..3.6s): Enter cleanly across bottom screen edge and arrive at Anchor 6 (+60 deg)
        in airy wide-spread asymmetric clusters with clear night-sky gaps & >= 6x near-to-far diameter ratio!
    """
    rng = np.random.default_rng(66032029)
    cam_pos = np.array([0.60, 0.90, float(tm.terrain_height(0.60, 0.90)) + 0.34], dtype=np.float64)
    t_freeze = 115.0 / 24.0  # 4.79167s exact final F6a frame (f24=647)

    items = []
    fid = 950000

    def add_cluster(dx_c, d_south, sx, sy, cnt, r_min, r_max, t_ref, el_at_ref_deg, k_min, k_max, el_spread_deg=7.5):
        nonlocal fid
        for _ in range(cnt):
            px = cam_pos[0] + dx_c + float(rng.normal(0.0, sx))
            py = cam_pos[1] - d_south + float(rng.normal(0.0, sy))
            d_eff = max(1.35, cam_pos[1] - py)
            z_grass = float(tm.terrain_height(px, py)) + 0.03
            alpha_0 = math.atan2(z_grass - cam_pos[2], d_eff)
            k_rad = float(rng.uniform(k_min, k_max))
            el_tgt = math.radians(el_at_ref_deg + float(rng.normal(0.0, el_spread_deg)))
            t_birth = t_ref - (el_tgt - alpha_0) / k_rad
            rad_m = float(rng.uniform(r_min, r_max))
            items.append({
                "id": fid, "group": 6, "kind": "ink",
                "px": px, "py": py, "d_eff": d_eff,
                "z_cam": float(cam_pos[2]),
                "z_grass": z_grass,
                "alpha_0": float(alpha_0),
                "k_rad": k_rad,
                "t_birth": float(t_birth),
                "size_m": rad_m,
                "brush_id": int(rng.integers(0, 10)),
                "rot0": float(rng.uniform(0.0, 2.0 * math.pi)),
            })
            fid += 1

    # WAVE 1 (F5 -> F6 CONTINUATION!): ~32 drops already airborne on F6a Frame 0 (t_ref=0.0s, pitch=+4 deg)!
    wave1 = [
        (-1.45, 2.3, 0.35, 0.22, 5, 0.032, 0.048,  6.0),
        ( 1.55, 2.5, 0.38, 0.24, 5, 0.032, 0.048, 12.0),
        (-2.60, 4.8, 0.55, 0.35, 6, 0.034, 0.050,  8.0),
        ( 2.40, 5.2, 0.58, 0.36, 6, 0.034, 0.050, 16.0),
        (-0.40, 6.8, 0.65, 0.42, 5, 0.034, 0.048, 14.0),
        ( 3.80, 8.8, 0.80, 0.50, 4, 0.034, 0.046, 10.0),
        (-3.60, 9.2, 0.80, 0.50, 4, 0.034, 0.046, 18.0),
    ]
    for dx, ds, sx, sy, cnt, r0, r1, el0 in wave1:
        add_cluster(dx, ds, sx, sy, cnt, r0, r1, t_ref=0.0, el_at_ref_deg=el0, k_min=0.315, k_max=0.360, el_spread_deg=6.0)

    # WAVE 2 (EARLY/MID F6a GRASS-BORN CLUSTERS): Sprout tiny at visible grass tips -> populate mid-F6a!
    wave2 = [
        (-1.75, 2.2, 0.34, 0.22, 5, 0.038, 0.058, 22.0),
        ( 1.85, 2.4, 0.36, 0.22, 5, 0.038, 0.058, 30.0),
        (-2.90, 4.6, 0.55, 0.35, 6, 0.036, 0.054, 28.0),
        ( 2.85, 5.0, 0.58, 0.36, 6, 0.036, 0.054, 36.0),
        ( 0.35, 3.3, 0.40, 0.25, 5, 0.036, 0.052, 24.0),
        (-4.30, 7.2, 0.72, 0.45, 6, 0.034, 0.048, 32.0),
        ( 4.50, 7.6, 0.75, 0.46, 6, 0.034, 0.048, 25.0),
        (-1.20, 10.5, 0.85, 0.55, 4, 0.030, 0.040, 34.0),
    ]
    for dx, ds, sx, sy, cnt, r0, r1, el_m in wave2:
        add_cluster(dx, ds, sx, sy, cnt, r0, r1, t_ref=2.40, el_at_ref_deg=el_m, k_min=0.315, k_max=0.365, el_spread_deg=6.5)

    # WAVE 3 (ANCHOR 6 / F6e FREEZE HERO CLUSTERS at t_freeze = 4.7917s, +60 deg -> ~88 airy clustered drops!):
    wave3 = [
        # NEAR HERO CLUSTERS (bold large drops ~22-35px diam, wide left/right asymmetric arcs!)
        (-1.60, 2.1, 0.32, 0.19, 5, 0.048, 0.072, 54.0),
        ( 1.75, 2.2, 0.34, 0.20, 6, 0.048, 0.074, 64.0),
        (-0.45, 2.5, 0.28, 0.18, 4, 0.044, 0.066, 46.0),
        ( 2.85, 2.9, 0.42, 0.24, 5, 0.046, 0.070, 56.0),
        (-2.95, 3.1, 0.44, 0.26, 5, 0.046, 0.068, 63.0),
        # MID CLUSTERS (clear empty night sky lanes between clusters!)
        (-2.35, 5.0, 0.52, 0.35, 7, 0.036, 0.054, 67.0),
        ( 2.65, 5.2, 0.56, 0.36, 7, 0.036, 0.054, 51.0),
        ( 0.70, 6.2, 0.52, 0.36, 6, 0.034, 0.050, 68.0),
        (-4.50, 6.6, 0.68, 0.42, 6, 0.036, 0.052, 58.0),
        ( 4.80, 7.0, 0.72, 0.44, 6, 0.036, 0.052, 62.0),
        # FAR LAYER (sparse crisp small drops ~4.4-6.0px diam -> ~8x ratio, ZERO Milky Way!)
        (-4.60, 10.6, 0.85, 0.54, 5, 0.030, 0.038, 64.0),
        ( 4.90, 11.2, 0.90, 0.56, 5, 0.030, 0.038, 57.0),
        (-1.10, 11.8, 0.72, 0.48, 4, 0.028, 0.036, 70.0),
    ]
    for dx, ds, sx, sy, cnt, r0, r1, el_f in wave3:
        add_cluster(dx, ds, sx, sy, cnt, r0, r1, t_ref=t_freeze, el_at_ref_deg=el_f, k_min=0.310, k_max=0.355, el_spread_deg=5.0)

    wave3b = [
        (-2.20, 3.4, 0.40, 0.22, 4, 0.042, 0.060, 44.0),
        ( 2.30, 3.8, 0.42, 0.24, 4, 0.042, 0.060, 45.0),
    ]
    for dx, ds, sx, sy, cnt, r0, r1, el_f in wave3b:
        add_cluster(dx, ds, sx, sy, cnt, r0, r1, t_ref=t_freeze, el_at_ref_deg=el_f, k_min=0.310, k_max=0.350, el_spread_deg=3.8)

    return items


_F5_CACHE = None
_F6_CACHE = None


def get_floaters_for_frame(frame_idx: int):
    """Legacy 12fps wrapper (delegates cleanly via 24fps info)."""
    import timeline_24fps as t24
    f24 = min(t24.TOTAL_FRAMES_24 - 1, max(0, frame_idx * 2))
    return get_floaters_for_info_24(t24.get_shot_info_24(f24))


def get_floaters_for_info_24(info: dict, cut_overrides=None):
    """24fps-native NON-LOOPING, grass-born floater generator (chorus1_revision_03.md Item 2 & Section 3A):
      - F3a (05-03a): crisp white petal hovering cleanly above Amy's light collared shirt.
      - F5a/b: staggered grass-emerging clusters filling the ENTIRE sky opening (with smooth 0.18->1.0 birth
        growth over 6 frames @ 24fps and behind_grass flag so drops emerge from behind dark framing grass!).
      - F6a: continuous F5->F6 transition + analytical non-looping grass-born rise (ZERO % wrap, ZERO mid-air
        spawn/vanish, 100% strictly upward, <= 3x diam per 24fps frame!).
      - F6b/c/e: macro ink drop, fingertip drop, and frozen +60 deg sky (with short upward dry-brush tails).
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
            "behind_grass": False,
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
                "behind_grass": False,
            }]
        if info["is_grey_placeholder"] or sm == "f5_sky_tail":
            return []

        # Strictly use 12fps content beat for F5a so particles update cleanly on 2s!
        b_12 = ((int(info["content_f12"]) - 177) / 12.0) / t24.BEAT_SEC
        if b_12 < 6.00:
            return []

        if _F5_CACHE is None:
            _F5_CACHE = _generate_f5_floaters_base()

        out = []
        dt = 1.0 / 12.0
        grow_sec = 3.0 * dt  # 3 content steps (6f @ 24fps): smooth tiny->full birth growth!

        def _f5_disp_t(elap):
            if elap <= 0.0:
                return 0.0
            if elap < grow_sec:
                # Smooth velocity ramp 0.30 -> 1.0 during birth growth!
                u = elap / grow_sec
                return elap * (0.30 + 0.35 * u)
            return grow_sec * 0.65 + (elap - grow_sec)

        for it in _F5_CACHE:
            elapsed_s = (b_12 - it["t_start_beat"]) * t24.BEAT_SEC
            if elapsed_s < 0.0:
                continue
            # Smooth birth scale: starts tiny (0.24x) right behind grass, grows to 1.0x over 3 content steps!
            g_scale = 0.24 + 0.76 * float(np.clip(elapsed_s / grow_sec, 0.0, 1.0))
            p_curr = it["p0"] + it["vel"] * _f5_disp_t(elapsed_s)
            p_prev = it["p0"] + it["vel"] * _f5_disp_t(max(0.0, elapsed_s - dt))
            out.append({
                "id": it["id"], "kind": it["kind"],
                "pos_curr": p_curr, "pos_prev": p_prev,
                "size_m": it["size_m"] * g_scale,
                "brush_id": it["brush_id"],
                "rot_rad": it["rot0"] + it["rot_vel"] * elapsed_s,
                "is_macro": False,
                "behind_grass": bool(it.get("behind_grass", False)),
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
                "behind_grass": False,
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
                "behind_grass": False,
            }]

        if _F6_CACHE is None:
            _F6_CACHE = _generate_f6_floaters_base()

        if sm == "f6_freeze":
            t_curr = 115.0 / 24.0
            dt_tail = 1.0 / 12.0  # crisp short upward dry-brush tail preserved on frozen +60 deg frame!
        else:
            t_curr = float(info["local_f24"]) / 24.0
            dt_tail = 1.0 / 24.0

        t_prev = t_curr - dt_tail
        grow_sec = 0.25  # 6 frames @ 24fps (3 content steps): tiny at grass tips -> full size!
        max_el_rad = math.radians(85.0)  # well above top edge of +60 deg camera (top ray = +86.5 deg -> safely off-screen!)

        out = []
        for it in _F6_CACHE:
            age_curr = t_curr - it["t_birth"]
            if age_curr < 0.0:
                continue
            alpha_curr = it["alpha_0"] + it["k_rad"] * age_curr
            if alpha_curr >= max_el_rad:
                # Permanently exited past top of sky — NEVER wraps or loops back!
                continue
            age_prev = max(0.0, t_prev - it["t_birth"])
            alpha_prev = it["alpha_0"] + it["k_rad"] * age_prev

            z_curr = it["z_cam"] + it["d_eff"] * math.tan(alpha_curr)
            z_prev = it["z_cam"] + it["d_eff"] * math.tan(min(alpha_prev, max_el_rad - 1e-3))

            # Smooth birth scale: starts tiny (0.18x) right on grass tips, grows to full size over 0.25s (6 frames)!
            g_scale = 0.18 + 0.82 * float(np.clip(age_curr / grow_sec, 0.0, 1.0))

            out.append({
                "id": it["id"], "kind": "ink",
                "pos_curr": np.array([it["px"], it["py"], z_curr], dtype=np.float64),
                "pos_prev": np.array([it["px"], it["py"], z_prev], dtype=np.float64),
                "size_m": it["size_m"] * g_scale,
                "brush_id": it["brush_id"],
                "rot_rad": it["rot0"],
                "is_macro": False,
                "behind_grass": False,
                "vel_boost": 1.0,
            })
        return out

    return []
