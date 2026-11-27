# 副歌 1（段 05）· Rev02 第〇节补交记录

> 按 `chorus1_revision_02_001.md` 第〇节要求完整补交：
> 1. **Rev02 实际使用的代码版本与参数文件**；
> 2. **Rev02 完整自审记录**（先看 `01_blind/` 写下的纯画面观察笔记原文、问题表、4 条自动标记判断、6 帧 Rev01→Rev02 锚点左右对比，全部归档在 `review/rev02_baseline/`）；
> 3. **对 `chorus1_urgent_rev02_001.md` 逐条回复（是 / 否 / 部分 + 原因与代码行号依据）**。

---

## 一、Rev02 实际使用的代码版本与参数文件

- **视频产物**：`best/final_video_rev02/chorus1_meadow_rev02_1280x720_24fps.mp4`（`16.52 MB`，`1280×720`，精确 `709 帧 @ 24fps`，`color_warnings = 0`）
- **参数文件**：`best/params_rev02.json`（核心参数：`enable_motion_stretch = true`，`motion_max_tail_w_frac = 0.04`，`motion_max_obj_frac = 0.33`，`motion_secondary_cap = 0.30`，`motion_temp_max_delta = 0.15`，`motion_cam_still_w_frac = 0.005`，`motion_particle_max_diam_mul = 2.0`，`motion_drag_blend_speed = 0.016`，`motion_speed_abs_max = 0.76`）
- **核心代码版本**（2026-11-27 Rev02 渲染提交版，当时备份在 `best/rev02_deliverables/`，全套核心文件）：
  - `blender_stage/terrain_math.py`（含 C1 五次连续 F6a 曲线、C2 恒定 35mm 推镜、C4 F3b 0.6m/-35°、D2 纯一拍二 `get_24fps_frame_map()`、D3 `ANCHOR_FRAMES[4] = 110`）
  - `blender_stage/blockout_characters.py`（在线 CC0 `blender_studio_human_cc0.glb` + `blender_studio_hand_cc0.glb` 灰模——后续 Rev03 已按第 1 条替换为偏瘦男性 `ybot_male.glb` + Cel 衣物）
  - `painter_stage/brushes.py`（含 `broad_drag` 宽尾笔刷与 `ink_streak_alpha/edge/var` 墨点拉长笔刷）
  - `painter_stage/stroke_engine.py`（`eval_camera_field_at()` 全线接管，`drag_strands` 0 调用，调用 `draw_upward_framing_grass()` 与 `draw_f3b_hat_and_skirt()`）
  - `painter_stage/upward_grass_and_props.py`、`painter_stage/wind_and_floaters.py`、`painter_stage/palette.py`、`painter_stage/compositor.py`

---

## 二、Rev02 自审记录归档（`--prev review/rev01_baseline`）

- **归档目录**：`review/rev02_baseline/`
  - 盲看/纯画面观察笔记原文：`review/rev02_baseline/self_review_notes.md`（按用户指令“这三轮仅自查，不盲审”，由执行方在未打开 `02_check/` 前先仅查看 `01_blind/` 逐镜记录原始视觉观感，原文保留未篡改）
  - 6 帧 Rev01 vs Rev02 锚点并排对比图：`review/rev02_baseline/02_check/compare/anchor_1_prev_vs_now.png` 至 `anchor_6_prev_vs_now.png`
  - 自动标记文件：`review/rev02_baseline/02_check/flags.md`（共 4 条自动标记）

### 自动标记逐条人工判断（`review/rev02_baseline/02_check/flags.md`）
| 自动标记 | 内容 | 人工判断与处理 |
| :--- | :--- | :--- |
| `#135 (5.62s)` | `05-03a` 单帧变化 31.8（基线 7.0） | **真问题（与 05-03a 滚转甩进急停有关）**：Rev02 中 F3a 首两帧沿用 -34°→-9°→0° 滚转急停导致斜草跳变；在本次 `cuts_handoff` 重构中改为“节拍撞停”，05-03a 首帧即 100% 静止零滚转，彻底消除。 |
| `#137 (5.71s)` | `05-03a` 单帧变化 21.3（基线 6.8） | **同上真问题**：滚转甩停第 2 步，本次改为静止首帧彻底消除。 |
| `#139 (5.79s)` | `05-03a` 单帧变化 26.1（基线 6.6） | **同上真问题**：滚转归零瞬间的画面回弹，本次改为静止首帧彻底消除。 |
| `切点 05-03a→05-03b` | 实际在 `#158 (6.583s)` 切换，距 `#155 (6.462s)` 差 3 帧 | **真问题（切后回混）**：`compositor.py` 在切点后对 `f12=77,78` 混入了 `f12=76` 的笔触溶解，导致新镜后延且回混；本次已彻底删除所有切点后混合，改在切点前单向“一笔扫过”。 |

