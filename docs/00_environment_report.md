# 阶段 0：环境检查报告

## 1. 硬件与系统
- **操作系统**：Linux x86_64 (Ubuntu 24.04 容器环境)
- **CPU**：2 核
- **内存**：7.8 GiB RAM（可用 7.3 GiB）+ 8.0 GiB Swap
- **可用磁盘**：85 GiB
- **GPU**：无硬件 GPU（无 `/dev/dri`，无 `nvidia-smi`），全部为 CPU 计算

## 2. 软件与 Blender 检查结果
通过 `apt-get` 安装并验证了以下工具：
- **Blender 版本**：`Blender 4.0.2`（命令行 `--background` 无界面模式完全正常）
- **Cycles CPU 渲染**：可用且极快。实测 320×180、4 spp 仅需 **0.372 秒**（无降噪，纯着色器输出）。
- **EEVEE 无界面渲染**：可用（走软件渲染），但 320×180 64 spp 耗时 **12.037 秒**，明显慢于 Cycles CPU。
- **Blender 内置 Python**：`Python 3.12.3`
  - 可用核心库：`bpy`、`mathutils`、`bmesh`、`numpy 1.26.4`、`PIL (Pillow) 10.2.0`、`gpu`、`ctypes`
  - 未安装：`scipy`（不需要，纯 numpy 即可）
- **视频合成**：已安装 `FFmpeg 6.1.1`，支持 `libx264`（H.264）直接将 12 fps PNG 序列封装为标准 MP4 视频。
- **联网能力**：可访问外部网络（测试 `download.blender.org` 返回 HTTP 200），但为保证笔刷可控性与版权清晰，笔刷库采用自研 Strassmann 刷毛模型程序化生成，不依赖外部下载素材。
- **原曲音频**：工作区未提供原曲音频文件，所有镜头切点严格按 130 BPM（1 拍 = 0.461538 秒，12 fps，全段 64 拍 = 354 帧）对齐，视频以无声轨道输出并在日志中记录。

## 3. 技术路线选择（按 5.3 节规则）
1. **Blender 信息渲染**：选用 **Cycles CPU**，使用自写三档色块+距离雾化无光着色器（Emission 输出），2–4 采样即可得到完全干净无噪点的底色图、深度图（OpenEXR 32-bit float）与物体编号图（Object Index），并导出每帧相机参数 JSON。
2. **画师阶段（笔触渲染）**：在 Blender 自带 Python 中运行纯 **Python + NumPy** 笔触渲染引擎（基于 Barbara Meier 1996 3D 锚点投影 + Strassmann 1986 刷毛干笔模型 + Hertzmann 1998 多尺度由粗到细分层）。采用局部弧线坐标解析反演 + 紧凑包围盒向量化光栅化，兼顾高画质与 CPU 渲染速度。
3. **对照图渲染**：使用 Blender Cycles CPU + 灰模草片 + 普通 Principled BSDF 光照（运动帧开启 Cycles 原生动态模糊）生成盲审对照图。
4. **视频剪辑**：由自写 Python 剪辑程序完成 5 种镜头过渡与帧序拼接，再通过 `ffmpeg` (`libx264`, `-r 12`, `-pix_fmt yuv420p`) 封装为 MP4。
