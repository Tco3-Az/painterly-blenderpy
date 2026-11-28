"""Dedicated procedural artistic layers for chorus1_revision_01_004.md:
  1. draw_upward_framing_grass (Item 16.2):
     Dense, 3-layer backlit upward-looking grass silhouette framing F2, F5a, and F5d:
       - Roots strictly OFF-SCREEN (all 4 borders, heaviest bottom/left/right + top corners)
       - 3 distinct depth layers (>2x width jump each; near layer up to 1/6 W wide solid clusters!)
       - Converges naturally toward zenith with an irregular, off-center organic sky opening (~46% grass coverage)
       - Backlit rim highlight (brighter pigment edge, NEVER glow/halo)
       - F2 rotates rigidly with camera roll + participates in unified rotational camera smear
       - F5a/F5d shift colors smoothly across Skies 1 -> 2 -> 3 -> 4 -> 5!
  2. draw_f3b_hat_and_skirt (Item 15.1):
     Hand-painted Elma partial white linen skirt hem & woven straw hat with fluttering ribbon
     strictly on 05-03b (f=77..88, ZERO pixels in F4!).
     Circular hat crown sits at EXACT screen match to West hollow head-end on F4 Frame 1 (f=89)!
"""
import math
import numpy as np
import palette as pal


def _draw_tapered_blade(canvas, x0, y0, x1, y1, sag_px, hw_root, hw_tip, brush_tex, col_body,
                        col_rim=None, alpha=1.0, val_tex=None, val_strength=0.04,
                        sample_bilinear_fn=None, dry_tip=False):
    """Round S4f: Crisp 100% OPAQUE hand-painted gouache meadow grass stem & bristle blade!
      - Strictly 100% solid opaque gouache interior (ZERO fuzzy alpha fade, ZERO cellophane overlap!)
      - Crisp ~1.1px AA edge + natural organic gouache wobble + bold backlit sunlit/moonlit rim!
      - True tapered point at tip (ZERO blunt square fence planks, ZERO Gaussian blurry tips!)
    """
    H, W, _ = canvas.shape
    dx = x1 - x0
    dy = y1 - y0
    L = math.hypot(dx, dy)
    if L < 5.0 or hw_root < 0.7:
        return
    tx, ty = dx / L, dy / L
    nx, ny = -ty, tx
    mx = 0.5 * (x0 + x1) + sag_px * nx
    my = 0.5 * (y0 + y1) + sag_px * ny
    pad = max(hw_root, hw_tip) + abs(sag_px) * 0.28 + 3.0
    bx0 = max(0, int(math.floor(min(x0, x1, mx) - pad)))
    bx1 = min(W, int(math.ceil(max(x0, x1, mx) + pad)))
    by0 = max(0, int(math.floor(min(y0, y1, my) - pad)))
    by1 = min(H, int(math.ceil(max(y0, y1, my) + pad)))
    if bx1 <= bx0 or by1 <= by0:
        return

    xs = np.arange(bx0, bx1, dtype=np.float32) + (0.5 - x0)
    ys = np.arange(by0, by1, dtype=np.float32) + (0.5 - y0)
    inv_L = 1.0 / L
    u = xs[None, :] * (tx * inv_L) + ys[:, None] * (ty * inv_L)
    d = xs[None, :] * nx + ys[:, None] * ny

    # Graceful natural meadow-grass stem taper down to crisp fine tip (ZERO blunt cutoffs!)
    u_c = np.clip(u, 0.0, 1.0)
    hw_u = hw_root * np.power(np.maximum(1.0 - u_c, 0.0), 0.82) + hw_tip * np.power(u_c, 0.82)
    if abs(sag_px) > 0.5:
        y_c = (4.0 * sag_px) * u * (1.0 - u) + (0.22 * sag_px) * (u * u * (1.0 - 0.5 * u))
        slope = (4.0 * sag_px * inv_L) * (1.0 - 2.0 * u) + (0.22 * sag_px * inv_L) * (2.0 * u - 1.5 * u * u)
        v = (d - y_c) / (np.maximum(hw_u, 0.55) * np.sqrt(1.0 + slope * slope))
    else:
        v = d / np.maximum(hw_u, 0.55)

    mask = (u >= 0.0) & (u <= 1.0) & (v >= -1.08) & (v <= 1.08)
    if not mask.any():
        return

    u_m = u[mask]
    v_m = v[mask]

    # Subtle hand-drawn gouache edge undulation + pixel-crisp 1.05px AA (ZERO blurry airbrush tips!)
    wob = 0.036 * np.sin(u_m * 14.0 + (x0 + y0) * 0.07) + 0.022 * np.cos(u_m * 29.0 + y1 * 0.05)
    dist_in = (1.0 + wob) - np.abs(v_m)
    tip_px = (1.0 - u_m) * L
    tip_in = np.clip(tip_px / 1.2, 0.0, 1.0)
    edge_px = np.maximum(hw_u[mask], 0.62)
    a = np.clip((dist_in * edge_px) / 1.05, 0.0, 1.0) * tip_in * alpha

    keep = a > 0.03
    if not np.any(keep):
        return
    a = a[keep]
    u_m = u_m[keep]
    v_m = v_m[keep]
    mask_idx = np.where(mask)
    my_k = mask_idx[0][keep]
    mx_k = mask_idx[1][keep]

    col = np.broadcast_to(col_body[None, :], (len(u_m), 3)).copy()
    if val_tex is not None and val_strength > 1e-4 and sample_bilinear_fn is not None:
        vf = np.clip(0.5 * v_m + 0.5, 0.0, 1.0)
        v_raw = sample_bilinear_fn(val_tex, u_m, vf)
        col = np.clip(col * (1.0 + v_raw[:, None] * float(val_strength) + 0.025 * u_m[:, None]), 0.038, 0.94)

    if col_rim is not None:
        # Bold crisp backlit sunlit / moonlit edge highlight along stem side (exact static_04 & static_05 volume!)
        rim_w = np.clip((v_m - 0.52) / 0.24, 0.0, 1.0) * np.clip((0.92 - u_m) / 0.14, 0.0, 1.0)
        col = col * (1.0 - 0.80 * rim_w[:, None]) + col_rim[None, :] * (0.80 * rim_w[:, None])

    patch = canvas[by0:by1, bx0:bx1]
    dst = patch[my_k, mx_k]
    patch[my_k, mx_k] = dst + (col - dst) * a[:, None]


