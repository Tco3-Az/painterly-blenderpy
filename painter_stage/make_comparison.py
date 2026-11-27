"""Deliverable 4 helper: Build side-by-side comparison sheet (First Round vs Best Round)
for all 6 visual anchors, cleanly organized in a 2-column (First | Best) x 6-row layout.
"""
import os
import argparse
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/antigravity/chorus1_experiment"


def make_v1_vs_best(first_dir, best_dir, out_png):
    cw, ch = 640, 360
    pad = 12
    header = 38
    W = cw * 2 + pad * 3
    H = (ch + pad) * 6 + header + pad
    sheet = Image.new("RGB", (W, H), (28, 32, 42))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except Exception:
        font = ImageFont.load_default()

    draw.text((pad + 10, 8), "First Version (Initial Round)", fill=(239, 235, 225), font=font)
    draw.text((cw + pad * 2 + 10, 8), "Best Version (Final Passed)", fill=(201, 212, 106), font=font)

    for idx, aid in enumerate([1, 2, 3, 4, 5, 6]):
        y0 = header + idx * (ch + pad)
        p_first = os.path.join(first_dir, f"anchor_{aid}.png")
        p_best = os.path.join(best_dir, f"anchor_{aid}.png")
        for col_i, p in enumerate([p_first, p_best]):
            x0 = pad + col_i * (cw + pad)
            if os.path.exists(p):
                im = Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS)
                sheet.paste(im, (x0, y0))
            else:
                draw.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(55, 58, 66))
                draw.text((x0 + 20, y0 + ch // 2), f"Anchor {aid} (N/A)", fill=(200, 200, 200), font=font)
            draw.rectangle([x0 + 6, y0 + 6, x0 + 122, y0 + 34], fill=(20, 24, 34))
            draw.text((x0 + 12, y0 + 9), f"Anchor {aid}", fill=(241, 238, 228), font=font)

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    sheet.save(out_png)
    print(f"Saved First vs Best anchor comparison -> {out_png}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", required=True)
    ap.add_argument("--best", default=os.path.join(ROOT, "best", "anchors"))
    ap.add_argument("--out", default=os.path.join(ROOT, "best", "anchors", "comparison_first_vs_best.png"))
    args = ap.parse_args()
    make_v1_vs_best(args.first, args.best, args.out)
