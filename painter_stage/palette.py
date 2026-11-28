"""Section 3 color palette, 5 skies, aerial perspective, and strict color-boundary checks."""
import numpy as np


def hex_to_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32) / 255.0


# Core palette (Section 3.2)
GRASS_BRIGHT = hex_to_rgb("#C9D46A")
GRASS_MID    = hex_to_rgb("#9CAE4C")
GRASS_DARK   = hex_to_rgb("#5F7838")
GRASS_FAR    = hex_to_rgb("#AEBB76")
FLOWER_WHITE = hex_to_rgb("#F1EEE4")
FLOWER_CORE  = hex_to_rgb("#E6D9A8")
TREE_TRUNK   = hex_to_rgb("#5A4E44")
PAPER_COLOR  = hex_to_rgb("#EFEBE1")
MOON_BLUE      = hex_to_rgb("#24397A")
INK_NIGHT_CORE = hex_to_rgb("#7498EE")  # Item 8/16.1: crisp matte ultramarine (clear in B&W, NO glowing bulb/cyan!)
INK_NIGHT_RIM  = hex_to_rgb("#1E3892")  # Item 8: bold darker settled ultramarine ink rim outlining every drop
PLACEHOLDER_GREY = hex_to_rgb("#525763")

# Canopy: same 3 grass tiers, darkened one step toward moonlit blue (never black/grey)
CANOPY_BRIGHT = GRASS_BRIGHT * 0.78 + MOON_BLUE * 0.14
CANOPY_MID    = GRASS_MID * 0.74 + MOON_BLUE * 0.18
CANOPY_DARK   = GRASS_DARK * 0.68 + MOON_BLUE * 0.25

# Five skies (1-indexed keys 1..5)
# Revision 01_004 & Rev02_001 Item 7:
#   - Sky 2: Airy pale sunlit gold zenith transitioning smoothly toward brighter warmer amber-gold horizon (1 tier lighter!)
SKIES = {
    1: {
        "name": "EarlySummerClearBlue",
        "zenith":      hex_to_rgb("#6592C8"),  # static_01 restrained airy Swedish summer blue
        "mid_sky":     hex_to_rgb("#9EBCD9"),
        "horizon":     hex_to_rgb("#DCE6EE"),
        "cloud_light": hex_to_rgb("#F4F1E8"),  # warm sunlit cream gouache
        "cloud_dark":  hex_to_rgb("#A9B7D2"),  # sculptural cool periwinkle-slate cloud underside (matches static_01 volume!)
        "sea_line":    hex_to_rgb("#E6EEF3"),
        "sun_dir":     np.array([-0.58, -0.58, 0.57], dtype=np.float32),
        "grass_tint":  np.array([1.00, 1.00, 1.00], dtype=np.float32),
        "ambient_mix": 0.0,
    },
    2: {
        "name": "AfternoonWarmGold",
        "zenith":      hex_to_rgb("#E5DEAC"),  # Item 7: 1 tier lighter airy sunlit pale gold zenith (zero cool grey/flat sand!)
        "mid_sky":     hex_to_rgb("#F4E39E"),  # luminous sunlit afternoon gold
        "horizon":     hex_to_rgb("#FCCC6C"),  # noticeably warmer & brighter golden sunlit glow toward horizon
        "cloud_light": hex_to_rgb("#FCF5DE"),
        "cloud_dark":  hex_to_rgb("#A6AABF"),  # soft cool slate underside contrasting warm gold
        "sea_line":    hex_to_rgb("#F9DC88"),
        "sun_dir":     np.array([-0.78, -0.45, 0.34], dtype=np.float32),
        "grass_tint":  np.array([1.10, 1.02, 0.72], dtype=np.float32),  # golden bright grass!
        "ambient_mix": 0.16,
    },
    3: {
        "name": "DuskTwilightPurple",
        "zenith":      hex_to_rgb("#3B4677"),  # Item 10: cool grey-violet infused with moonlit blue (ZERO pink!)
        "mid_sky":     hex_to_rgb("#56608C"),  # cool blue-grey lavender above 20 deg (B >> R > G -> strictly non-pink!)
        "horizon":     hex_to_rgb("#DF9F69"),  # warm orange strictly restricted to low horizon (<20 deg)
        "cloud_light": hex_to_rgb("#ECC596"),  # warm orange glow on clouds ONLY
        "cloud_dark":  hex_to_rgb("#485784"),  # cool moonlit-blue slate underside (Item 12.3!)
        "sea_line":    hex_to_rgb("#E7B17F"),
        "sun_dir":     np.array([-0.96, -0.18, 0.14], dtype=np.float32),
        "grass_tint":  np.array([0.80, 0.74, 0.72], dtype=np.float32),
        "ambient_mix": 0.38,
    },
    4: {
        "name": "WhiteNightDeepBlue",
        "zenith":      hex_to_rgb("#161E36"),  # Item 16.1: lower-saturation dark night indigo -> blue reserved for ink drops!
        "mid_sky":     hex_to_rgb("#242E4B"),
        "horizon":     hex_to_rgb("#3C4766"),
        "cloud_light": hex_to_rgb("#354160"),  # Item 16.1: night clouds muted dark (luma ~63 << ink drop luma ~160!)
        "cloud_dark":  hex_to_rgb("#1B233D"),
        "sea_line":    hex_to_rgb("#465272"),
        "sun_dir":     np.array([-0.60, -0.50, 0.40], dtype=np.float32),
        "grass_tint":  np.array([0.36, 0.44, 0.62], dtype=np.float32),
        "ambient_mix": 0.68,
    },
    5: {
        "name": "DeepestBlue",
        "zenith":      hex_to_rgb("#0F162A"),  # Item 16.1: deep muted slate-navy night sky (luma ~23)
        "mid_sky":     hex_to_rgb("#18213B"),
        "horizon":     hex_to_rgb("#283250"),
        "cloud_light": hex_to_rgb("#26314F"),  # Item 16.1: clouds almost melt into night sky (luma ~49 << ink drop luma ~160!)
        "cloud_dark":  hex_to_rgb("#131B32"),
        "sea_line":    hex_to_rgb("#303B5C"),
        "sun_dir":     np.array([-0.60, -0.50, 0.40], dtype=np.float32),
        "grass_tint":  np.array([0.24, 0.31, 0.50], dtype=np.float32),
        "ambient_mix": 0.80,
    },
}