def draw_upward_framing_grass(canvas, W, H, sky, brushes, frame_idx, shot,
                              roll_deg=0.0, cam_field=None, abstraction=0.0,
                              b_state=0, b_pos_px=1.0, sample_bilinear_fn=None):
    """Round S4f: Authentic 100% OPAQUE sculpted meadow-grass tuft framing matching static_04 & static_05!
      - Continuous horseshoe angular perimeter (upper-right -> bottom -> upper-left; ZERO diagonal corner gaps,
        ZERO top-center hanging palm bangs, ZERO square blunt fence planks, ZERO soft blurry faded tips!)
      - Each wild meadow clump pairs broad solid rim-lit foreground stalks (sealing lower corners & bottom edge
        naturally with ZERO triangular bottom leaks!) with fanned crisp tapered dry-brush sub-blades & fine outer tips!
      - Strong sunlit golden-olive rim in Sky 1, warm golden-amber sunlight in Sky 2, and crisp cool moonlit
        slate-blue rim in Sky 4 & Sky 5 (matching static_05's sculptural nocturnal grass volume!).
    """
    amix = float(sky["ambient_mix"])
    is_night = (amix >= 0.45)
    is_sky2 = (not is_night) and (float(sky["grass_tint"][0]) > 1.06)

    if not is_night:
        c_deep = pal.grass_color_for_sky(pal.GRASS_DARK * 0.72, sky)
        c_mid  = pal.grass_color_for_sky(pal.GRASS_DARK * 0.40 + pal.GRASS_MID * 0.60, sky)
        c_lit  = pal.grass_color_for_sky(pal.GRASS_MID * 0.68 + pal.GRASS_BRIGHT * 0.32, sky)
        for arr in (c_deep, c_mid, c_lit):
            arr[0] = min(0.92, max(arr[0] * (1.16 if is_sky2 else 1.12), arr[1] * (0.99 if is_sky2 else 0.94)))
            arr[2] = min(arr[2] * (0.30 if is_sky2 else 0.36), arr[1] * 0.36)
        c_rim = pal.grass_color_for_sky(pal.GRASS_BRIGHT * 1.02, sky)
        if is_sky2:
            c_rim = np.clip(c_rim * np.array([1.18, 1.06, 0.36], dtype=np.float32) + np.array([0.08, 0.05, 0.0], dtype=np.float32), 0.10, 0.94)
        else:
            c_rim = np.clip(c_rim * np.array([1.14, 1.04, 0.36], dtype=np.float32), 0.08, 0.92)
    else:
        # Authentic static_05 deep midnight-indigo stems + crisp moonlit slate-blue backlit edge highlight!
        z_ref = np.minimum(sky["zenith"], np.array([0.14, 0.23, 0.44], dtype=np.float32))
        c_deep = np.clip(z_ref * np.array([0.40, 0.39, 0.52], dtype=np.float32), 0.042, 0.16)
        c_mid  = np.clip(z_ref * np.array([0.48, 0.47, 0.62], dtype=np.float32), 0.048, 0.20)
        c_lit  = np.clip(z_ref * np.array([0.56, 0.55, 0.72], dtype=np.float32), 0.054, 0.24)
        # Clear cool moonlit slate-blue rim (matches static_05 left/bottom backlit stems -> 0% cyan/teal!)
        c_rim  = np.clip(sky["mid_sky"] * np.array([0.82, 0.80, 0.96], dtype=np.float32) + np.array([0.05, 0.05, 0.07], dtype=np.float32), 0.18, 0.58)

    rot_rad = math.radians(roll_deg) if shot == "F2" else 0.0
    ca, sa_r = math.cos(rot_rad), math.sin(rot_rad)
    cx_s, cy_s = 0.5 * W, 0.5 * H

    def rot_pt(px, py):
        if abs(rot_rad) < 1e-4:
            return px, py
        rx, ry = px - cx_s, py - cy_s
        return cx_s + rx * ca - ry * sa_r, cy_s + rx * sa_r + ry * ca

    if shot == "F2":
        ocx, ocy = 0.50 * W, 0.49 * H
        base_rx, base_ry = 0.455 * H, 0.455 * H
    else:
        # Generous ~74% open zenith sky window matching static_04 / static_05 (bottom grass sits cleanly at y~66-76% H!)
        ocx, ocy = 0.500 * W, 0.435 * H
        base_rx, base_ry = 0.455 * W, 0.455 * H

    def opening_rad(theta):
        if shot == "F2":
            mod = (
                1.00
                + 0.055 * math.cos(3.0 * theta + 0.5)
                + 0.048 * math.sin(5.0 * theta - 0.8)
                + 0.032 * math.cos(7.0 * theta + 1.1)
            )
            return base_rx * mod, base_ry * mod
        # Strong irregular wild-meadow clump modulation (distinct tall tufts & open valleys like static_04/05!)
        mod = (
            1.00
            - 0.06 * math.sin(theta)
            + 0.085 * math.cos(4.0 * theta + 0.55)
            + 0.065 * math.sin(7.0 * theta - 0.90)
            + 0.042 * math.cos(11.0 * theta + 1.35)
        )
        # Keep upper-left & upper-right side flanks delicately airy like static_04/05 (not sticking far across top corners!)
        if math.sin(theta) < -0.10:
            mod *= (1.0 + 0.14 * min(1.0, (-math.sin(theta) - 0.10) / 0.35))
        return base_rx * mod, base_ry * mod

    flat_b = brushes["flat"]
    flat_v = brushes.get("flat_val")
    sweep_b = brushes["sweep"]
    sweep_v = brushes.get("sweep_val")

    t_phys = float(frame_idx) / 12.0  # content_f12 (strictly 12fps twos!)
    is_gale = (shot == "F2")
    wind_amp = 1.0 if is_gale else 0.14

    rng = np.random.default_rng(16202073 if shot != "F2" else 16202022)

    def border_root_pt(cos_t, sin_t, margin_frac):
        tx_hit = ((W - ocx) / cos_t) if cos_t > 1e-4 else ((-ocx / cos_t) if cos_t < -1e-4 else 1e9)
        ty_hit = ((H - ocy) / sin_t) if sin_t > 1e-4 else ((-ocy / sin_t) if sin_t < -1e-4 else 1e9)
        t_rect = min(max(tx_hit, 10.0), max(ty_hit, 10.0))
        d_root = t_rect + margin_frac * W
        return ocx + cos_t * d_root, ocy + sin_t * d_root

    # Continuous horseshoe angular arc on F5/F4b: theta in [-26 deg, +206 deg] (in screen coords where +Y is DOWN!)
    th_start = 0.0 if shot == "F2" else math.radians(-26.0)
    th_span = (2.0 * math.pi) if shot == "F2" else math.radians(232.0)

    layer_specs = [
        # (name, n_clumps, n_sub, hw_r_f, hw_t_f, reach_m, body_col, rim_col, flex, sag_lo, sag_hi)
        ("far_tips",  58, 4, 0.0052, 0.00055, 0.90, c_lit,  None,  0.76, 0.03, 0.10),
        ("mid_tufts", 52, 4, 0.0102, 0.00085, 0.98, c_mid,  c_rim, 0.94, 0.03, 0.11),
        ("near_stem", 48, 3, 0.0175, 0.00140, 1.06, c_deep, c_rim, 1.08, 0.03, 0.09),
    ]

    for l_idx, (lname, n_clumps, n_sub, hw_r_f, hw_t_f, reach_m, c_body, c_rim, flex, sag_lo, sag_hi) in enumerate(layer_specs):
        for ci in range(n_clumps):
            u_c = (ci + float(rng.uniform(0.12, 0.88))) / float(n_clumps)
            th_base = th_start + th_span * u_c
            cos_t, sin_t = math.cos(th_base), math.sin(th_base)

            if shot == "F2":
                d_r = 0.62 * W + rng.uniform(0.04, 0.10) * W
                rx_root = ocx + cos_t * d_r
                ry_root = ocy + sin_t * d_r
            else:
                rx_root, ry_root = border_root_pt(cos_t, sin_t, float(rng.uniform(0.038, 0.085)))
                if ry_root < 0.02 * H:
                    ry_root = float(rng.uniform(0.02, 0.10)) * H

            op_rx, op_ry = opening_rad(th_base)
            clump_burst = 0.90 + 0.18 * math.sin(th_base * 8.0 + 0.8 * l_idx)
            tip_rad_mul = reach_m * clump_burst * float(rng.uniform(0.86, 1.14))

            x_wind = cos_t * 1.35 + sin_t * 0.35
            gust_1 = math.sin(3.40 * t_phys - 2.40 * x_wind + 0.17 * ci)
            gust_2 = math.sin(5.51 * t_phys - 3.85 * x_wind + 1.23 + 0.09 * ci)
            gust_3 = math.cos(2.09 * t_phys - 1.30 * x_wind - 0.65)
            gust_val = (0.30 + 0.52 * gust_1 + 0.28 * gust_2 + 0.20 * gust_3) * wind_amp * flex

            # Gentle natural outward/windward curve per tuft
            clump_curve_sgn = 1.0 if ((ci % 3) != 0) else -1.0

            # First paint one thick solid anchoring stem in near/mid layers to seal bottom & corners seamlessly!
            if l_idx >= 1:
                tx_st = ocx + cos_t * (op_rx * min(tip_rad_mul * 1.06, 1.18))
                ty_st = ocy + sin_t * (op_ry * min(tip_rad_mul * 1.06, 1.18))
                # Pull anchoring stalk tip slightly back from outermost feather tip so tapered bristle tips lead naturally!
                vx_s, vy_s = (tx_st - rx_root) * 0.86, (ty_st - ry_root) * 0.86
                sw_s = gust_val * 0.065
                cs_s, sn_s = math.cos(sw_s), math.sin(sw_s)
                x0_s, y0_s = rot_pt(rx_root, ry_root)
                x1_s, y1_s = rot_pt(rx_root + vx_s * cs_s - vy_s * sn_s, ry_root + vx_s * sn_s + vy_s * cs_s)
                L_s = math.hypot(x1_s - x0_s, y1_s - y0_s)
                sag_s = (clump_curve_sgn * float(rng.uniform(sag_lo, sag_hi * 0.85)) + 0.035 * gust_val) * L_s
                b_id_s = (ci * 5 + l_idx * 3) % len(flat_b)
                v_tex_s = flat_v[b_id_s] if flat_v is not None else None
                c_s = np.clip(c_body * float(rng.uniform(0.92, 1.04)), 0.040, 0.93).astype(np.float32)
                _draw_tapered_blade(
                    canvas, x0_s, y0_s, x1_s, y1_s, sag_s,
                    hw_r_f * W * float(rng.uniform(1.18, 1.48)), hw_t_f * W * 1.05,
                    None, c_s, col_rim=(c_rim if (ci % 2 == 0) else None), alpha=1.0,
                    val_tex=v_tex_s, val_strength=(0.038 if is_night else 0.060),
                    sample_bilinear_fn=sample_bilinear_fn, dry_tip=False,
                )

            # Now fan crisp tapered bristle-tuft blades out of the clump (exact static_04 / static_05 vitality!)
            for bi in range(n_sub):
                fan_off = (bi - 0.5 * (n_sub - 1)) * float(rng.uniform(0.022, 0.048))
                th_b = th_base + fan_off
                len_jit = float(rng.uniform(0.84, 1.18))
                tang_off = clump_curve_sgn * float(rng.uniform(0.008, 0.026)) * W
                tx_base = ocx + math.cos(th_b) * (op_rx * tip_rad_mul * len_jit) - math.sin(th_b) * tang_off
                ty_base = ocy + math.sin(th_b) * (op_ry * tip_rad_mul * len_jit) + math.cos(th_b) * tang_off

                b_gust = gust_val + 0.20 * math.sin(4.73 * t_phys - 2.40 * x_wind + 0.38 * bi + 0.21 * ci) * wind_amp * flex
                sway_ang = b_gust * 0.075
                # Slight lateral root spread along border so neighboring bases pack solid (ZERO bottom sky triangles!)
                r_off = (bi - 0.5 * (n_sub - 1)) * hw_r_f * W * 0.85
                rx_b = rx_root - sin_t * r_off
                ry_b = ry_root + cos_t * r_off
                vx_0, vy_0 = tx_base - rx_b, ty_base - ry_b
                cs_w, sn_w = math.cos(sway_ang), math.sin(sway_ang)
                tx_p = rx_b + vx_0 * cs_w - vy_0 * sn_w
                ty_p = ry_b + vx_0 * sn_w + vy_0 * cs_w

                x0, y0 = rot_pt(rx_b, ry_b)
                x1, y1 = rot_pt(tx_p, ty_p)

                L_b = math.hypot(x1 - x0, y1 - y0)
                sag = (clump_curve_sgn * float(rng.uniform(sag_lo, sag_hi)) + 0.040 * b_gust) * L_b

                # Mix broad meadow stems + finer splintered outer tips inside each tuft!
                w_var = float(rng.uniform(0.55, 1.18)) if bi > 0 else float(rng.uniform(0.88, 1.25))
                hw_r = hw_r_f * W * w_var
                hw_t = hw_t_f * W * float(rng.uniform(0.75, 1.15))

                b_id = (ci * 7 + bi + l_idx * 3) % len(sweep_b)
                v_tex = (flat_v[b_id % len(flat_v)] if l_idx == 2 else sweep_v[b_id]) if (flat_v is not None and sweep_v is not None) else None

                c_j = np.clip(c_body * float(rng.uniform(0.93, 1.07)), 0.040, 0.93).astype(np.float32)
                use_rim = c_rim if (c_rim is not None and bi == 0 and (ci % 2 == 1)) else None
                _draw_tapered_blade(
                    canvas, x0, y0, x1, y1, sag, hw_r, hw_t, None, c_j,
                    col_rim=use_rim, alpha=1.0, val_tex=v_tex, val_strength=(0.036 if is_night else 0.058),
                    sample_bilinear_fn=sample_bilinear_fn, dry_tip=False,
                )


