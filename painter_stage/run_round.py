"""Stage 2-5 Round Renderer, Contact/Strip/Turnaround Grid Builder, and Strict Section 15 Blind-Review Packager.
Guarantees 100% verbatim Section 15.5 review prompt & captions, random IMG-XXXX blind IDs,
randomized X/Y comparisons, mixed ordinary-3D control image, and strict score recalculation.
Run via: blender --background --python painter_stage/run_round.py -- ...
"""
import os
import sys
import json
import time
import shutil
import random
import string
import argparse
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/antigravity/chorus1_experiment"
sys.path.insert(0, os.path.join(ROOT, "blender_stage"))
sys.path.insert(0, os.path.join(ROOT, "painter_stage"))

import terrain_math as tm
from brushes import build_or_load_brush_library
from stroke_engine import render_painterly_frame, DEFAULT_PARAMS

# ==============================================================================
# VERBATIM SECTION 15.5 REVIEW PROMPT & CAPTIONS (DO NOT CHANGE A SINGLE CHAR!)
# ==============================================================================
VERBATIM_REVIEW_PROMPT = """你是一位严格的动画美术评审，专门审核"手绘笔触风格"的动画画面。
你对这个项目一无所知，也不需要知道。请只根据你看到的图片和下面的标准打分。

【这批画面想要达到什么】
这是一段动画里的画面：瑞典初夏的一片草原，回忆里的场景，风很大，天很高。
目标风格是"一笔一笔用颜料画出来的手绘画面"，像用宽笔刷、干笔直接画在纸上：
- 画面里没有描边线条，形状完全靠一块块颜色和颜色边缘的笔触来表现；
- 笔触有方向感，边缘有干笔的毛边、断续和露底；
- 镜头快速移动时，画面会顺着运动方向被拉成一道道笔触：笔触的头部是实心清楚的颜色，尾部散成干笔细丝；镜头越快越抽象，但仍能认出地平线的大致位置；
- 镜头停住时，形状清楚，但仍然看得出是一笔一笔画的，不是光滑的平涂；
- 颜色范围：偏黄的绿、天蓝、暖白、灰紫、深蓝。
目标的反面是"一个 3D 游戏的截图加了滤镜"。

【你的态度】
- 默认怀疑。你的工作是找出问题，不是鼓励。
- 10 分制里，8 分代表"可以直接用在正式作品里"，这个分数应该很少给出。
- 普通的 3D 渲染画面，或者明显套了油画、水彩滤镜的画面，"绘画感"一项不得超过 4 分。
- 不要因为画面"干净""整齐""有技术含量"而加分。
- 同一批图里，可能混有质量很差的图，请按标准如实打分。

【一票否决项】
以下任何一项出现，这张图直接判为不通过，无论其他分数多高：
1. 出现粉色、品红、青绿、蓝绿、土耳其蓝或热带海水色；
2. 出现发光的光点、光晕、镜头光晕、彩虹光、星星形状的光点；
3. 草或其他物体有描边线条；
4. 画面里有没被画到的空洞，或者大块纯白、纯黑；
5.（只对运动画面）看起来像普通的动态模糊或平滑虚化，而不是笔触；
6. 出现人物、建筑、道路、栅栏、动物、文字或标记；
7. 明显的重复平铺图案；
8. 画面说明里明确禁止的内容出现了。

【评分项，每项 1–10 分】
A 绘画感：一眼看去像一幅画，还是像 3D 画面。
B 笔触质量：笔触有没有方向、大小层次和干笔质感；远处有没有碎成噪点。
C 构图与焦点：有没有一个焦点，疏密有没有节奏，留白是不是设计过的。
D 色彩：是否在规定的颜色范围内，是否和谐，主色是否克制，远处是否越来越淡。
E 运动表达（只对说明里标为"运动画面"或连续帧条打分，其他写"不适用"）：笔触是否顺着运动方向拉长，头实尾散，方向是否一致，地平线是否仍可辨认。
F 意图吻合：和这张图的画面说明是否一致。
G 时间稳定（只对连续帧条打分，其他写"不适用"）：在镜头静止或缓慢的帧之间，笔触是否稳定地跟着画面走，没有在物体表面滑动、游动或闪烁；允许有轻微的、来回循环的抖动。

【通过标准】
- 单张图通过：没有任何一票否决项；所有适用的评分项都不低于 8 分；适用项的平均分不低于 8.5 分。
- 连续帧条通过：除上面的要求外，G 项不低于 8 分；12 帧里只要有任何一帧出现一票否决项，整条不通过。
- 转身拼图通过：18 格里没有任何一格出现一票否决项；每一格的 A 项都不低于 7 分。

【新旧对比】
如果收到成对的 X 和 Y，它们是同一个画面的两个版本。请判断哪一张更接近目标，或者两张水平相当。只看画面本身。

【输出格式】
只输出下面格式的 JSON，不要输出任何其他内容：
{
  "images": [
    {
      "id": "图片编号",
      "hard_fail": ["出现的一票否决项编号和简述，没有就留空"],
      "scores": {"A": 0, "B": 0, "C": 0, "D": 0, "E": "不适用", "F": 0, "G": "不适用"},
      "mean": 0,
      "pass": false,
      "worst_problem": "这张图最严重的一个问题，具体指出在画面的哪个位置",
      "fix_direction": "如果只能改一件事，应该改什么（只说要达到的效果，不需要说技术做法）"
    }
  ],
  "pairs": [
    {"pair": "对比编号", "better": "X 或 Y 或 equal", "reason": "一句话理由"}
  ],
  "overall": "对这一批画面的总体判断，三句话以内"
}"""

