# 打印与安装步骤手册

适用于 **Waveshare [ESP32-S3-Touch-AMOLED-2.16](https://docs.waveshare.net/ESP32-S3-Touch-AMOLED-2.16/)（原厂带外壳与电池整机版）** 潮玩桌宠外壳（v4.1 量产加固 · 零五金快拆版），涵盖拓竹 X2D 一键打印、通用打印机切片参数及 60 秒无工具双形态装机流程。

---

## 一、准备清单

### 1. 硬件与耗材
| 物品 | 数量 | 说明 |
|---|---:|---|
| Waveshare ESP32-S3-Touch-AMOLED-2.16（带原厂白壳与电池） | 1 | 外形 `46.00 × 46.00 × 22.50 mm`（`R5.80`），**整机后插免拆屏** |
| 五金螺丝 / 螺母 | **0** | 全套采用 **纯零五金卡扣 + 阻尼插榫** 设计，无需任何螺丝或胶水 |
| Type-C 充电 / 烧录数据线 | 1 | 体内中空通道支持标准包胶插头（`≤ 12.4 × 6.8 mm`）直穿后背出线 |
| PLA Basic 耗材（推荐分色） | 约 `96 g` | 炭黑 `46.6 g` + 雪白 `26.2 g`（可选）+ 潮玩青 `19.8 g` + 橙/青/白键帽 `3.1 g` |

### 2. 工具
- 尖嘴钳或水口钳（仅用于轻松剥离头发与耳机底侧的细树状支撑）
- 无需螺丝刀、无需热熔螺母工具

---

## 二、3D 打印指南

### 方案 A：拓竹 Bambu Lab X2D 直接打印 `.3mf`（推荐，零配置）

仓库在 [`output/3MF/`](../output/3MF/) 与 [GitHub Releases](https://github.com/cqzmc/ESP32-S3-Touch-AMOLED-2.16/releases/latest) 直接提供已针对 **Bambu Lab X2D（0.4 mm 喷嘴 / 纹理 PEI 板 / Bambu PLA Basic）** 排盘并切片校验通过的 **高产快打档 `.3mf`**（全部 5 份均经 Bambu Studio 真机配置实测零告警）：

| `.3mf` 文件 | 包含零件 | 层高 / 壁数 / 填充 | 支撑策略 | 预计耗材 | 预计耗时 |
|---|---|---|---:|---:|---:|
| [`AnnieBaby_v4.1_P1_Charcoal_3parts_0Sup_Fast_X2D.3mf`](../output/3MF/AnnieBaby_v4.1_P1_Charcoal_3parts_0Sup_Fast_X2D.3mf) | 01 头壳 + 02 后盖 + 06 中空身体 | `0.24 mm` / 3 壁 / 10% Cubic | **0 支撑** | `46.56 g` | `1h 16m` |
| [`AnnieBaby_v4.1_P2_White_Hair_Light_Fast_X2D.3mf`](../output/3MF/AnnieBaby_v4.1_P2_White_Hair_Light_Fast_X2D.3mf) | 03 可拆卸全包头发（可选装） | `0.24 mm` / 2 壁 / 15% Lightning | 仅底板细树状支撑 | `26.20 g` | `1h 15m` |
| [`AnnieBaby_v4.1_P3_Cyan_Headset_Fast_X2D.3mf`](../output/3MF/AnnieBaby_v4.1_P3_Cyan_Headset_Fast_X2D.3mf) | 04 360° 加固耳机（带曲面座仓） | `0.24 mm` / 3 壁 / 10% Cubic | 仅底板细树状支撑 | `19.80 g` | `0h 57m` |
| [`AnnieBaby_v4.1_P4_Keycaps_3pcs_0Sup_020_X2D.3mf`](../output/3MF/AnnieBaby_v4.1_P4_Keycaps_3pcs_0Sup_020_X2D.3mf) | 05a / 05b / 05c 三颗独立机械键帽 | `0.20 mm` / 3 壁 / 15% Cubic | **0 支撑**（6 mm 裙边） | `3.14 g` | `0h 14m` |
| [`AnnieBaby_v4.1_ALL_SinglePlate_Fast_X2D.3mf`](../output/3MF/AnnieBaby_v4.1_ALL_SinglePlate_Fast_X2D.3mf) | 全套 8 件单盘合打（单色速测） | `0.24 mm` / 3 壁 / 10% Cubic | 仅底板细树状支撑 | `97.18 g` | `3h 38m` |

**Bambu Studio 打印小贴士**：
1. **推荐首件试打顺序**：先打 `P1（炭黑）` → `P3（青色耳机）` → `P4（三色键帽）`，仅 **`69.5 g / 2h 27m`** 即可装出完整**无发赛博机器人形态**并实测按键与穿线；满意后再打 `P2（雪白头发）` 解锁软萌双形态！
2. **三色键帽零擦料塔技巧**：打开 `P4` 后，将打印顺序切换为 **逐件打印（By object）**，分别为 3 颗键帽指定 **橙 / 青 / 白** 料槽，14 分钟零废料一次出齐三色。
3. **拓竹 X2D 双喷头无痕支撑技巧**：打印 `P2 头发` 与 `P3 耳机` 时，如右喷头装有 PETG 或 Bambu Support for PLA，可将支撑接触面指定给右喷头并将顶部 Z 距设为 `0.0 mm`，拆完支撑底部几乎无痕。
4. 保持默认比例 `100%` 与预设摆放朝向，**切勿点“自动朝向”**（耳机背面朝下保证头梁连续 XY 丝路不断裂；后盖外背朝下保证双侧弹力卡舌位于最强 XY 层内）。

---

### 方案 B：其他 3D 打印机使用 `.stl` 切片

下载 [`output/STL/`](../output/STL/) 中的 8 个水密 `.stl` 文件（均已放正至 `Z_min = 0.00 mm`），按以下参数切片：

![热床摆放朝向](../output/previews/concept_c_v4_printbed.png)

| 文件 | 打印尺寸 (mm) | 打印朝向 | 支撑策略 | 推荐参数（0.4 mm 喷嘴） |
|---|---:|---|---|---|
| [`01_head_shell_charcoal.stl`](../output/STL/01_head_shell_charcoal.stl) | `56.1 × 56.1 × 31.0` | 正面屏幕框平贴热床 | **关闭支撑** | 0.24 mm / 3 壁 Arachne / 10% Cubic |
| [`02_rear_cover_charcoal.stl`](../output/STL/02_rear_cover_charcoal.stl) | `51.5 × 50.6 × 6.0` | 外背面平贴热床 | **关闭支撑** | 0.24 mm / 3 壁 Arachne / 10% Cubic |
| [`06_body_seated_charcoal.stl`](../output/STL/06_body_seated_charcoal.stl) | `60.7 × 51.3 × 46.0` | 坐姿底面直立贴床 | **关闭支撑** | 0.24 mm / 3 壁 Arachne / 10% Cubic |
| [`03_hair_crown_white.stl`](../output/STL/03_hair_crown_white.stl) | `80.0 × 51.0 × 67.3` | 直立朝上 | **仅底板细树状支撑**（30°, 顶距 0.20 mm） | **0.24 mm / 2 壁 / 15% 闪电填充**（减重降重心） |
| [`04_headset_arch_cyan.stl`](../output/STL/04_headset_arch_cyan.stl) | `86.5 × 62.4 × 28.0` | 背面平贴热床 | **仅底板细树状支撑**（30°, 顶距 0.20 mm） | 0.24 mm / **3 壁**（保头梁韧性）/ 10% Cubic |
| [`05a/b/c_keycap_*.stl`](../output/STL/) | `11.0 × 11.3 × 29.3` | 键帽底脚直立贴床 | **关闭支撑**（开 `6 mm` 外裙边） | **0.20 mm** / 3 壁 / 15% Cubic |

---

## 三、60 秒零五金装拆流程

![爆炸装配图](../output/previews/concept_c_v4_exploded.png)

### 步骤 1：清理打印件与确认活动缝
1. 轻剥 `03 头发` 内底沿与 `04 耳机` 耳罩背沿的细树状支撑；剥掉 `05a/b/c` 键帽底端的 6 mm 外裙边。
2. 检查 `02 后盖` 两侧 `12 mm` 长悬臂弹力卡舌周围的 U 型退让缝是否干净无首层粘连，用手指轻捏确认可顺滑向内回弹。

### 步骤 2：体内隐藏 Type-C 穿线与头身合体
1. 将 Type-C 充电/烧录线从 **`06 坐姿身体`** 后背 45° 尖拱隧道穿入，沿中空体腔直接从顶部倾斜颈口穿出。
2. 将 **`01 炭黑头壳`** 底部颈槽对准 **`06 身体`** 颈榫压紧到位（带 `0.15 mm` 阻尼配与两侧微卡筋，正常提起头部不会掉身）。

![双形态与中空 Type-C 穿线通道](../output/previews/concept_c_v4_dualmode_hollow.png)

### 步骤 3：直插开发板与纯卡扣合盖
1. 将穿出颈口的 Type-C 插头接入微雪开发板底部接口。
2. 将带原厂白壳的微雪开发板从后方水平推入 **`01 头壳`**（内腔 `0.30 mm` 顺滑余量，直抵前框止口）。
3. 将 **`02 炭黑后盖`** 顶部定位舌先斜插进头壳顶槽，再轻按后盖下半部，两侧 XY 弹力卡舌顺着 38° 导向斜面“咔嗒”落位锁紧。
4. **免工具拆盖**：日后需取出开发板时，用指甲伸入后盖底部中央撬槽轻拉即可无损弹开（无需拆头发）。

### 步骤 4：双形态自由切换 & 扣合键帽耳机
1. **【形态 A：软萌潮玩有发版】** 将 **`03 雪白全包头发`** 对准头壳顶部 2 条定位槽垂直向下轻套到位；**【形态 B：极简赛博机器人版】** 直接跳过此步（或随时拔下头发即可秒切）。
2. 将 **`05a（橙左）`**、**`05b（青中，顶面带盲操定位条）`**、**`05c（白右）`** 从 **`04 青色耳机`** 顶部曲面座仓**下方**穿入（防脱翼片会自动隐入座仓内不会掉落）。
3. 双手轻掰 **`04 青色耳机`** 两侧弹力头梁，自上而下对准 **`01 头壳`** 两侧定位窝扣合（内侧 `1.05 mm` 圆头导向销“咔嗒”入位），3 根活塞推杆自动对准开发板顶部的 `BOOT / PWR / KEY` 按键！

![内部纵横双剖面配合](../output/previews/concept_c_v4_sections.png)

---

## 四、常见问题与首件手感微调

| 现象 | 排查与微调建议 |
|---|---|
| 键帽按压略有摩擦 | 检查键帽裙边边缘是否清理干净；若仍偏紧，可在 `cad/parameters.json` 微调 `keycaps.y_center` 或用细砂纸轻蹭座仓内侧。 |
| 后盖卡扣偏紧或偏松 | 检查不同品牌 PLA 收缩率；可在 `cad/part_head.py` 调整 `snap_fit_gap`（默认 `0.25 mm`）或卡扣挑出量（默认 `0.60 mm`）。 |
| 需插拔左侧 MicroSD (TF) 卡 | 1 秒轻掰取下 `04 耳机` 即可直插左侧 TF 卡槽（日常佩戴时耳罩内已挖空避让腔，绝不顶卡）。 |
| 粗包胶/弯头 Type-C 线材较紧 | 当前中空通道支持 `12.4 × 6.8 mm` 标准插头；若使用超大头弯头线，可增大 `cad/parameters.json` 中的 `body.cable_bore_x / cable_bore_y` 后重跑 `python cad/build_all.py`。 |