def draw_f3b_hat_and_skirt(canvas, W, H, cam_pos, cam_R, focal_mm, sensor_w_mm,
                           sky, brushes, local_beat, b_state, b_pos_px,
                           project_points_fn, draw_curved_stroke_fn, draw_stamp_fn):
    """Item 15.1 & C4 (chorus1_urgent_rev02_001.md):
    Hand-painted Elma partial white linen skirt hem & woven straw hat with fluttering ribbon
    strictly on 05-03b (Beat 2.0-4.0, f=77..88 — ZERO pixels in F4!).
    Rendered in true 3/4 low perspective matching C4 storyboard camera (z=g+0.60m, pitch=-35 deg, yaw=122 deg)
    so BOTH the draped white skirt hem and the woven straw hat with ribbon read unmistakably during the 1.5-beat hold!
    """
    import terrain_math as tm

    # Physical 3D position on West hollow grass edge directly along C4 camera view (~0.88m away from (-0.15,-0.58,g+0.60))
    g_hat = float(tm.terrain_height(-0.62, 0.16))
    hat_world = np.array([-0.62, 0.16, g_hat + 0.08], dtype=np.float64)

    # Project hat center using CURRENT F3b frame camera (whips smoothly in on f=77..79, dead-still on f=80..88!)
    hx_a, hy_a, hz_a, f_px = project_points_fn(
        hat_world[None, :], cam_pos, cam_R, focal_mm, sensor_w_mm, W, H
    )
    if hz_a[0] < 0.20:
        return
    hx, hy, hz = float(hx_a[0]), float(hy_a[0]), float(hz_a[0])
    # Hat outer brim horizontal radius in world meters (~0.21m -> ~200 px at 1.0m distance!)
    r_brim_px = float(np.clip((0.205 * f_px) / max(hz, 0.35), 40.0, 0.24 * W))
    r_crown_px = r_brim_px * 0.56
    # 3/4 foreshortening ratio for a flat hat lying on grass viewed at -35 deg pitch: sin(35 deg) ≈ 0.58!
    fy_persp = 0.60
    if hx < -r_brim_px * 2.5 or hx > W + r_brim_px * 2.5 or hy < -r_brim_px * 2.5 or hy > H + r_brim_px * 2.5:
        return

    flat_b = brushes["flat"]
    flat_v = brushes.get("flat_val")
    sweep_b = brushes["sweep"]
    sweep_v = brushes.get("sweep_val")

    # =========================================================================
    # 1) Rev02_001 Item 5: Hand-painted WHITE LINEN PLEATED SKIRT HEM
    #    ZERO airbrush gradients! 100% overlapping flat/sweep gouache brushstrokes in
    #    3 crisp Cel cloth value tiers (warm white / cool linen mid / shaded fold) with
    #    authentic dry-brush 飞白 broken edges matching the grass brushwork language!
    # =========================================================================
    sk_white = np.array([0.94, 0.92, 0.87], dtype=np.float32)  # lit warm ivory linen
    sk_mid   = np.array([0.84, 0.83, 0.79], dtype=np.float32)  # mid cool linen
    sk_fold  = np.array([0.64, 0.67, 0.74], dtype=np.float32)  # crisp Cel fold shadow (cool slate-linen)
    sh_col   = (pal.GRASS_DARK * 0.62 + pal.MOON_BLUE * 0.28).astype(np.float32)

    ox, oy = -0.06 * W, 1.15 * H
    # Define 6 distinct angular fabric pleat panels fanning out across the lower-left grass!
    pleat_specs = [
        # (ang_deg, reach_frac_W, tier_color, width_frac_W, sag_mul)
        (-60.0, 0.43, sk_mid,   0.044, -0.05),
        (-51.5, 0.46, sk_white, 0.052, +0.03),
        (-42.5, 0.40, sk_fold,  0.040, -0.04),
        (-34.0, 0.45, sk_white, 0.054, +0.04),
        (-25.5, 0.39, sk_fold,  0.042, -0.03),
        (-17.0, 0.44, sk_white, 0.052, +0.03),
        ( -8.5, 0.40, sk_mid,   0.048, -0.04),
    ]
    # 1a) Cast shadow under skirt hem painted with broad dry-brush flat strokes (NO airbrush!)
    for pi, (ang_d, reach_f, _col, wf, smul) in enumerate(pleat_specs):
        ar = math.radians(ang_d)
        r_end = reach_f * W + 24.0
        sx1 = ox + math.cos(ar) * r_end
        sy1 = oy + math.sin(ar) * r_end
        draw_curved_stroke_fn(
            canvas, ox + 18.0, oy + 12.0, sx1, sy1,
            r_end * smul * 0.5, wf * W * 1.15,
            flat_b[pi % len(flat_b)], sh_col, None, 0.46,
            val_mod_tex=flat_v[pi % len(flat_v)] if flat_v is not None else None, val_strength=0.05
        )
    # 1b) Solid Cel under-fill of skirt panels using bold overlapping flat gouache strokes!
    for pi, (ang_d, reach_f, col_p, wf, smul) in enumerate(pleat_specs):
        ar = math.radians(ang_d)
        r_end = reach_f * W * 1.04
        px1 = ox + math.cos(ar) * r_end
        py1 = oy + math.sin(ar) * r_end
        # First pass: broad flat gouache block establishing crisp linen plane
        draw_curved_stroke_fn(
            canvas, ox, oy, px1, py1,
            r_end * smul, wf * W * 1.24,
            flat_b[(pi * 3) % len(flat_b)], col_p, None, 0.98,
            val_mod_tex=flat_v[(pi * 3) % len(flat_v)] if flat_v is not None else None, val_strength=0.075
        )
        # Second pass: slightly offset sister stroke for natural hand-brushed linen fullness & dry-brush hem 飞白!
        ar2 = math.radians(ang_d + 2.8)
        px2 = ox + math.cos(ar2) * (r_end * 0.94)
        py2 = oy + math.sin(ar2) * (r_end * 0.94)
        c_hi = sk_white if (col_p is sk_white) else (sk_mid if col_p is sk_mid else sk_fold)
        draw_curved_stroke_fn(
            canvas, ox + math.cos(ar2) * (0.08 * W), oy + math.sin(ar2) * (0.08 * W), px2, py2,
            r_end * smul * 0.65, wf * W * 0.88,
            flat_b[(pi * 5 + 2) % len(flat_b)], c_hi, None, 0.96,
            val_mod_tex=flat_v[(pi * 5 + 2) % len(flat_v)] if flat_v is not None else None, val_strength=0.085
        )
    # 1c) Crisp dark Cel fold crease strokes along pleat valleys + cohesive hand-brushed scalloped hem (ZERO detached dashes!)
    for pi in range(len(pleat_specs) - 1):
        a0, r0 = math.radians(pleat_specs[pi][0]), pleat_specs[pi][1] * W
        a1, r1 = math.radians(pleat_specs[pi + 1][0]), pleat_specs[pi + 1][1] * W
        if pi in (1, 3, 5):
            am = 0.5 * (a0 + a1)
            rm = min(r0, r1) * 0.90
            draw_curved_stroke_fn(
                canvas, ox + math.cos(am) * (0.12 * W), oy + math.sin(am) * (0.12 * W),
                ox + math.cos(am) * rm, oy + math.sin(am) * rm,
                rm * 0.02, 0.012 * W,
                sweep_b[pi % len(sweep_b)], sk_fold, None, 0.90,
                val_mod_tex=sweep_v[pi % len(sweep_v)] if sweep_v is not None else None, val_strength=0.06
            )

    # 2) Cast shadow on grass beneath the woven straw hat
    draw_stamp_fn(canvas, hx + r_brim_px * 0.12, hy + r_brim_px * 0.16,
                  r_brim_px * 1.06, r_brim_px * fy_persp * 1.05, 0.04,
                  brushes["ink_alpha"][0], sh_col, alpha_scale=0.52)

    # 3) Woven warm-gold straw hat in true 3/4 low perspective (smooth solid gouache ellipses — ZERO radial spikes/dots!)
    straw_lit  = np.array([0.90, 0.79, 0.50], dtype=np.float32)
    straw_mid  = np.array([0.76, 0.63, 0.37], dtype=np.float32)
    straw_dark = np.array([0.54, 0.45, 0.30], dtype=np.float32)
    # Rev02_001 Item 5: LIGHT WARM PAPER-WHITE / CREAM SILK RIBBON (STRICTLY NO BLUE! Moonlit blue is reserved!)
    band_lit   = np.array([0.94, 0.92, 0.85], dtype=np.float32)  # warm paper-white silk ribbon!
    band_shad  = np.array([0.79, 0.76, 0.68], dtype=np.float32)  # warm linen-cream shaded underside

    # 3a) Wide continuous circular straw brim (layered gouache discs, strictly spatter-free stamp 0!)
    draw_stamp_fn(canvas, hx, hy, r_brim_px * 1.00, r_brim_px * fy_persp * 1.00, 0.02,
                  brushes["ink_alpha"][0], straw_mid, edge_tex=brushes["ink_edge"][0], col_edge=straw_dark,
                  alpha_scale=0.98, val_tex=brushes["ink_var"][0], val_strength=0.18)
    draw_stamp_fn(canvas, hx - r_brim_px * 0.10, hy - r_brim_px * 0.04,
                  r_brim_px * 0.84, r_brim_px * fy_persp * 0.82, -0.05,
                  brushes["ink_alpha"][0], straw_lit, alpha_scale=0.72,
                  val_tex=brushes["ink_var"][0], val_strength=0.14)
    draw_stamp_fn(canvas, hx + r_crown_px * 0.18, hy + r_crown_px * 0.10,
                  r_crown_px * 1.12, r_crown_px * fy_persp * 1.10, 0.0,
                  brushes["ink_alpha"][0], straw_dark, alpha_scale=0.45)

    # 3b) Smooth raised woven crown dome + light warm-cream silk hatband hugging crown base!
    crown_h_px = r_brim_px * 0.34
    draw_stamp_fn(canvas, hx, hy - crown_h_px * 0.05,
                  r_crown_px * 1.07, r_crown_px * fy_persp * 1.07, 0.0,
                  brushes["ink_alpha"][0], straw_dark, alpha_scale=0.68)
    draw_stamp_fn(canvas, hx, hy - crown_h_px * 0.12,
                  r_crown_px * 1.05, r_crown_px * fy_persp * 1.05, 0.0,
                  brushes["ink_alpha"][0], band_lit, edge_tex=brushes["ink_edge"][0], col_edge=band_shad, alpha_scale=0.98)
    # Stacked smooth straw crown dome rising upward above the light ribbon band (spatter-free stamp 0!)
    for lv in range(1, 7):
        frac = lv / 6.0
        cy_lv = hy - crown_h_px * (0.16 + 0.84 * frac)
        rx_lv = r_crown_px * (1.00 - 0.12 * (frac ** 1.3))
        ry_lv = rx_lv * fy_persp
        c_lv = (straw_mid * (1.0 - 0.65 * frac) + straw_lit * (0.65 * frac)).astype(np.float32)
        draw_stamp_fn(canvas, hx, cy_lv, rx_lv, ry_lv, 0.0,
                      brushes["ink_alpha"][0], c_lv,
                      edge_tex=brushes["ink_edge"][0] if lv == 6 else None,
                      col_edge=straw_dark if lv == 6 else None,
                      alpha_scale=0.97, val_tex=brushes["ink_var"][0], val_strength=0.15)
    draw_stamp_fn(canvas, hx - r_crown_px * 0.22, hy - crown_h_px * 0.88,
                  r_crown_px * 0.54, r_crown_px * fy_persp * 0.56, -0.15,
                  brushes["ink_alpha"][0], straw_lit, alpha_scale=0.65)

    # 4) Delicate light warm-cream silk ribbon tails that LIFT ONCE and SETTLE cleanly during the 1.5-beat hold!
    t_hold = float(np.clip((local_beat - 2.50) / 1.25, 0.0, 1.0))
    flutter = math.sin(math.pi * t_hold) ** 1.6
    rib_x0 = hx + r_crown_px * 0.88
    rib_y0 = hy - crown_h_px * 0.08 + r_crown_px * fy_persp * 0.24
    for r_i, (len_m, ang_base, lift_m) in enumerate([(1.32, 0.17, -0.34), (1.02, 0.36, -0.22)]):
        ang = ang_base + lift_m * flutter
        rx1 = rib_x0 + math.cos(ang) * r_brim_px * len_m
        ry1 = rib_y0 + math.sin(ang) * r_brim_px * len_m
        sag_r = r_brim_px * (0.055 + 0.075 * flutter) * (-1.0 if r_i == 0 else 1.0)
        # Soft cast shadow beneath the light cream ribbon so it reads clearly over bright sunlit grass!
        draw_curved_stroke_fn(canvas, rib_x0, rib_y0 + 5.0, rx1, ry1 + 6.0 + 16.0 * flutter,
                              sag_r * 0.55, r_brim_px * 0.034, flat_b[r_i], sh_col, None, 0.36 + 0.14 * flutter)
        c_rib = band_lit if r_i == 0 else band_shad
        draw_curved_stroke_fn(canvas, rib_x0, rib_y0, rx1, ry1, sag_r, r_brim_px * 0.038,
                              flat_b[r_i], c_rib, band_lit, 0.97)


def draw_f6_bottom_grass_fringe(canvas, W, H, sky, brushes, pitch_deg,
                                b_state=0, b_pos_px=1.0, sample_bilinear_fn=None):
    """DEPRECATED (chorus1_revision_03.md Item 2d):
    Screen-pinned grass fringe revoked by director (2026-11-27). All scene geometry MUST live in
    3D world space and slide naturally out of frame under camera tilt perspective."""
    return