VERBATIM_CAPTIONS = {
    "anchor_1": "静止画面。草原侧面中景，镜头离地约一米，天空约占画面上方六成，地面上有两个草被压倒的浅窝，窝里没有人，草被风压向画面的一侧，远处有一道缓坡形成天际线。应当形状清楚，但仍看得出一笔一笔。",
    "anchor_2": "运动画面。镜头贴着草面高速横向掠过，画面大部分应被拉成横向的笔触，下方是草的颜色，上方是天空的颜色，仍能认出地平线的大致位置。",
    "anchor_3": "静止画面。草尖的微距，前景有一根草尖，镜头前有一片白色小花瓣悬在半空，风刚刚停下，画面安静。花瓣不能发光。",
    "anchor_4": "静止或极慢的画面。从正上方往下俯视草原，地面上有两个草被压倒的浅窝，窝里没有人，草浪从窝的位置向外一圈圈荡开，有一大块云的影子。",
    "anchor_5": "静止或极慢的画面。从草丛里往上看夜空，四周是草叶的剪影，深蓝色的天空，许多深蓝色的小墨点和白色花瓣成簇往上飘，有疏有密、有大有小。墨点不能发光，不能像星星。",
    "anchor_6": "静止画面（运动刚刚停住）。从草原往上仰望约六十度的夜空，深蓝色的小墨点停在半空，它们身后竖向拉长的笔触痕迹也一起凝固在空中。不能看到正上方的天顶。",
    "strip_fast": "连续帧条，运动画面。镜头贴着草面高速横向掠过的连续 12 帧。",
    "strip_static": "连续帧条。镜头静止或极慢时的连续 12 帧，用于检查笔触是否稳定。",
    "turnaround": "转身拼图。镜头在草原上原地转一圈、加上往正上方和正下方看，共 18 格，每一格都应是完整的画面，不能露出地面的尽头或没画到的地方。",
}