### Rev02 自查问题汇总（已完整转入 Rev03 / `chorus1_revision_02_001.md` 修复）
1. **P0**：F4 俯拍灰模（`blender_studio_human_cc0.glb`）呈女性体型+双臂外展（本次已换为偏瘦年轻男性 `ybot_male.glb` 双手放身侧+Cel 笔触+草叶搭边+接触阴影）。
2. **P0**：F1 `0.3–0.8s` 俯冲段竖向宽厚平头笔触碎成方块马赛克（本次已根因诊断并随 F1 拆镜 + `broad_drag` 刷头重构彻底消除）。
3. **P0**：F6 后段蓝墨点在中央聚成“银河”且 60° 结尾底边草尖微弱偏暗（本次已改为横向成簇、近远径比 `>= 5×`、远层减半 + 清晰底边夜色草尖）。
4. **P0**：F6a 中段（`#592–#610`）出现直立过高的草杆伸入上半天空（本次已严格限高在画面底部 `<= 1/4`）。
5. **P1**：F3b 帽带误用月夜蓝、裙摆偏光滑；F3a 肩部偏光滑灰块；天色 2 偏沙色；F5a 近处墨点边缘略虚；F1 出段溶解偏弱；切点停顿存在 1 帧/3 帧与切后回混（本次全部修复）。

---

## 三、对 `chorus1_urgent_rev02_001.md` 逐条回复

