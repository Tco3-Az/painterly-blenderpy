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
                        col_rim=None, alpha=0.96, val_tex=None, val_strength=0.04,
                        sample_bilinear_fn=None):
    """Draw ONE wide-root -> tapered-tip painterly grass stroke (NEVER two-ended thin sliver!).
    Optional crisp sunlit/skylit backlit rim highlight along one sky-facing flank (Item 16.2 cue #6, NO glow!).
    """
    H, W, _ = canvas.shape
    dx = x1 - x0
    dy = y1 - y0
    L = math.hypot(dx, dy)
    if L < 4.0 or hw_root < 1.0:
        return
    tx, ty = dx / L, dy / L
    nx, ny = -ty, tx
    mx = 0.5 * (x0 + x1) + sag_px * nx
    my = 0.5 * (y0 + y1) + sag_px * ny
    pad = max(hw_root, hw_tip) + 2.0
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

    # Linearly-to-smoothly tapered half-width: BROAD at off-screen root (u=0), graceful pointed tip at u=1!
    u_c = np.clip(u, 0.0, 1.0)
    hw_u = hw_root * ((1.0 - u_c) ** 0.78) + hw_tip * (u_c ** 0.78)
    if abs(sag_px) > 0.6:
        y_c = (4.0 * sag_px) * u * (1.0 - u)
        slope = (4.0 * sag_px * inv_L) * (1.0 - 2.0 * u)
        v = (d - y_c) / (np.maximum(hw_u, 0.8) * np.sqrt(1.0 + slope * slope))
    else:
        v = d / np.maximum(hw_u, 0.8)

    mask = (u >= 0.0) & (u <= 1.0) & (v >= -1.0) & (v <= 1.0)
    if not mask.any():
        return

    u_m = u[mask]
    v_m = v[mask]
    vf = 0.5 * v_m + 0.5
    # Broad solid root core + crisp brush texture near tip & edges so borders seal solidly with ZERO sky gaps!
    b_a = sample_bilinear_fn(brush_tex, u_m, vf)
    root_solid = np.clip((0.55 - u_m) / 0.30, 0.0, 1.0) * np.clip((0.92 - np.abs(v_m)) / 0.14, 0.0, 1.0)
    raw_a = np.maximum(b_a, root_solid * 0.96)
    # Crisp opaque gouache silhouette cutoff completely eliminates semi-transparent green-over-blue cyan fringe!
    a = np.clip((raw_a - 0.46) / 0.035, 0.0, 1.0) * alpha

    col = np.broadcast_to(col_body[None, :], (len(u_m), 3)).copy()
    if val_tex is not None and val_strength > 1e-4:
        vm = sample_bilinear_fn(val_tex, u_m, vf) * float(val_strength)
        col = np.clip(col * (1.0 + vm[:, None]), 0.035, 0.95)

    # Backlit rim highlight: thin bright pigment line along the sky-facing edge (|v| in [0.70, 0.96], u > 0.18)!
    if col_rim is not None:
        rim_w = np.clip((np.abs(v_m) - 0.70) / 0.24, 0.0, 1.0) * np.clip((u_m - 0.16) / 0.28, 0.0, 1.0)
        col = col * (1.0 - 0.78 * rim_w[:, None]) + col_rim[None, :] * (0.78 * rim_w[:, None])

    patch = canvas[by0:by1, bx0:bx1]
    dst = patch[mask]
    patch[mask] = dst + (col - dst) * a[:, None]