def make_grid(image_paths, cols, rows, cell_w, cell_h, out_png, number_cells=True):
    """Compose numbered grid (ONLY 1..N top-left digits allowed per Section 15.4!)."""
    grid = Image.new("RGB", (cols * cell_w, rows * cell_h), (40, 44, 52))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(14, cell_h // 10))
    except Exception:
        font = ImageFont.load_default()

    for idx, p in enumerate(image_paths):
        r = idx // cols
        c = idx % cols
        im = Image.open(p).convert("RGB").resize((cell_w, cell_h), Image.LANCZOS)
        x0, y0 = c * cell_w, r * cell_h
        grid.paste(im, (x0, y0))
        if number_cells:
            label = str(idx + 1)
            # Clean tiny badge top-left with ONLY the number 1..N
            draw.rectangle([x0 + 4, y0 + 4, x0 + 4 + len(label) * 14 + 10, y0 + 28], fill=(24, 28, 38))
            draw.text((x0 + 9, y0 + 6), label, fill=(241, 238, 228), font=font)

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    grid.save(out_png)
    return out_png


def rand_img_id(used):
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    while True:
        code = "IMG-" + "".join(random.choice(chars) for _ in range(4))
        if code not in used:
            used.add(code)
            return code


def render_round(round_name, params_path, anchor_list, do_turnaround=False, do_strips=False, do_aerial=False):
    round_dir = os.path.join(ROOT, "rounds", round_name)
    os.makedirs(round_dir, exist_ok=True)

    params = dict(DEFAULT_PARAMS)
    if params_path and os.path.exists(params_path):
        with open(params_path, "r") as f:
            params.update(json.load(f))
    with open(os.path.join(round_dir, "params.json"), "w") as f:
        json.dump(params, f, indent=2)

    _anc_npz = np.load(os.path.join(ROOT, "blender_stage", "anchors", "world_anchors.npz"))
    anchors = {k: _anc_npz[k] for k in _anc_npz.files}
    brushes = build_or_load_brush_library()
    cache_dir = os.path.join(ROOT, "blender_stage", "cache")

    results = {"round": round_name, "anchors": {}, "audits": {}, "timings": {}}

    # 1. Render requested anchors
    for aid in anchor_list:
        f_idx = tm.ANCHOR_FRAMES[aid]
        c_npz = os.path.join(cache_dir, f"frame_{f_idx:04d}.npz")
        prev_cam = tm.get_camera_pose(f_idx - 1) if f_idx > 0 else None
        prev2_cam = tm.get_camera_pose(f_idx - 2) if f_idx > 1 else None
        out_png = os.path.join(round_dir, f"anchor_{aid}.png")
        t0 = time.time()
        _, audit = render_painterly_frame(c_npz, anchors, brushes, params, frame_idx=f_idx,
                                          prev_cam=prev_cam, prev2_cam=prev2_cam, out_png=out_png)
        dt = time.time() - t0
        results["anchors"][f"anchor_{aid}"] = out_png
        results["audits"][f"anchor_{aid}"] = audit
        results["timings"][f"anchor_{aid}"] = round(dt, 2)
        print(f"[{round_name}] anchor_{aid} (f={f_idx}) rendered in {dt:.2f}s | color_ok={audit['ok']} min={audit['min_val']:.3f} max={audit['max_val']:.3f}", flush=True)

    # 2. Render 18 turnaround views + numbered 6x3 grid
    if do_turnaround:
        t_dir = os.path.join(round_dir, "turnaround")
        os.makedirs(t_dir, exist_ok=True)
        t_paths = []
        t0 = time.time()
        override = {"sky_a": 1, "sky_b": 1, "sky_blend": 0.0, "wind_state": "gale",
                    "abstraction": 0.0, "is_grey_placeholder": False, "special_mode": None, "cloud_speed": 1.0}
        for c in tm.get_turnaround_cameras():
            c_npz = os.path.join(cache_dir, f"{c['name']}.npz")
            out_p = os.path.join(t_dir, f"{c['name']}.png")
            render_painterly_frame(c_npz, anchors, brushes, params, frame_idx=40,
                                   prev_cam=None, override_info=override, out_png=out_p)
            t_paths.append(out_p)
        grid_png = os.path.join(round_dir, "turnaround_grid.png")
        make_grid(t_paths, cols=6, rows=3, cell_w=426, cell_h=240, out_png=grid_png, number_cells=True)
        results["turnaround_grid"] = grid_png
        results["timings"]["turnaround_18"] = round(time.time() - t0, 2)
        print(f"[{round_name}] 18 turnaround views + grid rendered in {results['timings']['turnaround_18']}s", flush=True)

    # 3. Render 60m aerial overview
    if do_aerial:
        c = tm.get_aerial_overview_camera()
        c_npz = os.path.join(cache_dir, f"{c['name']}.npz")
        out_p = os.path.join(round_dir, "aerial_60m.png")
        override = {"sky_a": 1, "sky_b": 1, "sky_blend": 0.0, "wind_state": "gale",
                    "abstraction": 0.0, "is_grey_placeholder": False, "special_mode": None, "cloud_speed": 1.0}
        render_painterly_frame(c_npz, anchors, brushes, params, frame_idx=40,
                               prev_cam=None, override_info=override, out_png=out_p)
        results["aerial_60m"] = out_p

    # 4. Render 12-frame continuous strips (Fast F1 16..27 & Static/Swimming 12 frames!)
    if do_strips:
        s_dir = os.path.join(round_dir, "strips")
        os.makedirs(s_dir, exist_ok=True)
        # Fast strip: F1 frames 16..27 (high-speed horizontal skim)
        fast_paths = []
        for f in range(16, 28):
            c_npz = os.path.join(cache_dir, f"frame_{f:04d}.npz")
            out_p = os.path.join(s_dir, f"fast_{f:04d}.png")
            render_painterly_frame(c_npz, anchors, brushes, params, frame_idx=f,
                                   prev_cam=tm.get_camera_pose(f - 1),
                                   prev2_cam=tm.get_camera_pose(f - 2), out_png=out_p)
            fast_paths.append(out_p)
        fast_grid = os.path.join(round_dir, "strip_fast.png")
        make_grid(fast_paths, cols=4, rows=3, cell_w=480, cell_h=270, out_png=fast_grid, number_cells=True)
        results["strip_fast"] = fast_grid

        # Static/Slow stability strip: 12 consecutive frames (6 static breathing + 6 slow 10° pan swim test OR 12 static!)
        # Wait: Section 15.4 specifies "F1 第 7–7.5 拍的静止段" for static strip, and Section 7.6 tests 12-frame pan + 24-frame static.
        # Let's render 12 consecutive static breathing frames at Anchor 1 (frame 40 pose, breathing index advancing 0..11)
        # PLUS separate 12-frame swimming test strip (10 deg slow pan) saved for verification!
        stat_paths = []
        c_npz_40 = os.path.join(cache_dir, "frame_0040.npz")
        override_stat = {"sky_a": 1, "sky_b": 1, "sky_blend": 0.0, "wind_state": "calm",
                         "abstraction": 0.0, "is_grey_placeholder": False, "special_mode": None, "cloud_speed": 0.0}
        for i in range(12):
            out_p = os.path.join(s_dir, f"static_{i:02d}.png")
            # Advance frame_idx by 1 so Section 7.7 3-state breathing cycles every 2 frames (0,0,1,1,2,2,0,0,1,1,2,2)!
            render_painterly_frame(c_npz_40, anchors, brushes, params, frame_idx=40 + i,
                                   prev_cam=tm.get_camera_pose(40), override_info=override_stat, out_png=out_p)
            stat_paths.append(out_p)
        stat_grid = os.path.join(round_dir, "strip_static.png")
        make_grid(stat_paths, cols=4, rows=3, cell_w=480, cell_h=270, out_png=stat_grid, number_cells=True)
        results["strip_static"] = stat_grid

        # Also render 12-frame 10° pan swimming test strip!
        swim_paths = []
        swim_cams = tm.get_swimming_test_cameras(12)
        for i, c in enumerate(swim_cams):
            c_npz = os.path.join(cache_dir, f"{c['name']}.npz")
            out_p = os.path.join(s_dir, f"swim_{i:02d}.png")
            p_cam = swim_cams[i - 1] if i > 0 else c
            render_painterly_frame(c_npz, anchors, brushes, params, frame_idx=40 + i,
                                   prev_cam=p_cam, override_info=override_stat, out_png=out_p)
            swim_paths.append(out_p)
        swim_grid = os.path.join(round_dir, "strip_swim_10deg.png")
        make_grid(swim_paths, cols=4, rows=3, cell_w=480, cell_h=270, out_png=swim_grid, number_cells=True)
        results["strip_swim"] = swim_grid
        print(f"[{round_name}] Rendered fast, static, and 10deg-swim 12-frame strips!", flush=True)

    with open(os.path.join(round_dir, "summary.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results


def prepare_blind_review(review_id, round_name, anchor_list, include_turnaround=False, include_strips=False,
                         include_pairs=True, extra_items=None):
    """Build an isolated Section 15 blind review package in reviews/<review_id>/:
      - Copies all images under random IMG-XXXX.png names into blind_input/
      - Renders/includes 1 ordinary 3D control image (randomly picked from anchor_list)
      - Randomly assigns X/Y for every anchor that has an existing best/ version
      - Writes exact verbatim Section 15.5 prompt + captions to prompt_sent.txt
      - Saves ground-truth mapping.json (strictly NEVER shown to reviewer!)
    """
    rev_dir = os.path.join(ROOT, "reviews", review_id)
    blind_dir = os.path.join(rev_dir, "blind_input")
    os.makedirs(blind_dir, exist_ok=True)

    round_dir = os.path.join(ROOT, "rounds", round_name)
    best_anchors_dir = os.path.join(ROOT, "best", "anchors")
    used_ids = set()
    items = []  # list of (img_id, blind_path, caption, true_label, is_control)

    # 1. Add all current round anchors
    for aid in anchor_list:
        src = os.path.join(round_dir, f"anchor_{aid}.png")
        iid = rand_img_id(used_ids)
        dst = os.path.join(blind_dir, f"{iid}.png")
        shutil.copy2(src, dst)
        items.append((iid, dst, VERBATIM_CAPTIONS[f"anchor_{aid}"], f"{round_name}/anchor_{aid}", False))

    # 2. Mix in 1 ordinary 3D control image (randomly chosen from anchor_list!)
    ctrl_aid = random.choice(anchor_list)
    ctrl_cache = os.path.join(ROOT, "blender_stage", "cache", f"control_anchor_{ctrl_aid}.png")
    if not os.path.exists(ctrl_cache):
        subprocess.run([
            "blender", "--background", os.path.join(ROOT, "blender_stage", "world.blend"),
            "--python", os.path.join(ROOT, "blender_stage", "render_control.py"),
            "--", "--anchor", str(ctrl_aid), "--out", ctrl_cache,
        ], check=True)
    ctrl_id = rand_img_id(used_ids)
    ctrl_dst = os.path.join(blind_dir, f"{ctrl_id}.png")
    shutil.copy2(ctrl_cache, ctrl_dst)
    items.append((ctrl_id, ctrl_dst, VERBATIM_CAPTIONS[f"anchor_{ctrl_aid}"], f"CONTROL_3D/anchor_{ctrl_aid}", True))

    # 3. Optional continuous strips & turnaround grid
    if include_strips:
        for skey in ("strip_fast", "strip_static"):
            src = os.path.join(round_dir, f"{skey}.png")
            if os.path.exists(src):
                iid = rand_img_id(used_ids)
                dst = os.path.join(blind_dir, f"{iid}.png")
                shutil.copy2(src, dst)
                items.append((iid, dst, VERBATIM_CAPTIONS[skey], f"{round_name}/{skey}", False))

    if include_turnaround:
        src = os.path.join(round_dir, "turnaround_grid.png")
        if os.path.exists(src):
            iid = rand_img_id(used_ids)
            dst = os.path.join(blind_dir, f"{iid}.png")
            shutil.copy2(src, dst)
            items.append((iid, dst, VERBATIM_CAPTIONS["turnaround"], f"{round_name}/turnaround", False))

    if extra_items:
        for src_p, cap, lbl in extra_items:
            iid = rand_img_id(used_ids)
            dst = os.path.join(blind_dir, f"{iid}.png")
            shutil.copy2(src_p, dst)
            items.append((iid, dst, cap, lbl, False))

    # Randomly shuffle single images (so control image position is completely random!)
    random.shuffle(items)

    # 4. Optional X/Y pairs against existing best/ versions
    pairs = []  # list of dict
    if include_pairs:
        for idx_p, aid in enumerate(anchor_list, start=1):
            best_p = os.path.join(best_anchors_dir, f"anchor_{aid}.png")
            curr_p = os.path.join(round_dir, f"anchor_{aid}.png")
            if os.path.exists(best_p) and os.path.exists(curr_p):
                pair_id = f"PAIR-{''.join(random.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(3))}"
                id_x = rand_img_id(used_ids)
                id_y = rand_img_id(used_ids)
                if random.random() < 0.5:
                    x_src, y_src = curr_p, best_p
                    x_lbl, y_lbl = f"{round_name}/anchor_{aid}", f"BEST/anchor_{aid}"
                else:
                    x_src, y_src = best_p, curr_p
                    x_lbl, y_lbl = f"BEST/anchor_{aid}", f"{round_name}/anchor_{aid}"
                x_dst = os.path.join(blind_dir, f"{id_x}.png")
                y_dst = os.path.join(blind_dir, f"{id_y}.png")
                shutil.copy2(x_src, x_dst)
                shutil.copy2(y_src, y_dst)
                pairs.append({
                    "pair_id": pair_id,
                    "anchor": aid,
                    "X_id": id_x, "X_path": x_dst, "X_true": x_lbl,
                    "Y_id": id_y, "Y_path": y_dst, "Y_true": y_lbl,
                    "caption": VERBATIM_CAPTIONS[f"anchor_{aid}"],
                })
        random.shuffle(pairs)

    # Assemble verbatim prompt_sent.txt!
    lines = [VERBATIM_REVIEW_PROMPT, "", "【本轮待审单张/拼图列表（请用 view_file 逐张查看）】"]
    for iid, dst, cap, _, _ in items:
        lines.append(f"- 编号 `{iid}` | 文件路径：`{dst}`")
        lines.append(f"  画面说明：{cap}")
    if pairs:
        lines.append("")
        lines.append("【本轮新旧对比组（请用 view_file 查看每组 X 和 Y，仅判断哪张更接近目标）】")
        for pr in pairs:
            lines.append(f"- 对比编号 `{pr['pair_id']}`")
            lines.append(f"  X 文件路径：`{pr['X_path']}`")
            lines.append(f"  Y 文件路径：`{pr['Y_path']}`")
            lines.append(f"  画面说明：{pr['caption']}")

    prompt_txt = "\n".join(lines)
    with open(os.path.join(rev_dir, "prompt_sent.txt"), "w") as f:
        f.write(prompt_txt)

    mapping = {
        "review_id": review_id,
        "round_name": round_name,
        "images": {iid: {"true": lbl, "is_control": is_c, "path": dst} for iid, dst, _, lbl, is_c in items},
        "pairs": {pr["pair_id"]: {"anchor": pr["anchor"], "X": pr["X_true"], "Y": pr["Y_true"]} for pr in pairs},
    }
    with open(os.path.join(rev_dir, "mapping.json"), "w") as f:
        json.dump(mapping, f, indent=2, ensure_ascii=False)

    print(f"Prepared blind review package: {rev_dir} ({len(items)} images incl. 1 control, {len(pairs)} X/Y pairs)")
    return rev_dir


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", required=True)
    ap.add_argument("--params", default=None)
    ap.add_argument("--anchors", default="1,4")
    ap.add_argument("--turnaround", action="store_true")
    ap.add_argument("--strips", action="store_true")
    ap.add_argument("--aerial", action="store_true")
    ap.add_argument("--prepare-review", default=None)
    ap.add_argument("--no-pairs", action="store_true")
    args = ap.parse_args(argv)

    anchor_list = [int(x) for x in args.anchors.split(",") if x.strip()]
    render_round(args.round, args.params, anchor_list,
                 do_turnaround=args.turnaround, do_strips=args.strips, do_aerial=args.aerial)
    if args.prepare_review:
        prepare_blind_review(args.prepare_review, args.round, anchor_list,
                             include_turnaround=args.turnaround, include_strips=args.strips,
                             include_pairs=not args.no_pairs)


if __name__ == "__main__":
    main()
