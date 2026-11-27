# 副歌 1「草海」笔触渲染实验 · 核心代码包（Rev01）

基于 **Blender 4.0 + NumPy + Pillow + FFmpeg** 的程序化手绘笔触渲染管线（Barbara Meier 3D 世界锚点 + Strassmann 刷毛干笔刷 + Hertzmann 由粗到细分层 + 修订 01 运动方向/幅度解耦算法）。当前为**纯草原自然场景**版本（不含 3D 人物模型）。

## 目录结构

```text
chorus1_experiment/
├── README.md                                  # 本说明与复现命令
├── best/
│   └── params_rev01.json                      # 修订 01 实测最终参数表
├── blender_stage/
│   ├── terrain_math.py                        # 地形高度/法线、独立移动云影、风场、F1-F6 运镜与 24fps 时间线映射
│   ├── build_world.py                         # 构建 world.blend 场景与 14,420 个世界固定笔触锚点（world_anchors.npz）
│   ├── render_info.py                         # Cycles CPU 信息缓存渲染（三档底色 + float32 深度 + obj_id + 相机姿态）
│   ├── render_greymodel.py                    # 灰模动态预演脚本（可选）
│   ├── render_control.py                      # 普通 3D 对照图渲染脚本（可选）
│   └── blockout_characters.py                 # 兼容模块（默认已禁用，纯草地场景不会生成任何人物网格）
├── painter_stage/
│   ├── palette.py                             # 瑞典初夏草海色板、5 套天色（含午后暖金/冷暮紫）、空气透视与禁色审计
│   ├── brushes.py                             # 256×256/高分辨率笔刷库（sweep / flat / cloud / drag_strands / petal / ink_drop）
│   ├── wind_and_floaters.py                   # 3 处重力例外上浮元素（花瓣、碎墨点群、微距特写、F6 冻结）
│   ├── stroke_engine.py                       # 核心手绘光栅引擎（双线性采样、M=4 弧线步进、±30°顺风限偏、10% 画宽上限、Pass A-D）
│   ├── compositor.py                          # 全片 F1-F6 渲染、笔触溶解转场、709 帧 24fps 映射与 <20MB 2-pass H.264 编码
│   ├── run_round.py                           # 单轮锚点/转身/高空批渲染与拼图工具
│   ├── package_rev01_deliverables.py          # 打包修订 01 全部交付物与验证色卡/微距对比卡
│   ├── make_comparison.py                     # 新旧版本并排对比工具
│   └── evaluate_review.py                     # 自动色彩与统计辅助脚本
└── docs/
    ├── appendix_6_12_motion_stroke_direction_2026-11-27.md  # 附录 6.12 运动笔触方向与平滑规范
    ├── iteration_log.md                       # 完整迭代日志
    └── 00_environment_report.md               # 环境核验报告
```

## 运行环境

- **Blender** 4.0.x（仅用于 `build_world.py` 与 `render_info.py`）
- **Python** 3.10+，依赖：`numpy`、`Pillow`
- **FFmpeg** 6.x（需支持 `libx264` 与 `drawtext` 滤镜）

> **路径提示**：源码中各脚本顶部默认 `ROOT = "/home/antigravity/chorus1_experiment"`。若解压至其他路径，请全局替换为实际根目录路径。

## 从零复现完整成片（4 步）

```bash
# 1. 生成高分辨率笔刷缓存（painter_stage/brushes_cache/brush_library.npz）
python3 -c "import sys; sys.path.insert(0, 'painter_stage'); import brushes; brushes.build_or_load_brush_library(force_rebuild=True)"

# 2. 构建纯草地 3D 世界（world.blend）与世界固定笔触锚点（world_anchors.npz）
blender --background --python blender_stage/build_world.py -- --skip-checks

# 3. 渲染全部 Blender 信息缓存（全片帧 + 转身 18 格 + 60m 高空全貌）
blender --background blender_stage/world.blend --python blender_stage/render_info.py -- --mode all --overwrite
blender --background blender_stage/world.blend --python blender_stage/render_info.py -- --mode turnaround --overwrite
blender --background blender_stage/world.blend --python blender_stage/render_info.py -- --mode aerial --overwrite

# 4. 画师阶段全片渲染 + 709 帧 24fps 封装（输出 <20MB H.264 MP4）
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 painter_stage/compositor.py -- \
    --params best/params_rev01.json --out best/final_video_rev01 --start 0 --end 354 --overwrite

# （可选）打包全部验收图、转身 10 格、200% 微距验证卡与 7-12.5s 前后对比视频
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 painter_stage/package_rev01_deliverables.py
```