def get_sky(sky_id: int) -> dict:
    return SKIES[int(sky_id)]


def blend_skies(sky_a: int, sky_b: int, t: float) -> dict:
    """Linearly interpolate two sky configs (used during F5 sky transitions)."""
    t = float(np.clip(t, 0.0, 1.0))
    a = SKIES[int(sky_a)]
    b = SKIES[int(sky_b)]
    out = {"name": f"{a['name']}->{b['name']}"}
    for k in ("zenith", "mid_sky", "horizon", "cloud_light", "cloud_dark", "sea_line", "sun_dir", "grass_tint"):
        out[k] = a[k] * (1.0 - t) + b[k] * t
    out["sun_dir"] = out["sun_dir"] / (np.linalg.norm(out["sun_dir"]) + 1e-8)
    out["ambient_mix"] = a["ambient_mix"] * (1.0 - t) + b["ambient_mix"] * t
    return out


def shade_toward_moonblue(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Darken a color by shifting toward moonlit blue instead of black/grey."""
    return rgb * (1.0 - amount) + MOON_BLUE * (amount * 0.72)


def grass_color_for_sky(base_rgb: np.ndarray, sky: dict, cloud_shadow: float = 0.0) -> np.ndarray:
    """Adjust grass color for sky mood and cloud shadow (strictly avoiding cyan shift)."""
    c = base_rgb.copy()
    if cloud_shadow > 0.0:
        dark_target = GRASS_DARK * 0.86 + MOON_BLUE * 0.14
        c = c * (1.0 - 0.65 * cloud_shadow) + dark_target * (0.65 * cloud_shadow)
    mix = sky["ambient_mix"]
    if mix > 0.0:
        warm_olive = base_rgb * sky["grass_tint"]
        warm_olive[2] = min(warm_olive[2], warm_olive[0] * 0.85)
        night_indigo = sky["zenith"] * 0.56 + np.array([0.055, 0.058, 0.095], dtype=np.float32)
        if mix < 0.45:
            # Afternoon warm gold (mix~0.16) keeps bright sunlit warm-gold grass!
            if sky["grass_tint"][0] > 1.03:
                c = c * (1.0 - 0.55 * mix) + warm_olive * (0.55 * mix)
            else:
                c = c * (1.0 - mix * 0.7) + (warm_olive * 0.78) * (mix * 0.7)
        else:
            nt_t = np.clip((mix - 0.45) / 0.35, 0.0, 1.0)
            c = (warm_olive * 0.65) * (1.0 - nt_t) + night_indigo * nt_t
            if c[2] > c[0]:
                c[1] = min(c[1], c[0] + 0.35 * (c[2] - c[0]))
    else:
        c = c * sky["grass_tint"]
    return np.clip(c, 0.04, 0.96)


def apply_aerial_perspective(rgb: np.ndarray, dist: np.ndarray, sky: dict,
                             near_start: float = 35.0, far_scale: float = 320.0,
                             max_fade: float = 0.78) -> np.ndarray:
    """Fade distant colors toward sky horizon (Section 3.2 aerial perspective)."""
    fade = np.clip((dist - near_start) / far_scale, 0.0, 1.0)
    fade = (1.0 - np.exp(-2.2 * fade)) * max_fade
    if np.ndim(dist) > 0:
        fade = fade[..., None]
    return rgb * (1.0 - fade) + sky["horizon"] * fade


def jitter_green_yellow_only(rgb: np.ndarray, u_rand: np.ndarray) -> np.ndarray:
    """Section 3.2: +/-3% brightness jitter; green random shift ONLY toward yellow, never blue."""
    luma_shift = 1.0 + 0.03 * u_rand
    out = rgb * luma_shift[..., None]
    warm = np.maximum(u_rand, 0.0) * 0.025
    out[..., 0] += warm * 0.85
    out[..., 1] += warm * 0.55
    out[..., 2] -= warm * 0.35
    return np.clip(out, 0.04, 0.96)


def sky_gradient_color(elev_rad: np.ndarray, sky: dict) -> np.ndarray:
    """Two-band vertical sky gradient (horizon -> mid_sky @ 24 deg -> zenith @ 90 deg).
    Guarantees Sky 3 warm orange stays strictly below ~20 deg horizon while upper sky stays
    100% cool grey-violet / moonlit blue with ZERO pink RGB midpoint!
    """
    el_deg = np.degrees(np.clip(elev_rad, 0.0, np.pi * 0.5))
    mid = sky.get("mid_sky", 0.5 * (sky["horizon"] + sky["zenith"]))
    # Lower band: 0 deg -> 24 deg (smooth ease from horizon to mid_sky)
    t_lo = np.clip(el_deg / 24.0, 0.0, 1.0)
    t_lo = t_lo * t_lo * (3.0 - 2.0 * t_lo)
    # Upper band: 24 deg -> 90 deg (smooth curve from mid_sky to zenith)
    t_hi = np.clip((el_deg - 24.0) / 66.0, 0.0, 1.0)
    t_hi = np.power(t_hi, 0.78)
    if np.ndim(el_deg) > 0:
        c_lo = sky["horizon"][None, ...] * (1.0 - t_lo[..., None]) + mid[None, ...] * t_lo[..., None]
        c_hi = mid[None, ...] * (1.0 - t_hi[..., None]) + sky["zenith"][None, ...] * t_hi[..., None]
        return np.where((el_deg <= 24.0)[..., None], c_lo, c_hi)
    else:
        if el_deg <= 24.0:
            return sky["horizon"] * (1.0 - t_lo) + mid * t_lo
        return mid * (1.0 - t_hi) + sky["zenith"] * t_hi


def check_forbidden_colors(img_rgb: np.ndarray) -> dict:
    """Audit rendered float32 RGB image [H,W,3] in [0,1] for Section 3.1 forbidden colors."""
    r, g, b = img_rgb[..., 0], img_rgb[..., 1], img_rgb[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    sat = np.where(cmax > 1e-6, delta / (cmax + 1e-6), 0.0)

    hue = np.zeros_like(cmax)
    mask = delta > 1e-5
    mr = mask & (cmax == r)
    mg = mask & (cmax == g) & (~mr)
    mb = mask & (~mr) & (~mg)
    hue[mr] = (60.0 * (((g[mr] - b[mr]) / delta[mr]) % 6.0))
    hue[mg] = (60.0 * (((b[mg] - r[mg]) / delta[mg]) + 2.0))
    hue[mb] = (60.0 * (((r[mb] - g[mb]) / delta[mb]) + 4.0))

    total = img_rgb.shape[0] * img_rgb.shape[1]
    pink_magenta = np.sum((sat > 0.18) & ((hue >= 292.0) & (hue <= 355.0))) / total
    cyan_teal = np.sum((sat > 0.16) & ((hue >= 145.0) & (hue <= 198.0))) / total
    pure_black = np.sum(cmax < 0.02) / total
    pure_white = np.sum(cmin > 0.985) / total

    return {
        "pink_magenta_pct": float(pink_magenta * 100.0),
        "cyan_teal_pct": float(cyan_teal * 100.0),
        "pure_black_pct": float(pure_black * 100.0),
        "pure_white_pct": float(pure_white * 100.0),
        "min_val": float(img_rgb.min()),
        "max_val": float(img_rgb.max()),
        "ok": bool(pink_magenta < 0.001 and cyan_teal < 0.001 and pure_black < 0.001 and pure_white < 0.001),
    }
