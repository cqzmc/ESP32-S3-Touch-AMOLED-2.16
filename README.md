<div align="center">

# ESP32-S3-Touch-AMOLED-2.16 Enclosure (AnnieBaby Concept C)

**Dual-mode, zero-hardware 3D-printable desktop AI pet enclosure for Waveshare ESP32-S3-Touch-AMOLED-2.16**  
Ready-to-print **Bambu Lab X2D `.3mf`** · Universal **STL / STEP** · Parametric **CadQuery + Blender 5.2** source

[![CAD checks](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/actions/workflows/cad.yml/badge.svg)](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/actions/workflows/cad.yml)
[![Release](https://img.shields.io/github/v/release/cqzmc/ESP32-S3-Touch-AMOLED-2.16)](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/releases/latest)
[![Bambu X2D](https://img.shields.io/badge/Bambu_Lab-X2D_3MF_Ready-00AE42)](output/3MF/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[下载打印文件](#quick-download) · [安装手册](docs/INSTALL_GUIDE.md) · [双形态与中空穿线](#cad-engineering-views) · [源码构建](#build-from-source)

</div>

<p align="center">
  <img src="output/previews/hero.png" alt="ESP32-S3-Touch-AMOLED-2.16 Dual-Mode Pet Enclosure Showcase" width="100%">
</p>

<p align="center"><sub>Blender Cycles studio render directly from v4.1 CAD geometry with simulated AMOLED pixel faces. Left: Detachable snow-white hair + warm cream body; Right: No-hair cyber-bot mode + pastel sky-blue body.</sub></p>

---

## Highlights

- **Intact Factory-Case Slip-Fit (No Screen Teardown)** — 直接适配微雪 **ESP32-S3-Touch-AMOLED-2.16 原厂带壳带电池整机**（`46.00 × 46.00 × 22.50 mm`, `R5.80`），从后方水平直插滑入（`0.30 mm` 间隙），**零拆屏风险**，完整保留 38.99 mm AMOLED 触控显示区、双麦（MIC1/MIC2）、右侧扬声器声腔、左侧 TF 卡槽与顶部 3 颗物理按键。
- **Dual-Mode Detachable Hair (装发潮玩 / 裸头赛博双形态)** — `04` 360° 立体耳机直接扣合在 `01` 头壳两侧定位窝，不依赖头发受力；`03` 全包软胶感白发采用 Blender 5.2 OpenVDB 体素融合雕刻，可随时 1 秒拆装，在**软萌动漫桌宠**与**极简赛博机器人**之间自由切换。
- **Wide-Open Hollow Body USB-C Tunnel** — 坐姿连帽卫衣身体（`06`）内部从倾斜颈口直穿底座并汇入后背 **45° 尖拱隧道（15.6 × 14.5 mm）**，可让标准 `12.4 × 6.8 mm` Type-C 充电/烧录插头直接从体内隐藏后出，兼顾桌面美观与日常开发调试，且保持 **100% 零支撑打印**。
- **Zero-Hardware XY Living-Spring Snap-Fit** — 全套无需任何螺丝与五金：`02` 后盖采用打印在连续 XY 层内的 **12 mm 双侧长悬臂弹力卡舌**（PLA Basic 弯曲应变仅 `0.92%`，安全余量 > 2.2×），告别短 Z 向卡扣易断顽疾；颈榫带 `0.15 mm` 阻尼微卡筋，提头不掉身。
- **3 Independent Sculpted Keycaps & Full 360° Headphones** — 顶部 3 颗独立 Cherry/SA 内凹雕塑机械键帽（支持 **橙 / 青 / 白** 零废料三色直出，中键带盲操定位条）+ 贴合头梁弧度的加固曲面座仓（前壁 `2.00 mm`）+ Ø28 mm 全圆录音室耳罩。
- **Bambu Lab X2D Fast-Print Out-of-the-Box** — 内置 5 份经 Bambu Studio X2D 真机配置验证零告警的高产快打 `.3mf`（`4/6` 模块 0 支撑，头发采用 2 壁 + 15% 闪电填充减重降重心），完整有发四盘合计仅 **`95.70 g` / `3h 42m`**，单盘 8 件合打仅 **`3h 38m`**。
- **15/15 Strict CAD Checks** — 包含 7/7 B-Rep 合法性、8/8 STL 严格水密（0 非流形边）、**全部 21 组机械件两两 `0.0000 mm³` 严苛零干涉**、连续 Type-C 插头扫掠、双麦/屏幕/后盖通道、关键受力壁厚与重心防倾校验。

---

## Quick Download

推荐前往 **[Latest Release](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/releases/latest)** 打包下载，或直接获取下方文件：

### Bambu Lab X2D `.3mf`（推荐，Bambu Studio 直接打印）

| File | Profile (PLA Basic · 0.4 mm) | Included Parts & Support | Est. Filament | Est. Time |
|---|---|---|---:|---:|
| [`AnnieBaby_v4.1_P1_Charcoal_3parts_0Sup_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.1_P1_Charcoal_3parts_0Sup_Fast_X2D.3mf) | 0.24 mm · 3W · 10% Cubic | 01 头壳 + 02 后盖 + 06 身体（**0 支撑**） | `46.56 g` | `1h 16m` |
| [`AnnieBaby_v4.1_P2_White_Hair_Light_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.1_P2_White_Hair_Light_Fast_X2D.3mf) | 0.24 mm · 2W · 15% Lightning | 03 可拆全包头发（仅底板细树状支撑） | `26.20 g` | `1h 15m` |
| [`AnnieBaby_v4.1_P3_Cyan_Headset_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.1_P3_Cyan_Headset_Fast_X2D.3mf) | 0.24 mm · 3W · 10% Cubic | 04 360° 加固耳机（仅底板细树状支撑） | `19.80 g` | `0h 57m` |
| [`AnnieBaby_v4.1_P4_Keycaps_3pcs_0Sup_020_X2D.3mf`](output/3MF/AnnieBaby_v4.1_P4_Keycaps_3pcs_0Sup_020_X2D.3mf) | 0.20 mm · 3W · 15% Cubic | 05a/b/c 三颗独立键帽（**0 支撑**，6 mm 裙边） | `3.14 g` | `0h 14m` |
| [`AnnieBaby_v4.1_ALL_SinglePlate_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.1_ALL_SinglePlate_Fast_X2D.3mf) | 0.24 mm · 3W · 10% Cubic | 全套 8 件单盘合打（单色速测） | `97.18 g` | `3h 38m` |

> **配色建议**：如宣传图所示，推荐将身体（`06`）使用**奶油白 / 象牙白 / 浅雾蓝**等浅色 PLA Basic 打印（与白色头发、青色耳机及炭黑屏幕框对比更清新可爱）；无头发赛博机器人版仅需打印 `P1 + P3 + P4`，共 **`69.50 g` / `2h 27m`**。

### Universal Source Files (6 Detachable Modules / 8 Pieces)

| Module | Part | Print Size (mm) | Support | STL | STEP |
|:-:|---|---:|:-:|:-:|:-:|
| **01** | **Head Shell** 炭黑头壳 | `56.1 × 56.1 × 31.0` | None | [`01_head_shell_charcoal.stl`](output/STL/01_head_shell_charcoal.stl) | [`01_head_shell_charcoal.step`](output/STEP/01_head_shell_charcoal.step) |
| **02** | **Rear Cover** 零五金弹扣后盖 | `51.5 × 50.6 × 6.0` | None | [`02_rear_cover_charcoal.stl`](output/STL/02_rear_cover_charcoal.stl) | [`02_rear_cover_charcoal.step`](output/STEP/02_rear_cover_charcoal.step) |
| **03** | **Detachable Hair** 可拆雪白头发 | `80.0 × 51.0 × 67.3` | Tree (BP) | [`03_hair_crown_white.stl`](output/STL/03_hair_crown_white.stl) | [`03_hair_crown_white.step`](output/STEP/03_hair_crown_white.step) |
| **04** | **360° Headset** 加固青色耳机 | `86.5 × 62.4 × 28.0` | Tree (BP) | [`04_headset_arch_cyan.stl`](output/STL/04_headset_arch_cyan.stl) | [`04_headset_arch_cyan.step`](output/STEP/04_headset_arch_cyan.step) |
| **05a** | **Keycap Left** 左键帽（橙） | `11.0 × 11.3 × 28.4` | None (Brim) | [`05a_keycap_left_orange.stl`](output/STL/05a_keycap_left_orange.stl) | [`05a_keycap_left_orange.step`](output/STEP/05a_keycap_left_orange.step) |
| **05b** | **Keycap Center** 中键帽（青） | `10.3 × 11.3 × 29.3` | None (Brim) | [`05b_keycap_center_cyan.stl`](output/STL/05b_keycap_center_cyan.stl) | [`05b_keycap_center_cyan.step`](output/STEP/05b_keycap_center_cyan.step) |
| **05c** | **Keycap Right** 右键帽（白） | `11.0 × 11.3 × 28.4` | None (Brim) | [`05c_keycap_right_white.stl`](output/STL/05c_keycap_right_white.stl) | [`05c_keycap_right_white.step`](output/STEP/05c_keycap_right_white.step) |
| **06** | **Hollow Body** 中空穿线身体 | `60.7 × 51.3 × 46.0` | None | [`06_body_seated_charcoal.stl`](output/STL/06_body_seated_charcoal.stl) | [`06_body_seated_charcoal.step`](output/STEP/06_body_seated_charcoal.step) |

> 完整装配总装：[`assembly_full_with_hair.step`](output/STEP/assembly_full_with_hair.step)（有发版） · [`assembly_no_hair_cyberbot.step`](output/STEP/assembly_no_hair_cyberbot.step)（无发赛博版） · [`assembly_full_with_device.step`](output/STEP/assembly_full_with_device.step)（含开发板参照）

---

## Print & Assembly

详细打印设置、X2D 双喷头异材支撑技巧、零五金装拆步骤与手感排错见 **[打印与安装步骤手册 (`docs/INSTALL_GUIDE.md`)](docs/INSTALL_GUIDE.md)**。

1. **切片打印**：推荐使用 [`output/3MF/`](output/3MF/) 在 Bambu Studio 一键打印（保持 100% 比例与默认摆放朝向，勿点自动朝向）；`P4` 键帽盘开启“逐件打印”可零废料一次出齐橙/青/白三色。
2. **体内穿线与头身合体**：将 Type-C 线从 `06` 身体后背 45° 尖拱穿入、从顶部倾斜颈口穿出 → `01` 头壳压紧套入颈榫。
3. **直插开发板与弹扣合盖**：插好底部 Type-C 线后将原厂整机从后方水平滑入 `01` 头壳 → `02` 后盖先挂顶舌再轻按合盖，两侧 XY 弹力卡舌“咔嗒”锁紧。
4. **双形态切换与扣合耳机**：按需垂直轻套 `03` 白色头发（或不装保持赛博风） → 3 颗键帽自下而上穿入 `04` 耳机曲面座仓 → 轻掰耳机头梁对准两侧定位窝“咔嗒”落位即可。

---

## CAD Engineering Views

![双形态对比与中空 Type-C 穿线通道](output/previews/concept_c_v4_dualmode_hollow.png)

左图为拆下头发后的 **无发赛博机器人形态**（细圆柱活塞推杆与加固曲面座仓外露利落）；右图为 **`06` 身体俯视视图**，清晰展示从倾斜颈口直通后背 45° 尖拱的宽敞 Type-C 中空走线腔。

<table>
  <tr>
    <td width="50%"><img src="output/previews/concept_c_v4_4view.png" alt="4-View CAD render"><br><sub>v4.1 Four-view showcase (front 3/4, front, rear 3/4, right side)</sub></td>
    <td width="50%"><img src="output/previews/concept_c_v4_sections.png" alt="Internal cross-sections"><br><sub>Mid-sagittal hollow USB-C tunnel & horizontal 360° ear-cup section</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="output/previews/concept_c_v4_exploded.png" alt="Exploded assembly view"><br><sub>6-module exploded view (XY living-spring rear cover & keycap feet)</sub></td>
    <td width="50%"><img src="output/previews/concept_c_v4_printbed.png" alt="Print bed orientation"><br><sub>Print-bed orientations (4 modules 0-support + 2 modules build-plate tree)</sub></td>
  </tr>
</table>

---

## Repository Layout

```text
.
├── .github/workflows/   # Automated CAD rebuild check & tag-triggered GitHub Release
├── cad/                 # Parametric CadQuery + Blender 5.2 source, verification & X2D 3MF exporter
├── docs/
│   └── INSTALL_GUIDE.md # Illustrated print & zero-hardware assembly manual
└── output/
    ├── 3MF/             # Ready-to-print Bambu Lab X2D fast-print .3mf kits
    ├── STL/             # 8 watertight printable meshes (Z min = 0)
    ├── STEP/            # 8 editable part STEPs + 3 dual-mode assembly STEPs
    ├── previews/        # Blender Cycles studio hero + VTK engineering/section renders
    └── verification/    # Machine-readable 15/15 fit, wall, slice & SHA-256 evidence
```

---

## Build from Source

Requires **Python 3.11+** (Linux headless rendering needs `libgl1 libegl1 libopengl0`); rebuilding the sculpted hair mesh (`03_hair_crown_white`) or studio hero render (`hero.png`) additionally requires **Blender 5.2+**:

```bash
git clone https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16.git
cd ESP32-S3-Touch-AMOLED-2.16
python -m venv .venv && source .venv/bin/activate
pip install -r cad/requirements.txt

python cad/check_release.py        # Verify published files, SHA-256 manifest & reports (stdlib only)
python cad/build_all.py            # Rebuild all 7 B-Rep parts + Blender hair sculpt (STL & STEP)
python cad/verify_design.py        # Run all 15 strict CAD fit, USB-C sweep & wall checks
python cad/render_views.py         # Optional: regenerate VTK multi-view / section renders
python cad/render_hero_blender.py  # Optional: regenerate 1920x1080 Cycles hero banner (Blender 5.2)
python cad/export_bambu_3mf.py     # Optional: re-slice X2D .3mf kits (requires Bambu Studio)
```

### Verification Status

| Check | Result | Evidence |
|---|---|---|
| Solid & Mesh | 7/7 valid single B-Rep solids · 8/8 watertight STL (0 non-manifold edges) | [`engineering_verification.json`](output/verification/engineering_verification.json) |
| Fit & Clearance | **15/15 pass** · **0.0000 mm³** overlap across all 21 part pairs (`< 0.01 mm³`) | [`engineering_verification.json`](output/verification/engineering_verification.json) |
| Structural Audit | Deck front wall `2.00 mm` · Neck wall `1.95 mm` · XY rear snap strain `0.92%` · `12.4 × 6.8 mm` USB-C pass-through clear | [`engineering_verification.json`](output/verification/engineering_verification.json) |
| X2D Slicing | **5/5 `.3mf` kits pass** (0 warnings, `4/6` modules 0 support toolpath) | [`slice_validation_x2d.json`](output/verification/slice_validation_x2d.json) |

*Prototype status: all 15 geometric, structural-wall, USB-C plug sweep, and Bambu Studio X2D slicing checks pass digitally; physical first-article print verification of snap feel, headset flex over hair, and keycap return is pending first real print.*

---

## License

[MIT](LICENSE) — Waveshare board reference files (`.stp` / `.dxf` / `.pdf`) are not redistributed in this repository and remain the property of [Waveshare](https://docs.waveshare.net/ESP32-S3-Touch-AMOLED-2.16/).