| 条目 | 状态 | 原因与代码实证（位置 / 数值） |
| :--- | :---: | :--- |
| **第 0 步（停下确认代码，先查 KeyError/NameError 并只跑回归帧）** | **是** | 已修复 `render_painterly_frame()` 中 `m_prof` 键名与 `_clamp_angle_around_wind` 残留调用，确认为最新代码且 `enable_motion_stretch = true`（`best/params_rev02.json`），先跑通 6 锚点 + 回归帧验收后再执行全段渲染。 |
| **A1（运动笔触全换 `broad_drag`，墨点改用 `ink_streak`，`drag_strands` 退役）** | **是** | `stroke_engine.py` 天空 Pass A1、云 Pass A3、草地 Pass B、高速抽象 Pass B2 全部改用 `brushes["broad_drag"]`；`compositor.py:33` 同步替换为 `broad_drag`；Pass C 墨点改为单笔 `ink_streak_alpha/edge/var`；全代码库对 `drag_strands` 调用次数为 **0**。 |
| **A2（全线改用 `eval_camera_field_at()`，删掉 `wind_2d ±30°`、Case 1 风吹草尖拖尾与花朵单独拖尾，保留 F2 滚转）** | **是** | 天空/云传 `eval_camera_field_at(..., is_sky=True)`，草地/地面/Pass B2 传 `is_sky=False`；彻底删除 `wind_2d ±30°` 偏转与 Case 1 静止相机风拖尾；花朵（`type=3`）零单独拖尾；F2 保持绕中心旋转。 |
| **A3（F2、F5a、F5d 调用 `draw_upward_framing_grass()` 并关闭 `is_sky_ring` 与 `clip_up`）** | **是** | `stroke_engine.py` 在 Pass B3 调用 `draw_upward_framing_grass()`（天空/云之后、Pass C 粒子之前），并在 `use_upward_frame_grass` 为真时屏蔽 `aux∈(2.25,2.75)` 与 `clip_up` 世界草叶。 |
| **A4（F3b 调用 `draw_f3b_hat_and_skirt()`，F4 零残留）** | **是** | `stroke_engine.py` 仅在 `special_mode == "f3b_hat_hold"` 时调用 `draw_f3b_hat_and_skirt()`，F4 零像素残留。 |
| **B1（Pass B2 高速河笔长上限由 10% 降至 `<= 0.04 * W`）** | **是** | `stroke_engine.py` Pass B2 笔长 `L_a = uniform(0.028, 0.040) * W`，严格 ≤ 4% 画宽。 |
| **B2（粒子拖尾上限 `<= 2× 直径` 且仅在相机基本静止时出现）** | **是** | `stroke_engine.py` Pass C 仅在 `still_w >= 0.45` 时启用 `ink_streak`，且 `rx_cap = rad_px * min(p_max_diam, 2.0) * 0.92`，彻底消除 173px 长水母须。 |
| **B3（三个未接线参数真正接入计算）** | **是** | 全部接入 `stroke_engine.py`：① `motion_max_obj_frac`（`0.33`）接入 Pass A3 云、Pass B 草地 `tail_cap` 与 Pass C 运动态墨点；② `motion_cam_still_w_frac`（`0.005`）接入 Pass C `still_w` 平滑门控；③ `motion_particle_max_diam_mul`（`2.0`）接入 Pass C `ink_streak` 与花瓣拉长上限。 |
| **B4（夜景蓝粒提亮至哑光群青不偏青、空气透视上限降到 ~15%、夜云压暗低于蓝粒、零发光）** | **是** | `palette.py` 设定高明度哑光群青 `INK_NIGHT_CORE` + 深群青边 `INK_NIGHT_RIM`，`ink_fade_max = 0.14`，天色 4/5 云朵压暗（`luma ~63 << 墨点 luma ~155`），零发光零青色。 |
| **C1（F6a 改为一阶连续缓入缓出曲线消除第 8 拍 0.70 rad/s 突变，并核对蓝粒全程向上）** | **部分 → 本次已彻底升级为“是”** | Rev02 中 `terrain_math.py` 已将 F6a 改为单条 C2 连续五次曲线（4°→60° 到达第 10.15 拍，峰值 0.391 rad/s），中位位移全程 > +33px，但 25.0–25.75s 处仍有 8–11 粒最远小点轻微负位移（最低 -8.8px）。**本次 Rev03** 已提升 `v_base = 3.15 * d_south` 并按 `cuts_handoff` 改为恒定匀速仰摇（0.209 rad/s），实测全部 115 帧 24fps 过渡 `neg_cnt = 0`（最低 `+2.89 px`）。 |
| **C2（F4 第 12–16 拍按 017 分镜直线推进 0.3m，不变焦不转向）** | **是（后按 018 分镜升级）** | Rev02 严格改为恒定 35mm、恒定朝向直线推近 0.295m（零变焦、零转向）；本次 Rev03 已进一步按 018 版分镜改为机位完全静止 `(0,0.85,g+0.22)/78°/24mm`、偏瘦男手+浅色袖口朝镜头移近。 |
| **C3（F1 掠过段朝向暂不动，附回归帧交导演决定）** | **是（并入本次 F1 拆镜）** | Rev02 保持 `yaw=78°` 未擅自改朝向；本次按 `cuts_handoff` 拆为三镜后 `05-01b` 保持 `yaw=78°` 纯水平匀速贴草掠过，继续交导演审定。 |
| **C4（F3b 机位改为 0.60m / -35°）** | **是** | `terrain_math.py` 已改为离地 0.60m、俯 -35°（32mm），裙摆与草帽清晰可读；本次并进一步完成了 `F3b→F4a` 草帽→空西草窝的精确形状匹配。 |
| **D1（删除 F5→F6 第 266 帧叠化改为硬切）** | **是** | `compositor.py` 删除了原 35/65 叠化，F5d→F6a 在同色天色 5 上纯硬切，零双重曝光。 |
| **D2（24fps 映射消除 4 帧停顿与中段 1 帧跳帧）** | **部分 → 本次已彻底升级为“是”** | Rev02 消除了 4 帧停顿，但因切点落在奇数 24fps 帧，在切点前后仍留有 5 处 3 帧停顿与 7 处 1 帧停顿（已被 `cuts_handoff` 一.3.2 指出）。**本次 Rev03** 重构为 `timeline_24fps.py`，全部 17 切点对齐偶数 24fps 帧（误差 ≤ 0.92f），静态画与内容层实现 **100% 纯 2 帧停顿（0 处 1 帧、0 处 3 帧）**。 |
| **D3（锚点 4 还原回第 3.8 拍 `f=110`）** | **是** | `terrain_math.py:98` 已将 `ANCHOR_FRAMES[4]` 改为 `110`（本次 24fps 对应 `f24=220`，同为 9.17s）。 |
| **E（人物灰模与口头指令冲突记录）** | **是** | 已按用户最新口头指示（“临时恢复人物灰模，但是不要自己建，建议网上找”）并在 `docs/iteration_log.md` 逐条记录“谁、什么时候、原话是什么”，现按 018 分镜保留偏瘦男性 Cel 灰模。 |
| **F（自审交付与三张前后对比）** | **部分 → 本次补齐** | Rev02 交付时未在正文补齐自审文本与紧急单逐条回复（已归档 `review/rev02_baseline/`），本次第〇节全部补交，并附完整前后对比图。 |
