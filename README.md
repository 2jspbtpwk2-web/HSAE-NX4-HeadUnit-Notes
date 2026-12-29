<div align="center">
  <img src="docs/assets/nx4c-notes-mark.svg" width="112" height="112" alt="HSAE NX4C Notes 项目标识：深色底上的琥珀色信号波形与 NX4C 字样">
  <h1>HSAE NX4C Notes</h1>
  <p><strong>Read-only systems research for the HSAE NX4C head unit.</strong><br>
  Authorization boundaries, vehicle-data paths and CAN-level signal notes for the 2023 Hyundai Tucson L.</p>
  <p><sub>车机系统只读逆向笔记 · 系统分层 / 授权边界 / 车辆数据通道 / CAN 帧级解码 · 2023 款途胜 L</sub></p>
  <p>
    <img src="https://img.shields.io/badge/Research-Read%20only-B45309?style=flat-square&amp;labelColor=0F172A" height="20" alt="Research scope: read only">
    <img src="https://img.shields.io/badge/Target-2023%20Tucson%20L-334155?style=flat-square&amp;labelColor=0F172A&amp;logo=hyundai&amp;logoColor=white" height="20" alt="Target: 2023 Tucson L">
    <img src="https://img.shields.io/badge/Platform-HSAE%20NX4C-92400E?style=flat-square&amp;labelColor=0F172A&amp;logo=nxp&amp;logoColor=white" height="20" alt="Platform: HSAE NX4C">
    <img src="https://img.shields.io/badge/Focus-CAN%20%C2%B7%20Binder%20%C2%B7%20SDK-9A3412?style=flat-square&amp;labelColor=0F172A" height="20" alt="Focus: CAN, Binder and SDK">
    <img src="https://img.shields.io/badge/License-MIT-15803D?style=flat-square&amp;labelColor=0F172A&amp;logo=opensourceinitiative&amp;logoColor=white" height="20" alt="License: MIT">
  </p>
  <p>
    <strong><a href="#english-overview">English overview</a></strong>
    &nbsp;·&nbsp; <a href="#zh-overview">简体中文</a>
    &nbsp;·&nbsp; <a href="docs/DEVICE-PROFILE.md">设备档案</a>
    &nbsp;·&nbsp; <a href="docs/can/CAN-SIGNAL-NOTES.md">CAN 信号笔记</a>
    &nbsp;·&nbsp; <a href="docs/reverse-engineering/SECURITY-BOUNDARIES.md">权限边界</a>
    &nbsp;·&nbsp; <a href="https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44">配套应用 ↗</a>
  </p>
</div>

## English overview

### Scope and purpose

**HSAE NX4C Notes** is a sanitized research notebook from a read-only study of the head unit fitted to the **2023 Hyundai Tucson L**. The target is HSAE NX4C (`nx4c_avnt_imx6q`): NXP/Freescale i.MX6Q, Android 4.4.3 (API 19), firmware `NX4C_AVNT_V1.08.4`, with a 960×1280 portrait display. It asks a practical interoperability question: on this stock head unit, what vehicle data can a third-party app read through public or legitimately available interfaces, why are other values gated, and how should the data that is available be interpreted?

### What the notes explain

- **System layers and identity.** How app-facing `com.hsae.autosdk.*` APIs, `AutoCore` (UID 1000, platform-signed Binder services), the Infobank TMS stack and MCU/vehicle buses relate to one another. Copying an APK into `/system/app` or declaring `sharedUserId` does not confer the platform signature or UID 1000 identity.
- **Authorization boundaries.** The package-bound, permission-masked `VehicleListener` key model (`parseKey`: Base64 → XOR → JSON with package and `data1`/`data2` masks), why platform signing does not exempt a caller from data-key checks, and which TMS Binder paths are limited to system or specially permitted callers. No usable key or private signing material is published.
- **Vehicle-data paths and CAN decoding.** The vehicle-data chapter surveys six practical surfaces: public SDK getters, no-key `VehicleStatusListener` callbacks, key-gated `VehicleListener` callbacks, system-level TMS Binder callbacks, root-read `TLC`/`TLCJ` diagnostic logs, and root-only inspection of `vcrmData`. For this car, the CAN text stream is the most complete verified read-only channel; `vcrmData` is not claimed to be fully decoded. The CAN notes record verified frame positions for turn indicators, headlights and brake light (`ICU_07_200ms`, `ICU_03_200ms`), gear (`TCU_01_10ms_1`), and EPB steady codes (`01/28`, `00/24`) versus transition codes (`00/38`, `00/3C`). They also explain why “dead” log keys such as `TSig*` and `StopLamp*` stay zero and must not override real frame bytes.
- **Read-only tooling.** A small set of shell and Python 3 scripts copies evidence for offline analysis, summarizes drive logs, and screens candidate fields. They perform no vehicle control, and the `vcrmData` and TMS parsers list candidates rather than claiming a final format.

