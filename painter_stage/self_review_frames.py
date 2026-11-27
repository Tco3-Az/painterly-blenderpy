#!/usr/bin/env python3
"""
《エルマ》MV · 自审抽帧工具

用法：
  python self_review_frames.py --video rev02.mp4 --shots seg05_shots.json --out review/round1
  python self_review_frames.py --video rev02.mp4 --shots seg05_shots.json --out review/round2 --prev review/round1

输出（out 目录下）：
  01_blind/   只给"盲看"用的拼版：全段总览 + 每个镜头一张。图上只有帧号、时间、镜头编号，没有任何说明。
  02_check/   对照用：
      targets.md     每个镜头"必须认出什么""镜头怎么动"（盲看写完之前不要打开）
      flags.md       程序自动标出的可疑帧（整帧单色、单帧跳变、长时间不动、切点亮度跳变）
      stats.csv      逐帧统计
      cuts.png       每个切点前后各 2 帧
      fastest.png    每个镜头里画面变化最大的一帧（通常是运动最快的一帧）
      anchors/       六个视觉锚点的全分辨率帧
      compare/       给了 --prev 时：锚点帧 上一轮 | 本轮 左右并排

依赖：ffmpeg / ffprobe（命令行）、Pillow、numpy
"""
import argparse, csv, json, math, os, shutil, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw

TILE_W, TILE_H, COLS = 320, 180, 6
MAX_TILES = 36


def probe(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate,width,height",
         "-show_entries", "format=duration", "-of", "json", video],
        capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    num, den = j["streams"][0]["r_frame_rate"].split("/")
    return float(num) / float(den), float(j["format"]["duration"]), j["streams"][0]["width"], j["streams"][0]["height"]


def decode_small(video, tmp):
    subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={TILE_W}:{TILE_H}",
                    os.path.join(tmp, "%05d.png")], check=True)
    files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
    return [os.path.join(tmp, f) for f in files]


def grab_full(video, t, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.4f}", "-i", video,
                    "-frames:v", "1", path], check=True)


def label(draw, x, y, text):
    w = 7 * len(text) + 6
    draw.rectangle([x, y, x + w, y + 14], fill="black")
    draw.text((x + 3, y + 1), text, fill="white")


