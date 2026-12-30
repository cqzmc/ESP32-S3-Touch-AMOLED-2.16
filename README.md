<div align="center">

# ESP32-S3-Touch-AMOLED-2.16 Enclosure (AnnieBaby Concept C)

**Dual-mode, zero-hardware 3D-printable desktop AI pet enclosure for Waveshare ESP32-S3-Touch-AMOLED-2.16**  
Ready-to-print **Bambu Lab X2D `.3mf`** · Universal **STEP / BLEND** · Parametric **CadQuery + Blender 5.2** source

[![CAD checks](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/actions/workflows/cad.yml/badge.svg)](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/actions/workflows/cad.yml)
[![Release](https://img.shields.io/github/v/release/cqzmc/ESP32-S3-Touch-AMOLED-2.16)](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/releases/latest)
[![Bambu X2D](https://img.shields.io/badge/Bambu_Lab-X2D_3MF_Ready-00AE42)](output/3MF/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[下载打印文件](#quick-download) · [安装手册](docs/INSTALL_GUIDE.md) · [双形态与中空穿线](#cad-engineering-views) · [源码构建](#build-from-source)

</div>

<p align="center">
  <img src="output/previews/hero.png" alt="ESP32-S3-Touch-AMOLED-2.16 Dual-Mode Pet Enclosure Showcase" width="100%">
</p>

<p align="center"><sub>CAD render with simulated screen expressions. Both versions use the same three-colour hoodie and head shell.</sub></p>

---

## Highlights

- **微雪原厂带壳版** · 按 `46 × 46 × 22.5 mm`、圆角 `R5.8` 建模。保留 v4.2 头壳、三边卡扣后盖与 `6°` 仰角，**升级同轴直壁导向键帽与防死锁耳机座仓**（自下顺滑装入、前后 `+0.80 mm` 防脱止口、四周均匀 `0.25/0.30 mm` 间隙、`≥ 1.50 mm` 自由按压行程，完全兼容既有头壳与头发）。设备从后方装入。
- **[拼色卫衣与隐藏插接鞋底](output/previews/hoodie.png)** · 底座主体保留炭灰鞋身、暖白袖口/抽绳与湖蓝手套/胸口内衬；两块湖蓝鞋底沿原色界独立分件，采用**隐藏式自锁燕尾免胶插接**（先偏上 `3.8 mm` 落口再向下滑锁，外观与原三色一体无异，底缘抬高 `+0.15 mm` 不影响平稳）。P5 三色换料由 52 次骤降至 **10 次**，整套耗材由 `161.19 g` 降至 `138.96 g`。仅计主体接地凸包时，27 组估算工况下最小重心边距仍达 `26.65 mm`（支承面积 `3201.2 mm²`）。
- **可拆白发** · 微调刘海高低、鬓角和发梢圆度。内侧为耳机滑套、键帽座和推杆留出空间，可保留无发模式。打印用 P1–P6 的 3MF 分盘工程，头发 STEP 为简化装配模型。
- **隐藏 USB-C 走线** · 从底面沿颈部直孔送入插头，软线弯向后方 `15.6 × 14.5 mm` 尖拱。已用 `12.4 × 6.8 mm` 直头和直径 `4 mm`、弯曲半径 `12 mm` 的线缆模型核对，鞋底分件结构位于鞋面外侧完全不侵入中央走线区。
- **打印准备** · P1、P4、P5、P6 免支撑，P2、P3 保留双壁强树支撑并按建议优化内壁/支撑/空驶速度与加速度，P6 使用 `0.16 mm` 精细盘独立打印双鞋底（仅 9 分钟）。详见[装配手册](docs/INSTALL_GUIDE.md)。本次改版完成数字校验，尚待实物试装。

---

## Quick Download

本次改版的文件以本目录为准。

### Bambu Lab X2D `.3mf`（Bambu Studio 切片工程）

| File | Profile (PLA Basic · 0.4 mm · PEI 65→60°C · 0% 辅扇) | Included Parts & Support | Est. Filament | Est. Time |
|---|---|---|---:|---:|
| [`AnnieBaby_v4.2_P1_Charcoal_2parts_0Sup_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.2_P1_Charcoal_2parts_0Sup_Fast_X2D.3mf) | 0.24 mm · 3W · 15% Cubic · 6 底壳 | 01 头壳 + 02 后盖（**0 支撑**） | `29.48 g` | `0h 56m` |
| [`AnnieBaby_v4.2_P2_White_Hair_Light_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.2_P2_White_Hair_Light_Fast_X2D.3mf) | 0.24 mm · 2W · 15% Lightning · 提速优化 | 03 可拆全包头发（倒扣 `-145°` · 双壁强树支撑 + 8 mm 零间隙裙边） | `30.92 g` | `1h 34m` |
| [`AnnieBaby_v4.2_P3_Cyan_Headset_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.2_P3_Cyan_Headset_Fast_X2D.3mf) | 0.24 mm · 3W · 10% Cubic · 提速优化 | 04 360° 加固耳机（同轴防死锁座仓 · 双壁强树支撑 + 8 mm 零间隙裙边） | `22.06 g` | `1h 09m` |
| [`AnnieBaby_v4.2_P4_Keycaps_3pcs_0Sup_020_X2D.3mf`](output/3MF/AnnieBaby_v4.2_P4_Keycaps_3pcs_0Sup_020_X2D.3mf) | 0.20 mm · 3W · 15% Cubic | 05a/b/c 三颗同轴导向独立键帽（**0 支撑**，内置 Ø16 mm 可撕防倒盘 + 4 mm 零间隙裙边） | `3.32 g` | `0h 22m` |
| [`AnnieBaby_v4.2_P5_Hoodie_3color_0Sup_020_X2D.3mf`](output/3MF/AnnieBaby_v4.2_P5_Hoodie_3color_0Sup_020_X2D.3mf) | 0.20 mm · 3W · 15% Cubic · 7 底壳 · 提速优化 | 06 三色卫衣主体（**0 支撑**，仅 **10 次换料**，含擦料塔） | `52.00 g` | `2h 29m` |
| [`AnnieBaby_v4.2_P6_Cyan_ShoeSoles_2pcs_0Sup_016_X2D.3mf`](output/3MF/AnnieBaby_v4.2_P6_Cyan_ShoeSoles_2pcs_0Sup_016_X2D.3mf) | 0.16 mm · 3W · 15% Cubic · 5 顶 4 底 | 07a/b 双湖蓝隐藏燕尾鞋底（**0 支撑**，背面平贴 `117.5 mm²`） | `1.18 g` | `0h 09m` |
| [`AnnieBaby_v4.2_ALL_SinglePlate_Fast_X2D.3mf`](output/3MF/AnnieBaby_v4.2_ALL_SinglePlate_Fast_X2D.3mf) | 0.24 mm · 3W · 10% Cubic · 提速优化 | 单色全套 10 件试样（双壁强树支撑 + 6 mm 零间隙裙边） | `112.91 g` | `4h 36m` |

> **有发版用 P1–P6（合计约 `138.96 g` / `6h 42m`），无发版省去 P2**。若已打印头壳（P1）、头发（P2）和底座（P5/P6），升级新版同轴顺滑键帽仅需重打 **P3、P4**。P5 的 3 个料槽依次为炭灰、暖白、湖蓝，喷嘴映射 `1 / 2 / 2`，仅 10 次换料。P4 默认为单色，三色键帽需按对象重新配色切片。ALL 为单色试样。

### Universal Source Files (7 Detachable Modules / 10 Pieces)

| Module | Part | Print Size (mm) | Support | STEP |
|:-:|---|---:|:-:|:-:|
| **01** | **Head Shell** 炭黑头壳（全封闭盾形颈槽） | `55.6 × 55.6 × 30.6` | None | [`01_head_shell_charcoal.step`](output/STEP/01_head_shell_charcoal.step) |
| **02** | **Rear Cover** 零五金三边弹扣 + 开放拉槽后盖 | `52.7 × 51.6 × 6.3` | None | [`02_rear_cover_charcoal.step`](output/STEP/02_rear_cover_charcoal.step) |
| **03** | **Detachable Hair** 可拆雪白头发（倒扣 `-145°` 防炒面姿态） | `81.1 × 67.2 × 68.3` | Tree Strong (BP) | [`03_hair_crown_white.step`](output/STEP/03_hair_crown_white.step) |
| **04** | **360° Headset** 加固青色耳机（背面平切稳底） | `86.5 × 62.4 × 26.5` | Tree Strong (BP) | [`04_headset_arch_cyan.step`](output/STEP/04_headset_arch_cyan.step) |
| **05a** | **Keycap Left** 左键帽（橙，同轴导向 + Ø16 可撕防倒盘） | `16.0 × 16.0 × 27.6` | None (Built-in Pad) | [`05a_keycap_left_orange.step`](output/STEP/05a_keycap_left_orange.step) |
| **05b** | **Keycap Center** 中键帽（青，同轴导向 + Ø16 可撕防倒盘） | `16.0 × 16.0 × 28.4` | None (Built-in Pad) | [`05b_keycap_center_cyan.step`](output/STEP/05b_keycap_center_cyan.step) |
| **05c** | **Keycap Right** 右键帽（白，同轴导向 + Ø16 可撕防倒盘） | `16.0 × 16.0 × 27.6` | None (Built-in Pad) | [`05c_keycap_right_white.step`](output/STEP/05c_keycap_right_white.step) |
| **06** | **Hoodie Body** 拼色卫衣主体（带鞋面隐藏自承燕尾榫） | `63.2 × 63.0 × 45.1` | None | [`06_body_seated_charcoal.step`](output/STEP/06_body_seated_charcoal.step) |
| **07a** | **Shoe Sole Left** 左湖蓝鞋底（隐藏自锁燕尾，左右互换） | `14.9 × 15.8 × 3.7` | None (Flat Back) | [`07a_shoe_sole_left_cyan.step`](output/STEP/07a_shoe_sole_left_cyan.step) |
| **07b** | **Shoe Sole Right** 右湖蓝鞋底（隐藏自锁燕尾，左右互换） | `14.9 × 15.8 × 3.7` | None (Flat Back) | [`07b_shoe_sole_right_cyan.step`](output/STEP/07b_shoe_sole_right_cyan.step) |

> 完整装配总装：[`assembly_full_with_hair.step`](output/STEP/assembly_full_with_hair.step)（有发版） · [`assembly_no_hair_cyberbot.step`](output/STEP/assembly_no_hair_cyberbot.step)（无发赛博版） · [`assembly_full_with_device.step`](output/STEP/assembly_full_with_device.step)（含开发板参照）

---

## Print & Assembly

1. 打开对应 3MF，检查机型、喷嘴和耗材料槽，保持原朝向与 100% 比例。3MF 内含分色设置，STEP 不含颜色。
2. 将两块 `07a/b` 湖蓝鞋底偏上 `3.8 mm` 落入 `06` 底座鞋面燕尾榫，平贴后向下滑锁到位（免胶、左右互换）。
3. 先从后方装入带壳设备，确认接口与按键对正，再扣后盖。
4. 抬起底座，从底面穿入直头并插好设备。顺势回收余线，沿盾形颈榫轴线合上头身，将线放入后拱，确认底面坐平。
5. 按需装上头发。将三颗键帽从下方放入耳机键座，对正推杆后装好耳机。详见[打印与安装步骤](docs/INSTALL_GUIDE.md)。

---

## CAD Engineering Views

![双形态对比与中空 Type-C 穿线通道](output/previews/concept_c_v4_dualmode_hollow.png)

左图为拆下头发后的 **无发赛博机器人形态**（细圆柱活塞推杆与加固曲面座仓外露利落）；右图为 **`06` 身体俯视视图**，清晰展示倾斜颈口的 USB-C 直通孔。

<table>
  <tr>
    <td width="50%"><img src="output/previews/concept_c_v4_4view.png" alt="4-View CAD render"><br><sub>v4.2 Four-view showcase (front 3/4, front, rear 3/4 with wide anti-tip base, right side)</sub></td>
    <td width="50%"><img src="output/previews/concept_c_v4_sections.png" alt="Internal cross-sections"><br><sub>USB-C plug and cable in orange, plus horizontal ear-cup section</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="output/previews/concept_c_v4_exploded.png" alt="Exploded assembly view"><br><sub>7-module exploded view (including detached hidden-dovetail cyan shoe soles)</sub></td>
    <td width="50%"><img src="output/previews/concept_c_v4_printbed.png" alt="Print bed orientation"><br><sub>Print-bed orientations (5 modules 0-support + 2 modules build-plate tree)</sub></td>
  </tr>
</table>

<p align="center">
  <img src="output/previews/concept_c_v4_sole_joint.png" alt="Hidden drop-in tapered keyhole dovetail shoe sole joint" width="85%"><br>
  <sub>Hidden glue-free drop-in tapered keyhole dovetail shoe-sole joint (42° self-supporting boot ramp, 45° interlock lips, 1.294 mm min pocket wall, +0.15 mm desk clearance)</sub>
</p>

---

## Repository Layout

```text
.
├── .github/workflows/   # Automated CAD rebuild check & tag-triggered GitHub Release
├── cad/                 # Parametric CadQuery + Blender 5.2 source, verification & X2D 3MF exporter
├── docs/
│   └── INSTALL_GUIDE.md # Illustrated print & zero-hardware assembly manual
└── output/
    ├── 3MF/             # Six separate X2D plates (P1–P6) plus one monochrome test kit
    ├── BLEND/           # Blender 5.2 assembly source (1 × .blend)
    ├── STEP/            # 9 mechanical solids + 1 simplified hair solid + 3 assemblies
    ├── previews/        # Blender Cycles studio hero + VTK engineering/section/joint renders
    └── verification/    # Machine-readable 23/23 fit, kinematic, wall, slice & SHA-256 evidence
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
python cad/build_all.py            # Rebuild all 9 B-Rep parts + Blender hair sculpt (STL & STEP)
python cad/verify_design.py        # Run all 23 strict CAD fit, keycap travel, dovetail, USB-C sweep & wall checks
python cad/render_views.py         # Optional: regenerate VTK multi-view / section renders
python cad/render_hero_blender.py  # Optional: regenerate Cycles banner and studio portrait (Blender 5.2)
python cad/export_bambu_3mf.py     # Optional: re-slice X2D .3mf kits (requires Bambu Studio)
```

### Verification Status

| Check | Result | Evidence |
|---|---|---|
| Solid & Mesh | 13 STEPs re-imported · 10 individual solids · 10 watertight printable meshes (Z min = 0) | [`engineering_verification.json`](output/verification/engineering_verification.json) |
| Fit & Clearance | **23/23 pass** · **0.0000 mm³** overlap across all 36 part pairs (`< 0.01 mm³`) · Keycap bottom-up assembly & `0..-1.50 mm` press travel `0.0000 mm³` (`10.42 mm³` upward anti-drop lock) | [`engineering_verification.json`](output/verification/engineering_verification.json) |
| Structural Audit | Closed 5-wall neck rear bridge `86.9 mm³` (`4.2 mm` solid wall) · Deck front wall `2.10 mm` · Neck front wall `2.20 mm` · Hidden dovetail sole lock `3.55 mm³` (`1.294 mm` min pocket wall, `117.5 mm²` bed contact, `+0.15 mm` desk gap) · Body-only estimated min CG margin `26.65 mm` (`3201.2 mm²` hull) | [`engineering_verification.json`](output/verification/engineering_verification.json) |
| X2D Slicing | **7/7 `.3mf` kits pass** (0 warnings, `5/7` modules 0 support toolpath; P3 `22.06 g` + P4 `3.32 g` + P5 `52.00 g` / 10 swaps + P6 `1.18 g` @ 0.16 mm) | [`slice_validation_x2d.json`](output/verification/slice_validation_x2d.json) |

*The head interface keeps the v4.2 fit. Stability, fit and slicing checks for the new hoodie and hair are digital. Physical testing is pending.*

---

## License

[MIT](LICENSE) — Waveshare board reference files (`.stp` / `.dxf` / `.pdf`) are not redistributed in this repository and remain the property of [Waveshare](https://docs.waveshare.net/ESP32-S3-Touch-AMOLED-2.16/).