def draw_upward_framing_grass(canvas, W, H, sky, brushes, frame_idx, shot,
                              roll_deg=0.0, cam_field=None, abstraction=0.0,
                              b_state=0, b_pos_px=1.0, sample_bilinear_fn=None):
    """Item 16.2: Dedicated 3-layer dense backlit upward-looking grass framing for F2, F5a, F5d!
    Covers ~45-50% of frame from 3-4 borders with roots strictly OFF-SCREEN, 3 clear width/value tiers
    (>2x width jump each), leaving an organic irregular off-center sky opening converging toward zenith!
    """
    ocx = 0.515 * W
    ocy = 0.425 * H
    base_rx = 0.265 * W
    base_ry = 0.285 * H

    # Color palette for the 3 backlit grass layers reacting smoothly to Skies 1 -> 2 -> 3 -> 4 -> 5!
    amix = float(sky["ambient_mix"])
    if amix < 0.45:
        # Daytime / Afternoon Gold / Twilight backlit warm olive-greens (0.00% cyan over Sky 1!)
        g_far_body  = pal.grass_color_for_sky(pal.GRASS_MID * 0.92 + pal.GRASS_BRIGHT * 0.08, sky)
        g_mid_body  = pal.grass_color_for_sky(pal.GRASS_DARK * 0.86 + pal.GRASS_MID * 0.14, sky)
        g_near_body = pal.grass_color_for_sky(pal.GRASS_DARK * 0.68, sky)
        for arr in (g_far_body, g_mid_body, g_near_body):
            arr[0] = min(0.92, max(arr[0] * 1.26, arr[1] * 1.03))
            arr[2] = min(arr[2] * 0.30, arr[1] * 0.30)
        g_rim = pal.grass_color_for_sky(pal.GRASS_BRIGHT * 1.05, sky)
        g_rim = np.clip(g_rim * np.array([1.18, 1.01, 0.36], dtype=np.float32), 0.06, 0.94)
    else:
        # White Night / Deepest Blue nocturnal backlit grass silhouettes (soft organic moonlit-olive-slate, NOT harsh black spikes!)
        g_far_body  = np.clip(sky["zenith"] * 0.78 + np.array([0.045, 0.062, 0.068], dtype=np.float32), 0.04, 0.42)
        g_mid_body  = np.clip(sky["zenith"] * 0.58 + np.array([0.032, 0.044, 0.052], dtype=np.float32), 0.038, 0.32)
        g_near_body = np.clip(sky["zenith"] * 0.40 + np.array([0.020, 0.028, 0.038], dtype=np.float32), 0.035, 0.22)
        g_rim       = np.clip(sky["horizon"] * 0.82 + np.array([0.05, 0.07, 0.075], dtype=np.float32), 0.08, 0.58)

    rot_rad = math.radians(roll_deg) if shot == "F2" else 0.0
    ca, sa_r = math.cos(rot_rad), math.sin(rot_rad)
    cx_s, cy_s = 0.5 * W, 0.5 * H

    def rot_pt(px, py):
        if abs(rot_rad) < 1e-4:
            return px, py
        rx, ry = px - cx_s, py - cy_s
        return cx_s + rx * ca - ry * sa_r, cy_s + rx * sa_r + ry * ca

    def opening_rad(theta):
        mod = (
            1.00
            + 0.11 * math.cos(theta + 0.45)
            - 0.12 * math.sin(theta - 0.30)
            + 0.13 * math.cos(2.0 * theta - 1.0)
            + 0.10 * math.sin(3.0 * theta + 0.5)
            + 0.07 * math.cos(5.0 * theta - 0.8)
        )
        return base_rx * mod, base_ry * mod

    flat_b = brushes["flat"]
    flat_v = brushes.get("flat_val")
    sweep_b = brushes["sweep"]
    sweep_v = brushes.get("sweep_val")
    bdrag_b = brushes.get("broad_drag", flat_b)

    roll_smear = 0.0
    if shot == "F2" and cam_field is not None:
        roll_smear = float(np.clip(abs(cam_field.get("roll_rad", 0.0)) / 0.14, 0.0, 1.0))
    # Smoothly dampen F2 entry abstraction on grass width so A1->A2 never jumps abruptly!
    abs_k = min(0.55, max(abstraction * 0.35, roll_smear * 0.55))

    rng = np.random.default_rng(16202027 if shot != "F2" else 16202022)

    layer_specs = [
        # (name, n_clumps, blades_per_clump, hw_root_frac_W, hw_tip_frac_W, reach_mul, body_col, rim_col, alpha)
        ("far",  42, 3, 0.011, 0.0024, 0.84, g_far_body,  g_rim, 0.93),
        ("mid",  38, 4, 0.026, 0.0048, 0.98, g_mid_body,  g_rim, 0.96),
        ("near", 34, 4, 0.058, 0.0115, 1.12, g_near_body, g_rim, 0.99),
    ]

    for l_idx, (lname, n_clumps, n_blades, hw_r_f, hw_t_f, reach_m, c_body, c_rim, alp) in enumerate(layer_specs):
        # NEVER abruptly drop clumps mid-shot (eliminates A1->A2 / A5->A6 thickness jump!)
        w_boost = 1.0 + 0.24 * abs_k

        for ci in range(n_clumps):
            th_base = (2.0 * math.pi * (ci + rng.uniform(-0.28, 0.28))) / float(n_clumps)
            is_top_center = (math.sin(th_base) < -0.84) and (abs(math.cos(th_base)) < 0.36)
            if is_top_center and l_idx == 2 and (ci % 2 == 0):
                continue

            cos_t, sin_t = math.cos(th_base), math.sin(th_base)
            dist_out = max(0.84 * W, 0.88 * H) + rng.uniform(0.06, 0.16) * W
            rx_root = ocx + cos_t * dist_out
            ry_root = ocy + sin_t * dist_out

            op_rx, op_ry = opening_rad(th_base)
            tip_rad_mul = reach_m * float(rng.uniform(0.86, 1.14))

            br_dx = float(rng.uniform(-1.0, 1.0)) * b_pos_px * (1.2 if l_idx == 2 else 0.7) * math.sin(b_state * 2.1 + ci)
            br_dy = float(rng.uniform(-1.0, 1.0)) * b_pos_px * (1.2 if l_idx == 2 else 0.7) * math.cos(b_state * 1.9 + ci)

            # Organic clump sway direction so blades curve gracefully like wild grass (NEVER laser-straight manga spikes!)
            clump_curve_sgn = 1.0 if (ci % 2 == 0) else -1.0
            for bi in range(n_blades):
                fan_off = (bi - 0.5 * (n_blades - 1)) * float(rng.uniform(0.048, 0.078))
                th_b = th_base + fan_off
                len_jit = float(rng.uniform(0.82, 1.18))
                # Gentle tangential tip droop makes blades look unmistakably botanical & swaying!
                tang_off = clump_curve_sgn * float(rng.uniform(0.035, 0.085)) * W
                tx_p = ocx + math.cos(th_b) * (op_rx * tip_rad_mul * len_jit) - math.sin(th_b) * tang_off + br_dx
                ty_p = ocy + math.sin(th_b) * (op_ry * tip_rad_mul * len_jit) + math.cos(th_b) * tang_off + br_dy

                x0, y0 = rot_pt(rx_root, ry_root)
                x1, y1 = rot_pt(tx_p, ty_p)

                L_b = math.hypot(x1 - x0, y1 - y0)
                # Natural curved grass blade arch (0.09..0.16 * L_b -> reads clearly as organic bending grass!)
                sag = clump_curve_sgn * float(rng.uniform(0.075, 0.155)) * L_b * (1.0 - 0.45 * abs_k)

                if shot == "F2" and roll_smear > 0.12:
                    rrx, rry = x1 - cx_s, y1 - cy_s
                    rrn = math.hypot(rrx, rry) + 1e-4
                    sgn_r = 1.0 if cam_field.get("roll_rad", 0.0) >= 0.0 else -1.0
                    sm_l = min(0.04 * W, abs(cam_field.get("roll_rad", 0.0)) * rrn * 0.55)
                    x1 += (rry / rrn) * sgn_r * sm_l
                    y1 += (-rrx / rrn) * sgn_r * sm_l

                hw_r = hw_r_f * W * float(rng.uniform(0.82, 1.22)) * w_boost
                hw_t = hw_t_f * W * float(rng.uniform(0.82, 1.25)) * w_boost
                if abs_k > 0.35:
                    # Keep tail broad during motion blur (Item 1.3: >= 60% width!)
                    hw_t = max(hw_t, hw_r * 0.62 * abs_k)

                b_id = (ci * 7 + bi + l_idx * 3) % len(flat_b)
                if abs_k > 0.38:
                    b_tex = bdrag_b[b_id]
                    v_tex = None
                elif l_idx == 2:
                    b_tex = flat_b[b_id]
                    v_tex = flat_v[b_id] if flat_v is not None else None
                else:
                    b_tex = sweep_b[b_id]
                    v_tex = sweep_v[b_id] if sweep_v is not None else None

                # Subtle organic tonal jitter per blade (yellow-warmth only, zero cyan!)
                c_j = np.clip(c_body * float(rng.uniform(0.92, 1.08)), 0.035, 0.94).astype(np.float32)
                use_rim = c_rim if (bi == 0 or bi == n_blades - 1) else None
                _draw_tapered_blade(
                    canvas, x0, y0, x1, y1, sag, hw_r, hw_t, b_tex, c_j,
                    col_rim=use_rim, alpha=alp, val_tex=v_tex, val_strength=0.045,
                    sample_bilinear_fn=sample_bilinear_fn,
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
    """Rev02_001 Items 3 & 4 (chorus1_revision_02_001.md):
    Dedicated clustered painterly night grass tip fringe strictly confined to the BOTTOM <= 1/4 of screen
    (y >= 0.76 * H — GUARANTEED ZERO grass rods ever entering upper 3/4 of sky during F6a or F6e!).
      - Clustered organic wide-root -> pointed-tip gouache grass tufts rooted strictly off-screen (y_root > H + 30px)
      - Smoothly lowers slightly as pitch climbs 4 deg -> 60 deg, settling into an unmistakable crisp line of
        moonlit-silhouette grass tips across bottom ~10-18% of screen on F6a final beat & ALL of F6e (Anchor 6)!
      - Subtle cool moonlit rim edge (NO glow!) so the grass tips are clearly legible against dark night sky!
    """
    # Pitch factor: 0 at 4 deg (tips reach ~22% from bottom -> y >= 0.78*H), 1 at 60 deg (tips reach ~14% -> y >= 0.85*H)
    t_p = float(np.clip((pitch_deg - 4.0) / 56.0, 0.0, 1.0))
    max_h_frac = 0.215 * (1.0 - t_p) + 0.145 * t_p  # NEVER exceeds 0.22 * H (strictly < 1/4 screen!)

    # Rich dark nocturnal grass silhouette + crisp subtle moonlit-indigo rim so grass tips pop cleanly over Sky 5!
    g_far  = np.clip(sky["zenith"] * 0.58 + np.array([0.025, 0.038, 0.052], dtype=np.float32), 0.035, 0.20)
    g_near = np.clip(sky["zenith"] * 0.34 + np.array([0.015, 0.022, 0.036], dtype=np.float32), 0.035, 0.14)
    g_rim  = np.clip(sky["horizon"] * 1.15 + np.array([0.055, 0.085, 0.135], dtype=np.float32), 0.16, 0.42)

    sweep_b = brushes["sweep"]
    sweep_v = brushes.get("sweep_val")
    flat_b = brushes["flat"]
    flat_v = brushes.get("flat_val")

    rng = np.random.default_rng(6002026)

    # Organic uneven clusters distributed across full bottom width (x in [-0.02 W, 1.02 W]) with slight gaps & height variation!
    cluster_xs = [
        0.02, 0.09, 0.16, 0.25, 0.33, 0.43, 0.52, 0.61, 0.70, 0.79, 0.88, 0.96
    ]
    for l_idx, (c_body, c_rim, n_blades, hw_r_f, hw_t_f, h_mul, alp) in enumerate([
        (g_far,  g_rim, 6, 0.0085, 0.0018, 0.98, 0.94),
        (g_near, g_rim, 5, 0.0155, 0.0028, 0.82, 0.99),
    ]):
        for ci, cx_f in enumerate(cluster_xs):
            cl_h_var = float(rng.uniform(0.72, 1.00))
            cl_curve = 1.0 if (ci % 2 == 0) else -1.0
            for bi in range(n_blades):
                bx_root = (cx_f + float(rng.uniform(-0.042, 0.042))) * W
                by_root = float(H) + float(rng.uniform(32.0, 64.0))
                # Tip height STRICTLY clamped so y_tip >= 0.775 * H (NEVER enters upper 3/4 of screen!)
                tip_h = max_h_frac * h_mul * cl_h_var * float(rng.uniform(0.60, 1.00)) * H
                by_tip = max(0.775 * H, float(H) - tip_h)
                lean_x = cl_curve * float(rng.uniform(0.010, 0.032)) * W + float(rng.uniform(-0.015, 0.015)) * W
                br_dx = float(rng.uniform(-1.0, 1.0)) * b_pos_px * 0.8 * math.sin(b_state * 2.1 + ci + bi)
                bx_tip = bx_root + lean_x + br_dx

                L_b = math.hypot(bx_tip - bx_root, by_tip - by_root)
                sag = cl_curve * float(rng.uniform(0.06, 0.13)) * L_b
                hw_r = hw_r_f * W * float(rng.uniform(0.82, 1.20))
                hw_t = hw_t_f * W * float(rng.uniform(0.80, 1.20))

                b_id = (ci * 5 + bi + l_idx * 3) % len(sweep_b)
                b_tex = flat_b[b_id] if l_idx == 1 else sweep_b[b_id]
                v_tex = (flat_v[b_id] if flat_v is not None else None) if l_idx == 1 else (sweep_v[b_id] if sweep_v is not None else None)
                use_rim = c_rim if (bi in (0, 2, n_blades - 1)) else None
                _draw_tapered_blade(
                    canvas, bx_root, by_root, bx_tip, by_tip, sag, hw_r, hw_t,
                    b_tex, c_body, col_rim=use_rim, alpha=alp, val_tex=v_tex, val_strength=0.05,
                    sample_bilinear_fn=sample_bilinear_fn,
                )