def make_sheet(items, path, tw=TILE_W, th=TILE_H, cols=COLS):
    """items: list of (image_path_or_PIL, label_text)"""
    rows = max(1, math.ceil(len(items) / cols))
    sheet = Image.new("RGB", (tw * cols, th * rows), "black")
    d = ImageDraw.Draw(sheet)
    for k, (im, txt) in enumerate(items):
        if isinstance(im, str):
            im = Image.open(im)
        im = im.convert("RGB").resize((tw, th))
        x, y = (k % cols) * tw, (k // cols) * th
        sheet.paste(im, (x, y))
        label(d, x, y, txt)
    sheet.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--shots", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prev", default=None, help="上一轮的输出目录，用来并排对比锚点")
    a = ap.parse_args()

    cfg = json.load(open(a.shots, encoding="utf-8"))
    shots = cfg["shots"]
    fps, dur, W, H = probe(a.video)
    blind = os.path.join(a.out, "01_blind")
    check = os.path.join(a.out, "02_check")
    for p in [blind, check, os.path.join(check, "anchors"), os.path.join(check, "compare")]:
        os.makedirs(p, exist_ok=True)

    tmp = tempfile.mkdtemp()
    frames = decode_small(a.video, tmp)
    n = len(frames)

    # 每个镜头的第一帧 = 分镜起点时间 × fps，四舍五入到最近的一帧
    starts = [(int(round(s["start"] * fps)), s["id"]) for s in shots]

    def shot_of(i):
        cur = "?"
        for f0, sid_ in starts:
            if i >= f0:
                cur = sid_
        last_end = int(round(shots[-1]["end"] * fps))
        return cur if i < last_end else "?"

    # ---------- 逐帧统计 ----------
    arrs = [np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in frames]
    luma = [float((x[..., 0] * .2126 + x[..., 1] * .7152 + x[..., 2] * .0722).mean()) for x in arrs]
    std = [float(x.std()) for x in arrs]
    diff = [0.0] + [float(np.abs(arrs[i] - arrs[i - 1]).mean()) for i in range(1, n)]
    sid = [shot_of(i) for i in range(n)]
    with open(os.path.join(check, "stats.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["frame", "time_s", "shot", "luma", "std", "diff_prev"])
        for i in range(n):
            w.writerow([i, f"{i / fps:.3f}", sid[i], f"{luma[i]:.1f}", f"{std[i]:.1f}", f"{diff[i]:.2f}"])

    # 每个镜头的帧范围
    ranges = {}
    for i, s in enumerate(sid):
        ranges.setdefault(s, []).append(i)
    first_of = {s: r[0] for s, r in ranges.items()}

    # ---------- 自动标记 ----------
    flags = []
    beat = 60.0 / cfg.get("bpm", 130)
    cut_frames = set(int(round(s["start"] * fps)) for s in shots[1:])
    for s in shots:
        r = ranges.get(s["id"], [])
        if not r:
            flags.append(f"- **{s['id']}**：视频里找不到这个镜头的帧（时间范围 {s['start']}–{s['end']} 秒）")
            continue
        blank = [i for i in r if std[i] < 4]
        if blank:
            note = "（标为占位，属预期）" if s.get("placeholder") else ""
            flags.append(f"- **{s['id']}** 整帧单色 {len(blank)} 帧：#{blank[0]}–#{blank[-1]}{note}")
        # 单帧跳变：和前后约 0.5 秒内"有变化的帧"相比突然大很多。
        # 一拍二时每隔一帧本来就不变，所以只拿有变化的帧（diff > 0.3）做比较。
        if not s.get("placeholder"):
            win = max(6, int(0.5 * fps))
            # 分镜里本来就有的大变化（镜内的抽象度溶解、换天色等），在 expect 里写明时间，前后 0.3 秒内不报
            expect = [float(x) for x in s.get("expect", [])]
            for i in r[2:]:
                if i in cut_frames or i - 1 in cut_frames:
                    continue
                if any(abs(i / fps - e) <= 0.3 for e in expect):
                    continue
                nb = [diff[j] for j in range(max(r[0] + 1, i - win), min(r[-1] + 1, i + win + 1))
                      if j != i and diff[j] > 0.3]
                if len(nb) < 3:
                    continue
                ref = float(np.median(nb))
                if diff[i] > max(15.0, 2.5 * ref):
                    flags.append(f"- **{s['id']}** 单帧跳变 #{i}（{i / fps:.2f} 秒）：变化量 {diff[i]:.1f}，前后约 0.5 秒的典型值 {ref:.1f}。检查是否'爆开'、关键帧交接突变或拖尾突然出现")
        # 长时间完全不动（一拍二本来就每隔一帧不动；连续 >= 0.25 秒才算）
        run = 0
        for i in r[1:] + [None]:
            if i is not None and diff[i] < 0.3:
                run += 1
                continue
            if run >= max(6, int(0.25 * fps)) and not s.get("placeholder"):
                end_i = (i - 1) if i is not None else r[-1]
                flags.append(f"- **{s['id']}** 连续 {run} 帧完全不动（到 #{end_i}）。固定镜头也要有环境微动；冻结镜头要有线条往返微动")
            run = 0
    # 切点：在分镜切点前后 3 帧内找画面变化最大的一帧，当作实际切点
    for k in range(1, len(shots)):
        A, B = shots[k - 1]["id"], shots[k]["id"]
        if A in ranges and B in ranges:
            la, lb = luma[ranges[A][-1]], luma[ranges[B][0]]
            short = min(shots[k - 1]["end"] - shots[k - 1]["start"], shots[k]["end"] - shots[k]["start"]) <= beat * 0.6
            if abs(la - lb) > 60 and short:
                flags.append(f"- **切点 {A}→{B}** 亮度跳变 {abs(la - lb):.0f}（0–255），且是半拍连切：有光敏风险")
            exp_f = int(round(shots[k]["start"] * fps))
            cand = [j for j in range(exp_f - 3, exp_f + 4) if 0 < j < n]
            if cand and shots[k].get("hard_cut", True):
                peak = max(cand, key=lambda j: diff[j])
                if diff[peak] > 15 and abs(peak - exp_f) > max(1, round(fps / 24)):
                    flags.append(f"- **切点 {A}→{B}**：画面实际在 #{peak}（{peak / fps:.3f} 秒）切换，分镜是 #{exp_f}（{shots[k]['start']:.3f} 秒），差 {abs(peak - exp_f)} 帧。"
                                 "如果这里本来就是溶解或形状匹配，忽略这条")
    with open(os.path.join(check, "flags.md"), "w", encoding="utf-8") as f:
        f.write("# 自动标记的可疑帧\n\n> 这些只是程序的提示，最后以人眼判断为准。没有被标记不等于没问题。\n\n")
        f.write("\n".join(flags) if flags else "（没有自动标记）")
        f.write("\n")

    # ---------- 盲看拼版 ----------
    step_over = max(1, round(fps / 2))
    over = [(frames[i], f"#{i} {i / fps:.2f}s {sid[i]}") for i in range(0, n, step_over)]
    for part in range(0, len(over), MAX_TILES):
        make_sheet(over[part:part + MAX_TILES], os.path.join(blind, f"00_overview_{part // MAX_TILES + 1}.png"))
    for k, s in enumerate(shots):
        r = ranges.get(s["id"], [])
        if not r:
            continue
        step = 1 if len(r) <= 18 else max(1, round(fps / 4))
        idx = r[::step]
        if idx[-1] != r[-1]:
            idx.append(r[-1])
        items = [(frames[i], f"#{i} {i / fps:.2f}s {s['id']}") for i in idx]
        for part in range(0, len(items), MAX_TILES):
            make_sheet(items[part:part + MAX_TILES],
                       os.path.join(blind, f"{k + 1:02d}_{s['id']}_{part // MAX_TILES + 1}.png"))

    # ---------- 切点 ----------
    cut_items = []
    for k in range(1, len(shots)):
        B = shots[k]["id"]
        if B not in ranges:
            continue
        b = ranges[B][0]
        for i in [b - 2, b - 1, b, b + 1]:
            if 0 <= i < n:
                cut_items.append((frames[i], f"#{i} {sid[i]}"))
    for part in range(0, len(cut_items), 32):
        make_sheet(cut_items[part:part + 32], os.path.join(check, f"cuts_{part // 32 + 1}.png"), cols=4)

    # ---------- 每镜变化最大的一帧（全分辨率） ----------
    fast_items = []
    for s in shots:
        r = ranges.get(s["id"], [])
        if len(r) < 3:
            continue
        i = max(r[1:], key=lambda j: diff[j])
        pth = os.path.join(check, f"fastest_{s['id']}.png")
        grab_full(a.video, (i + 0.5) / fps, pth)
        fast_items.append((pth, f"#{i} {i / fps:.2f}s {s['id']} max"))
    if fast_items:
        make_sheet(fast_items, os.path.join(check, "fastest.png"), tw=480, th=270, cols=4)

    # ---------- 锚点 ----------
    for anc in cfg.get("anchors", []):
        pth = os.path.join(check, "anchors", f"anchor_{anc['n']}.png")
        grab_full(a.video, anc["t"], pth)
        if a.prev:
            prevp = os.path.join(a.prev, "02_check", "anchors", f"anchor_{anc['n']}.png")
            if os.path.exists(prevp):
                pa, na = Image.open(prevp).convert("RGB"), Image.open(pth).convert("RGB")
                w2, h2 = 960, int(960 * pa.height / pa.width)
                cmp_ = Image.new("RGB", (w2 * 2, h2), "black")
                cmp_.paste(pa.resize((w2, h2)), (0, 0))
                cmp_.paste(na.resize((w2, h2)), (w2, 0))
                d = ImageDraw.Draw(cmp_)
                label(d, 0, 0, f"PREV anchor {anc['n']}")
                label(d, w2, 0, f"NOW anchor {anc['n']}")
                cmp_.save(os.path.join(check, "compare", f"anchor_{anc['n']}_prev_vs_now.png"))

    # ---------- 对照表 ----------
    with open(os.path.join(check, "targets.md"), "w", encoding="utf-8") as f:
        f.write("# 对照表（盲看描述写完之后才能打开）\n\n")
        f.write("| 镜头 | 时间（秒） | 镜头怎么动 | 必须认出 |\n| :--- | :--- | :--- | :--- |\n")
        for s in shots:
            f.write(f"| {s['id']} | {s['start']:.2f}–{s['end']:.2f} | {s.get('camera', '')} | {s.get('must_read', '')} |\n")
        f.write("\n## 锚点\n\n| 锚点 | 时间（秒） | 说明 |\n| :--- | :--- | :--- |\n")
        for anc in cfg.get("anchors", []):
            f.write(f"| {anc['n']} | {anc['t']:.2f} | {anc.get('note', '')} |\n")

    shutil.rmtree(tmp, ignore_errors=True)
    print(f"完成：{n} 帧，{fps:g}fps，{dur:.2f} 秒，自动标记 {len(flags)} 条 → {a.out}")


if __name__ == "__main__":
    main()