### Evidence, unknowns and responsible use

Four evidence labels are used throughout: **Verified** (direct on-vehicle capture, command output or observation), **Static analysis** (APK structure and call paths), **Inference** (plausible but not directly confirmed), and **Unknown** (no evidence yet). Historical snapshots retain earlier interpretations on purpose; where static reading and later vehicle experiments disagree, observed behavior wins and the revised [CAN signal notes](docs/can/CAN-SIGNAL-NOTES.md) state the correction. Open questions remain visible, including steering-angle sign, complete sunroof value semantics, DTC bytes, A/C frame meanings and full `vcrmData` decoding.

The work was performed on the author's own device for learning, maintenance and interoperability research. It is not official documentation from HSAE, Infobank or Hyundai/Kia. Root read-only logs and public getters are the observation methods used here; control, upgrade and diagnostic-clear chains appear only as static-analysis records and are not recommended procedures. The public edition contains no manufacturer APKs, firmware, private keys, usable authorization keys, raw vehicle captures or personal data.

### Bounded runtime note (2026-12-29)

A later system-side observation on the target firmware concerned a third-party `RemoteRenderService` experiment carrying a visibility gate. In one stationary, read-only on-vehicle session, covering the desktop with Settings produced the lifecycle records `render.pause` and `surface.destroy`; the card's render heartbeat stopped advancing and the captured screen showed Settings with no card overlay. Returning through an explicit HOME-category Intent restored the Surface, first frame, dynamic card and heartbeat with the same PID; the second recovery took about **17.5 s** in that single observation. This is a bounded result for one build and scene, not evidence for physical HOME-key behavior, frame-rate or latency targets, other applications or firmware, or real driving. A separate short fixed-PID `/proc/<pid>/stat` sample (19 samples over 180.073 s) measured **15.92%** single-core-equivalent average CPU and a **19.29%** peak in a 10 s window, below that run's 40% budget; it is not a speedup against a historical build or a long-duration device guarantee. The [companion evidence notes](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44/blob/main/docs/COMPATIBILITY-AND-EVIDENCE.md) give the measurement scope and remaining unknowns.

**Probe safety on this target.** Do not use `dumpsys power` or a `DisplayPowerController` dump as a “no-side-effect” probe. During evidence collection on 2026-12-29 it triggered a `NullPointerException` at `DisplayPowerController.dumpLocal:1270` in `system_server` and restarted the Android framework (not a whole-vehicle power or kernel reboot). This is an on-target safety observation, not a claim that the same dump is safe on other firmware or a complete root-cause analysis. Ordinary read-only vehicle telemetry apps do not call it; see the [device profile](docs/DEVICE-PROFILE.md#6-开发者自身环境的已知边界避免误导).

**Companion application.** [VehicleInfo](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44) turns confirmed signals into a read-only desktop card and portrait app. This repository explains **what the head unit is, why access behaves as it does, and what remains unknown**; the companion focuses on how to build a display from the confirmed subset.

**Start here:** [Device profile](docs/DEVICE-PROFILE.md) · [CAN signal notes](docs/can/CAN-SIGNAL-NOTES.md) · [Security boundaries](docs/reverse-engineering/SECURITY-BOUNDARIES.md) · [VehicleInfo companion](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44)

---

<a id="zh-overview"></a>

## 项目概览

> **目标车型：2023 款北京现代途胜 L**（第五代途胜 L 长轴距版，国内车型）· 车机 **航盛 HSAE NX4C** · 最后更新：2026-12-29

本仓库是对 **2023 款途胜 L 原车 HSAE NX4C 车机**的只读逆向工程与数据通道研究笔记。内容包括：系统分层与核心调用链、UID 1000 / 平台签名 / Binder 权限边界、车辆数据接口与授权 key 模型、Infobank `TLC/TLCJ` CAN 诊断日志的帧级解码表、一套只读抓包/解析小工具，以及仍属未知的问题清单。

这些结论来自对自有设备的只读静态分析与实车抓包；目标不是破解或控制车辆，而是回答一个具体问题：**在原厂车机上，一个普通第三方 App 能合法/安全地读到哪些车辆数据、为什么拿不到另外一些、拿到后如何正确解释。**

> **性质与免责声明**：个人学习、自有设备维护与互操作研究笔记，**非 HSAE、Infobank、现代/起亚或任何厂商官方文档**，不代表其立场。仓库只包含文字结论、类名/方法名/Binder 名字清单与自写脚本；**不包含**厂商 APK、系统镜像、平台签名私钥、私有证书、任何授权 key、真实车辆抓包、VIN/车牌/位置或个人信息。文中的控制、升级、诊断清除等写链路只是**静态分析记录**，不建议照做；不要用本仓库尝试绕过授权或用于未授权车辆操作。在自有车辆上使用任何示例前请自行备份并确认风险。

---

## 一、目标车型和设备档案

| 项目 | 记录 |
|---|---|
| 目标车型 | **2023 款北京现代途胜 L**（第五代途胜 L，国内长轴距版） |
| 车机硬件/软件型号 | 航盛 HSAE **NX4C**，`nx4c_avnt_imx6q`（设备指纹 `Lenovo/nx4c_avnt_imx6q/nx4c_avnt_imx6q:4.4.3/…`） |
| SoC | Freescale / NXP **i.MX6Q**（四核 Cortex-A9 架构）；实车采样时系统只报告 CPU0–1 在线，governor `performance`，最高 996 MHz |
| RAM / 数据区 | 约 2 GB 内存、无 swap；/data 约 4 GB 可用空间（采样时 free≈4.0 GB） |
| 操作系统 | **Android 4.4.3 / API 19**，版本号 `NX4C_AVNT_V1.08.4` |
| 内核 | Linux 3.0.35（`gcc` Android 构建；设备报告） |
| 屏幕 | 960×1280 竖屏，density 160（1 dp = 1 px） |
| 原厂桌面 | `com.hsae.d531mc.launcher`（UID 1000，`sharedUserId=android.uid.system`，平台签名） |
| 原厂地图卡片 | 地图服务由 Launcher 的私有槽位承载（`WindowManager.addView`，`type=2002`，SurfaceView），它不是 Android AppWidget |
| 权限能力 | 固件自带 `su`；无线 ADB 调试在开发者选项中；端口每次开机可能改变（例如 `IP:5555`，不保证固定） |
| 本项目访问方式 | 全程**只读**：`su` 读系统日志、公开 SDK getter/回调、只读复制数据文件；不写系统分区、不改 governor/CPU 核、不写入车辆控制接口 |

> **适用性边界**：所有帧位定义、文本键、UID、包名与 Launcher 行为均来自 **2023 款途胜 L + HSAE NX4C + `NX4C_AVNT_V1.08.4`** 这套具体组合。其他年款、其他主机厂或固件更新后可能变化；本仓库不保证适用于其他车型/年款。配套应用仓库：[VehicleInfo-HSAE-Android44](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44)。

---

## 二、仓库内容与阅读路线

```text
.
├── README.md                              本文：结论总览、目标车型、工具用法、边界
├── docs/
│   ├── DEVICE-PROFILE.md                  ★ 车机/车型硬件软件档案、身份、进程、数据通道索引
│   ├── can/
│   │   ├── CAN-SIGNAL-NOTES.md            ★ 修订后的最终 CAN 结论：帧位、死键、挡位、手刹、空调、未解项
│   │   ├── signal-map-20261127.md         2026-11-27 逐帧 A/B 差分原始实测记录（历史快照）
│   │   ├── system-archive-20261116.md     早期系统速查：身份/分层/ServiceManager/数据通道（部分被后续修订）
│   │   ├── signal-matrix-20261116.md      早期信号矩阵（含已修正推断，历史快照）
│   │   └── data-dictionary-20261115.md    最早的 SDK 数据字典草稿（历史资料）
│   └── reverse-engineering/
│       ├── README.md                      逆向总览、方法、文件导航
│       ├── ARCHITECTURE.md                系统分层与核心调用链（App → SDK → AutoCore → MCU）
│       ├── PRIVILEGE-MAP.md               UID 1000 / 平台签名应用清单与权限面
│       ├── AUTH-AND-KEY.md                VehicleListener key、parseKey、AuthorityManager
│       ├── SECURITY-BOUNDARIES.md         普通 App / 系统 App / root 三种身份能做什么
│       ├── WINDOW-CONTROL.md              车窗/天窗控制的真实调用链（仅记录，不建议调用）
│       ├── TMS-DIAGNOSE-UPGRADE.md        TMS、诊断 DTC、Soc 升级链路（仅静态记录）
│       ├── APP-DEEP-DIVE.md               重点预装应用的深入分析
│       ├── CLASS-INVENTORY.json           10 个高权限 APK 的类/方法/Binder 字符串清单（脱敏路径）
│       └── TOOLING.md                     所用逆向工具与网络受限记录
├── tools/
│   ├── capture-root-can.sh                设备端只读复制 vcrmData 与 logcat 信号
│   ├── analyze-drive.py                   行车日志基础统计（速度/转速等分布）
│   ├── analyze_tms.py                     TMS 原始数据候选分析
│   ├── parse-vcrm.py                      vcrmData / logcat 字符串与浮点候选初筛
│   └── vehicle-data.schema.json           车辆数据字段模式草稿
├── LICENSE                                MIT
└── .gitignore
```

阅读建议：

1. **只想看 CAN 怎么解** → `docs/can/CAN-SIGNAL-NOTES.md`；
2. **想知道为什么第三方 App 拿不到某些值** → `docs/reverse-engineering/SECURITY-BOUNDARIES.md`、`AUTH-AND-KEY.md`、`ARCHITECTURE.md`；
3. **想了解本车的 Android 身份/进程/数据通道全貌** → `docs/DEVICE-PROFILE.md`；
4. **要看根因证据** → `signal-map-20261127.md` 及 `CLASS-INVENTORY.json`；
5. **要复用工具** → 下文 `tools/` 章节。

---

## 三、关键结论速览

### 3.1 系统分层与身份（【静态分析】+【已验证】）

```text
第三方 / 预装 App
   │  Java: com.hsae.autosdk.*（Vehicle / Air / Diagnose / Tms / Soc / Authority …）
   ▼
AutoCore  com.hsae.core  (UID 1000，平台签名) — IVehicle / IDiagnose / ISoc / ITms / IVehicle … Binder 服务
   │  JNI / Binder / UART
   ▼
TMS 域 (infobank.com.tmslogic / tlscan / tlsui) — libinfobank_can_lib.so 等 JNI 库
   │  UART / CAN / SPI
   ▼
MCU / 车身 / CAN 总线 / 摄像头 / 音频
```

- **统一平台签名**：AutoCore、Launcher、DuerOsAdapter、Tools、dadiagnose、TLU、ViewMonitor、全景标定/泊车等系统应用均为 `sharedUserId=android.uid.system` → **UID 1000**，并带 Freescale 平台/测试证书（公钥指纹 `SHA-256: 7fbae817…d6d804`，主题含公开 `android@freescale.com`）。这是**公钥证书，不是私钥**；没有平台私钥无法签出同身份应用。把普通 APK 复制到 `/system/app`、改 `sharedUserId` 也不会自动获得平台权限。
- **AutoCore 是中间件核心**：`CLASS-INVENTORY.json` 记录了约 398 个相关类与 40 个 `com.hsae.auto.IBINDER_*` Binder 服务名，如 `IBINDER_VEHICLE`、`IBINDER_TMS_MANAGER`、`IBINDER_DIAGNOSE`、`IBINDER_AUDIO_SOURCE`、`IBINDER_SOURCE`、`IBINDER_AIR`、`IBINDER_REVERSE`、`IBINDER_SOC`、`IBINDER_NAVIGATION`、`IBINDER_SETTINGS` 等。
- **Launcher 地图卡片不是 AppWidget**：原厂 Launcher 通过 `WindowManager.addView`（`type=2002`，SurfaceView，960×540，RGB_565）承载地图服务，并通过 `IRemoteRenderInterface` 把 Surface 交给被认可的地图包绘制；另有 `map_control`、`com.hsae.permission.simulate`、`IRemoteRenderCallback`/`IMapWidgetControl` 等控制路径（详见 `docs/reverse-engineering/ARCHITECTURE.md §6` 与配套应用仓库）。
- **root 只读通道**：`su -c id` 返回 uid=0；可只读抓取系统日志与 CAN 文本流。root 只给 shell 身份，不自动给 App 系统签名或 UID 1000 的 Binder 身份。

> 注意：`docs/reverse-engineering/` 是 **2026-11 中期的静态分析快照**。当时部分推断（例如「第三方 `RemoteRenderService` 卡片永远不会被 Launcher 绑定」）后来被实车实验修正。静态分析与实车行为不一致时，**以实车结果为准**，历史文档保留作演进记录而不是当前结论。

### 3.2 车辆数据的主要通道

| 通道 | 权限 / 条件 | 可取内容 | 证据等级 |
|---|---|---|---|
| HSAE SDK 公开 getter（`com.hsae.autosdk.vehicle.Vehicle` 等，通常反射调用） | 普通 App 可调，无需特殊 key | 车速、挡位、手刹（本车 `getParkState` 恒返回 0，不可用）、ACC/IGN、车门、胎压（行驶后有效）、安全带、部分回调 | 【已验证】+【静态分析】 |
| 无 key 的 `VehicleStatusListener` 基础回调 | 普通 App，注册基础监听 | 车速、挡位、车窗/天窗、灯光/转向的部分状态等（如 `onCarWindowStatus` 实测有数据） | 【已验证 车窗】；其余【静态分析】 |
| 带包名绑定 key 的 `VehicleListener` | `parseKey(key, packageName)` 校验；`data1/data2` 位掩码 | RPM、总里程、ABS/EPS/VCD 故障、蓄电池等高级数据 | 【静态分析】+ 开发期自有设备调试事实；**本仓库不含任何可用 key** |
| TMS Binder（`IBINDER_TMS_MANAGER` / `TmsVehicleInfoAidl`） | 系统级 / 预装身份或特定 Binder 权限 | 原始 `byte[]` / `String[]` 回调（如 `rpm:%d`、`odometer:%.1f`、`TEMP_ENG:%f` 格式串） | 【静态分析】 |
| **root：`TLC` / `TLCJ` CAN 诊断日志** | `su` + `logcat -s TLC:D TLCJ:D` 写文件 | 帧行 + 键值信号；本车实测**最全的只读通道**，需要解析约 8 MB 轮转文本 | 【已验证】 |
| `libinfobank_can_lib.so` / `vcrmData` 文件 | root 只读访问 | 原始二进制/内部状态；`tools/parse-vcrm.py` 只做字符串/浮点候选初筛，**不宣称完全解码** | 【静态分析】/【未知】 |

**通道选择的工程结论**：对普通第三方 App，基础 getter/回调够用但不全；对自有设备上的只读显示，root CAN 日志文本流是覆盖面最广的可靠来源；高级 key 回调有独立授权且本仓库不提供 key。

> 日志里存在同名「文本键」不等于真值：`TSigFL/FR/RL/RR`、`Hd_lt_*`、`StopLampL/R`、`BiL/BiR`、`EPB_F_LAMP` 在本车**恒为 0（死键）**。转向/远近光/刹车灯/手刹必须从 CAN 帧字节解。详见 [`docs/can/CAN-SIGNAL-NOTES.md`](docs/can/CAN-SIGNAL-NOTES.md)。

### 3.3 CAN 帧级速查（【已验证】，来自多轮实车抓包差分）

原始日志行例：

```text
11-27 09:53:47.640 D/TLCJ    (  613): ID:ICU_07_200ms Len:8 : 6A 50 00 D0 30 05 00 00
```

8 个十六进制字节记为 `b0..b7`。本车 `TLC/TLCJ` 日志合计约 **13 KB/s**，实车阶段抓包约 15–43 MB、时长 20 分钟到 2 小时。

| 信号 | 帧 | 位置 | 编码 / 含义 | 证据 |
|---|---|---|---|---|
| 左转向灯 | `ICU_07_200ms` | `b5 & 0x04` | 置位=亮 | 【已验证】 |
| 右转向灯 | `ICU_07_200ms` | `b5 & 0x10` | 置位=亮 | 【已验证】 |
| 双闪 | `ICU_07_200ms` | `b5 & 0x14` | 两位同置（应用语义映射为 3） | 【推断/应用检测】 |
| 近光灯 | `ICU_07_200ms` | `b5 & 0x01` | 置位=亮 | 【已验证】 |
| 远光灯 | `ICU_07_200ms` | `b4 & 0x40` | `0x30→0x70` | 【已验证】 |
| 刹车灯 | `ICU_03_200ms` | `b6 & 0x04` | 置位=亮 | 【已验证】 |
| 刹车（EMS 侧） | `EMS_02_10ms_1` | `b4 & 0x01` | `0x10→0x11`，与刹车灯同步 | 【已验证】 |
| 主驾车门 | `ICU_02_200ms` | `b3 & 0x01` | `0x50→0x51` 开 | 【已验证】 |
| 挡位 | `TCU_01_10ms_1` | `b4` | `0x10`=P、`0x15`=D、`0x16`=N、`0x17`=R；日志 `gear` 文本 = `b4 − 0x10` | 【已验证】 |
| 手刹·已拉起 | `EPB_01_50ms_1` | `b3=0x01, b6=0x28` | 稳态 | 【已验证】 |
| 手刹·已释放 | `EPB_01_50ms_1` | `b3=0x00, b6=0x24` | 稳态 | 【已验证】 |
| 手刹·释放过程 | `EPB_01_50ms_1` | `b3=0x00, b6=0x38` | 过渡码，持续约 1 s | 【已验证】 |
| 手刹·夹紧过程 | `EPB_01_50ms_1` | `b3=0x00, b6=0x3C` | 过渡码，持续约 1 s | 【已验证】 |
| 车窗 | 无 CAN 帧，走 MCU 回调 | `onCarWindowStatus(boolean×4)` | `true=开`；顺序左前、右前、左后、右后 | 【已验证】 |
| 天窗 | MCU 回调 `onSunroofStatus` | 原始值如 `3,3,0,0,1` | 存在数据，数值语义【未知】 | 【已验证存在】 |

**日志节奏不是总线实时周期**：`ICU_07_200ms`、`EPB_01_50ms_1` 名字里的 200 ms / 50 ms 是总线周期，但本车诊断日志打印节奏实测约 **0.5 s 一条**（1206 s 共约 2388 行；间隔中位约 0.5 s，个别固件最长 1.51 s）。因此应用层不能假设 50 ms 更新，也不能用单帧 0 熄灭转向灯。

**手刹实测切换序列**：

```text
01/28（已拉起） → 约1s 00/38（释放中） → 约2s 00/24（已释放） → 约1s 00/3C（夹紧中） → 01/28（已拉起）
```

`leg3` 动作阶段统计：`01/28`=1167、`00/24`=12、`00/38`=7、`00/3C`=8；行驶阶段 3447 帧中 `00/24`=3215、`01/28`=227。过渡码只在状态切换时出现，稳态从不抖。**应用侧正确做法**：只把 `01/28` 与 `00/24` 作为候选，连续两帧一致才提交显示；过渡码不直接显示；启动首帧前显示 `--`，1–2 s 后出稳态。

**转向灯**：抓包显示亮灯期间 `ICU_07` 位持续为 1（3–6 s，长时 15 s），并不跟随灯泡闪烁相位；`ICU_06_200ms` 全程恒为 `55 00 00 00 00 00 00 00`。若应用要视觉上“闪”，只能由应用层根据亮/灭状态自行实现。

### 3.4 授权模型与安全边界（【静态分析】）

- `VehicleManager.registerVehicleCallback` → `parseKey(key, packageName)`：Base64 解码 → XOR → JSON（`packagename/year/month/day/data1/data2`）→ 校验包名和权限位掩码；失败返回 null。**没有“UID 1000 免检”分支**；系统签名不等于高级数据 key。
- `AuthorityManager` 管理地图、QQ、音频等应用的音源/焦点类权限，**不是**车辆数据 key。
- 车窗、天窗控制（`driverWindowControl` / `astWindowControl` 等）由语音适配器、Tools 等 UID 1000 预装应用直接下到 `CarController → MCU`，普通 App 没有该身份，也没有公开合法入口。
- 诊断清除（`IDiagnose`）与升级（`ISoc.upgrade`）是高风险写链路，不属于只读研究范围。
- 三种身份边界详表见 [`docs/reverse-engineering/SECURITY-BOUNDARIES.md`](docs/reverse-engineering/SECURITY-BOUNDARIES.md)。

### 3.5 运行观测与探针边界（2026-12-29）

以下从系统侧记录目标固件上的运行现象；应用侧实现、测量口径与证据等级见配套应用仓的 [适配边界、证据状态与已知未知](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44/blob/main/docs/COMPATIBILITY-AND-EVIDENCE.md)。

- **第三方 `RemoteRenderService` 的可见性门观测【已验证，单次受控场景】**：在 2023 款途胜 L 目标车机、静止停车、只读车辆数据的带门控实验构建上，进入系统 Settings 后先后记录 `render.pause`、`surface.destroy`；卡片渲染心跳冻结，截屏只见 Settings，无卡片叠加。以显式 HOME category Intent 回桌面后，观察到 Surface 重建、首帧、动态卡片与心跳恢复，PID 保持；第二轮从发起恢复到首帧约 **17.5 s**。旧模拟 HOME 键/广播路径不稳定，旧脚本 `home` 阶段 SKIP，其整体 `verdict=false` 既不代表本次核心修复失败，也不代表全部验收通过。物理 HOME 键、逐帧 FPS、≤1200 ms 等时延目标、其他应用/固件与真实行车均未验证。这是应用实验的边界观察，不是系统提供的通用生命周期保证。
- **CPU 观测口径【已验证，短时有界】**：目标机上旧脚本依赖的 `dumpsys cpuinfo` 文本解析没有可用结果；本次改用固定卡片进程 PID 的 `/proc/<pid>/stat` `utime+stime` 差值（Android `USER_HZ=100`）除以宿主单调墙钟。19 个样本、180.073 s，期间渲染心跳推进且 PID 无重启：单核等价平均 **15.9158%**（约 15.92%）、10 s 窗口峰值 **19.2942%**（约 19.29%），低于本次 40% 单核等价预算。双核容量归一约 7.96% 仅辅助换算，不能用来声称占用更低或预算更宽松；该结果不是相对历史旧版的降幅，也不是设备长时间基线。
- **工具安全警告｜不要把 `dumpsys power` 当成无副作用探针【目标固件实测风险】**：2026-12-29 在本项目取证中，对目标车机运行 `dumpsys power`／触发 `DisplayPowerController.dumpLocal:1270` 的空指针崩溃（`NullPointerException`），导致 `system_server` 与 Android 框架重启；这不是整机供电或内核重启。普通只读车辆信息 App 不调用它。具体触发条件与根因【未知】，不要为判断屏幕亮灭/电源状态在目标车机上试探性运行；其他固件是否同样受影响亦未验证。

---

## 四、`tools/`：只读采集与分析脚本

脚本均只依赖 Python 3 标准库或 POSIX shell，仅做**只读**操作；从作者环境移植时已去掉个人路径引用，输入/输出路径请通过命令行参数或脚本头部说明传入。

| 文件 | 作用 | 读什么 / 写什么 |
|---|---|---|
| `tools/capture-root-can.sh` | 设备端 root shell 脚本：只读复制 `infobank.com.tlscan/vcrmData`、`logcat -d` 到 `/sdcard/VehicleInfo/can/`，再筛 rpm/odometer/TEMP_ENG 等关键字 | 读系统文件/日志；只写 `/sdcard/VehicleInfo/can/` |
| `tools/analyze-drive.py` | 对抓到的行车日志（`TLC/TLCJ` 文本）做统计：速度/转速等分布、按 `ID:` 帧汇总；作为离线分析模板 | 只读文件，打印报告 |
| `tools/analyze_tms.py` | 对 TMS 原始数据做候选格式探测（`rpm:%d` 等格式串），格式未完全标定 | 只读，打印候选 |
| `tools/parse-vcrm.py` | 只读扫描 `vcrmData` / logcat 中的可打印字符串与浮点候选，**只列候选、不下结论** | 只读，打印候选 |
| `tools/vehicle-data.schema.json` | 车辆数据字段模式的草稿（给二次开发/解析器参考） | JSON schema 草稿，非最终规范 |

示例（只读，需设备已 root；路径按实际环境替换）：

```bash
# 1) 推只读抓取脚本到外部存储
adb push tools/capture-root-can.sh /sdcard/VehicleInfo/can/
# 2) 在车机上以 root shell 执行（脚本只 cp / logcat -d）
adb shell su -c 'sh /sdcard/VehicleInfo/can/capture-root-can.sh'
# 3) 拉回本地分析
adb pull /sdcard/VehicleInfo/can ./captures/
python3 tools/parse-vcrm.py ./captures/vcrmData
python3 tools/analyze-drive.py ./captures/logcat.txt
```

> 脚本没有自动安装、改造或控制车辆的代码；示例里 `su -c sh` 执行的也只是项目自带的只读复制脚本。请勿把它改造成对车辆或系统有副作用的工具。

---

## 五、方法与证据等级

- **【已验证】**：实车抓包逐帧 A/B 差分、多轮统计、真实命令输出（例如某几帧 `b5` 从 `00→04` 与操作对应、`EPB` 序列、`su -c id`）。
- **【静态分析】**：对系统 APK 的 aapt/dexdump/androguard 读结构与调用路径得出。`CLASS-INVENTORY.json` 记录了 10 个高权限 APK 的类/方法/Binder 字符串，不包含 APK 本身与反编译源码全文。
- **【推断】**：语义上合理但还没有直接实车验证（如双闪由两位同置推断、部分故障位）。
- **【未知】**：尚无数据或未做对照；见下节。

分析工具方面：`aapt` + `dexdump` + `androguard` 完成结构分析；曾查找 jadx / apktool，但当时网络受限未安装，因此文档中不会有声称来自它们的结论。详见 `docs/reverse-engineering/TOOLING.md`。

**勘误意识**：历史文档按日期保留原始推断，不做静默篡改。后来证实的修正都反映在 `CAN-SIGNAL-NOTES.md` 或本文：
- 行驶 96.5 km/h 时 `TCU_01_10ms_1` 的 b4 实测全为 `0x15`=D，纠正早期把 R 写成某个值的误记；
- `TSig*`/`Hd_lt_*`/`StopLamp*` 等文本键在灯亮时仍为 0 → 判为死键，真值改由帧字节解析；
- Launcher 对第三方 `RemoteRenderService` 卡片的绑定并非“绝对不可能”，图形权限与 `map_control` 路径在实车可操作（配套应用仓库有完整实现）；
- `EPB_01` 过渡码不是噪声/抖动，而是释放/夹紧过程的状态码。

---

## 六、尚未解决的问题（明确【未知】）

以下事项没有足够实车证据，**不要在生产逻辑里写死为已确定**：

1. **方向盘转角符号方向**：回调有数值（约 −368°～+355°），但正负方向未与实车打方向对照。
2. **胎压**：仅行驶后才有有效值（停着帧里为 `FF`）——现象已验证，但休眠/阈值细节未全解。
3. **挡位异常值**：`TCU` b4 的 `0x12`/`0x19` 等可能对应 S/M 或过渡态；日志 `gear` 数值 9/12 的语义与映射未确认。
4. **天窗/门位/车窗具体格位**：车窗 4 路顺序已验证（左前/右前/左后/右后），天窗 `onSunroofStatus` 原始值语义、全部车门位置与窗的对应未完全对照。
5. **故障/DTC 字节**：`L_MIL` 等灯映射部分依赖窗口内是否出现该键（可能有边界抖动）；完整 DTC 需诊断 Binder，未做。
6. **`vcrmData` 二进制格式**：`parse-vcrm.py` 仅做候选初筛，未完整解码。
7. **空调状态帧**：`DATC_03/05/06/07_200ms` 在开关机/调温时多字节同步变化，但逐位含义未知；设定温度 `DrC/DrF`（℃）和 0=关闭、常见 16、实测调温 15–20 是已观察到的部分。
8. **黑盒/其他固件差异**：日志节奏提到个别固件最长间隔达 1.51 s；换固件后帧位、文本键与 Binder 行为是否保持兼容未验证。
9. **TMS 原始格式**：`rpm:%d`、`odometer:%.1f`、`TEMP_ENG:%f` 等为候选格式串，完整字段映射未确认。
10. **CAN 位在双闪时的行为**：由“两位同置”推断；尚未独立采集验证。

完整列表与依据见 `docs/can/CAN-SIGNAL-NOTES.md §9` 与各历史快照的“未知”段落。

---

## 七、脱敏与公开范围

- **不含厂商代码/镜像**：没有 APK、dex、so、jar、固件、系统镜像或反编译全文；只有分析结论、类/方法/Binder 名称与公开证书信息。
- **不含私钥/凭据**：没有厂商或平台的签名私钥、没有 VehicleListener key、没有 Radio key、没有 token/密码。
- **不含真实车辆数据**：抓包文件（`capture/`、CAN 原始日志）未入库，只保留统计数字、帧位规律和已脱敏的结论；没有 VIN、车牌、位置、行程、联系人、账号、车机 IP/Wi-Fi/热点名称或设备序列号。
- **路径脱敏**：文档中的工具路径统一为占位/相对路径；`CLASS-INVENTORY.json` 中的 APK 来源已改写为通用 `apk-root/system/app/...` 形式，不含作者本机路径。
- **第三方公开名称**：`android@freescale.com`、Freescale 平台证书 SHA-256 指纹是 APK 中本就公开的证书主体/指纹；出现只为解释平台签名身份，不是个人或联系信息。
- **外部链接**：工具笔记里保留的 GitHub release / 镜像测速记录仅用于说明工具获取过程，不含账号凭据。

二次分发/引用请保留来源与 MIT 许可声明；请不要把自己设备的抓包、日志或 key 上传到 Issue/PR。

---

## 八、合法与安全使用

- 仅用于**自己的车辆**、学习与互操作研究；不要用于他人车辆、未授权访问或绕过安全控制。
- 本项目的读取方式以 root 只读日志文本和公开 getter 为主；不要执行或推广文档中仅作静态记录的**写车控、升级、诊断清除**路径。
- 不要修改 CPU governor/在线核、不要改 Launcher/系统分区、不要刷未知固件。需要安装自己应用时先备份原厂包并确认可回滚。
- **不要对目标车机运行 `dumpsys power` 或 `DisplayPowerController` dump 作为无副作用探针**：项目在 2026-12-29 取证时实测触发 `system_server` 空指针崩溃并导致 Android 框架重启（不是整机断电/内核重启），详见 [§3.5](#35-运行观测与探针边界2026-12-29) 与 [设备档案 §6](docs/DEVICE-PROFILE.md#6-开发者自身环境的已知边界避免误导)。普通只读车辆信息 App 不调用此接口。
- 发现文档有错误欢迎提出带脱敏证据的 Issue；涉及实车数据的附件请先去掉所有标识与位置。

---

## 九、与配套应用仓库的关系

- **[VehicleInfo-HSAE-Android44](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44)**：本仓库的结论被下游应用化——桌面卡片 + 手机/车机竖屏 App，实现 CAN 帧位解码、转向灯 2.5 s 保持、手刹两帧确认、死键规避、只读 getter/回调与 Binder 数据推送、离屏回归测试。
- 本仓库侧重**车机系统是什么、为什么这样、原始证据与未解问题**；应用仓库侧重**如何把已确认的信号做成只读显示软件**。两者分离，便于独立引用与审阅。

---

## 十、许可与致谢

- 文档与自写脚本采用 **MIT License**（见 [LICENSE](LICENSE)）。
- 文中提到的商标、厂商名、包名、Binder 接口名、SDK 类名归各自所有者，仅用于互操作说明；本项目与 HSAE/Infobank/现代等无隶属、赞助或授权关系。
- 感谢开源社区提供的 aapt/androguard 等公开分析工具。
