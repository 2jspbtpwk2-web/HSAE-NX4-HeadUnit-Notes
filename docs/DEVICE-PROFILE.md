# 设备档案 · 2023 款途胜 L / HSAE NX4C

> 本文是**车机本身**的档案：车型年款、硬件软件基线、系统进程与身份、只读数据通道和已知环境坑。不记录某个应用版本的业务逻辑；配套应用见 [VehicleInfo-HSAE-Android44](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44)。2026-12-29 补充了目标固件上的可见性门运行观测与探针风险。

---

## 1. 车型与硬件软件基线

| 项 | 记录 | 证据/备注 |
|---|---|---|
| 车辆 | **2023 款北京现代途胜 L**（第五代途胜 L 长轴距版，国内车型） | 项目目标车型 |
| 车机厂商/型号 | HSAE（航盛）**NX4C**；软件型号 `nx4c_avnt_imx6q` | 系统属性/设备指纹报告 |
| 设备指纹前缀 | `Lenovo/nx4c_avnt_imx6q/nx4c_avnt_imx6q:4.4.3/…:user/release-keys` | 厂商字段沿用平台基线 |
| Android | **4.4.3 / API 19**（KitKat） | 系统属性 |
| 软件版本 | `NX4C_AVNT_V1.08.4` | 系统设置/属性 |
| 内核 | Linux 3.0.35，Android `gcc` 构建 | 仅记录公开版本串 |
| SoC | Freescale / NXP **i.MX6Q**，四核 Cortex-A9 架构 | 实车采样时 `dumpsys cpuinfo` 报告 CPU 在线 **0–1**、governor `performance`、最高 **996 MHz**；是否四核硬件但固件只开两核未深究 |
| RAM | 约 2 GB（`MemTotal ≈ 2,059,528 kB`，采样 Free≈478 MB，Cached≈545 MB，无 swap） | 2026-12-01 采样 |
| `/data` | 约 4 GB 可用（采样时 free≈4.0 GB） | 只读 `df` |
| 屏幕 | 960×1280，density 160（1 dp = 1 px） | `dumpsys display`/`wm size` 类输出 |
| 温度 | 2026-12-01 采样约 34.4 ℃（毫摄氏度 34432） | 只读 thermal 节点 |
| 存储 IO 调度 | `cfq`、`read_ahead_kb` 512 | 只读参数；本项目不写 `/sys` |
| root | 原厂固件可 `su`，`su -c id` → uid=0 | 实车验证 |
| 无线 ADB | 开发者选项可开；端口每次开机可能变化 | 不要用固定端口的 `adb tcpip` 假设 |

> **纪律**：只读车辆数据；不写 `/sys`、不改 governor、不拉在线核、不写系统分区、不改 Launcher、不替换原厂桌面。上表 CPU/温度/IO 仅记录观察状态，不是本项目写入的调优参数。

---

## 2. 系统应用与身份（静态分析摘要）

本车机系统层预装应用多数使用 `sharedUserId=android.uid.system`（UID 1000）和 Freescale 平台/测试证书（公钥 SHA-256 `7fbae817…d6d804`，主体 `CN=Android, O=Android, EMAILADDRESS=android@freescale.com`）。**这是 APK 中公开的证书信息，不是私钥。**

| 包 / APK | 角色 | 要点 |
|---|---|---|
| `com.hsae.core`（AutoCore） | 中间件核心，UID 1000 | 提供 IVehicle、ITms、IDiagnose、ISoc、IAudioSource、IAir 等 Binder；车辆数据/控制最终落到 CarController/IcanData→MCU/CAN |
| `com.hsae.d531mc.launcher`（Launcher） | 原厂桌面，UID 1000 | 管理桌面与窗口；地图卡片是其私有 WindowManager 槽位（`type=2002` SurfaceView），非 AppWidget |
| `com.hsae.d531mc.duerosadapter` | 语音适配，UID 1000 | 静态分析见直接下到车窗/天窗控制链 |
| `com.hsae.d531mc.tools` | 工具/升级，UID 1000 | `ISoc.upgrade`、REBOOT 等（仅记录，不建议调用） |
| `com.hsae.d531mc.dadiagnose` | 系统诊断，UID 1000 | DTC/诊断（仅记录） |
| `infobank.com.tlsui`（TLU_signed） | 车联网/TMS UI，UID 1000 | TMS/TLS |
| `com.hsae.d531mc.vm`（ViewMonitor） | 倒车/环视，UID 1000 | 摄像头/车身 |
| `tianshuang.globalcali` / `tianshuang.globalmain` | 全景标定/泊车，UID 1000 | 车辆/摄像头 |
| `com.hsae.main`（TmsInterfaceTest） | TMS 测试，UID 10018 | Debug 签名，权限较低；不属于平台签名应用 |
| `com.baidu.mapauto`（原厂地图，预装，非系统签名） | 地图卡片提供方之一 | 开发期识别为百度地图车机版；本身自签证书，不是平台签；本项目卡片沿用了这一包名做互操作 |
| `com.autonavi.amapauto` | 高德地图（平台签名/系统身份） | 开发期在自有车机已屏蔽；不属于本项目依赖 |

第三方普通应用获得的只是普通 UID；把 APK 放进 `/system/app` 并不能获得平台签名身份。`VehicleManager.registerVehicleCallback` 额外校验包名绑定 key，UID 1000 不会自动免检。详见 `reverse-engineering/SECURITY-BOUNDARIES.md` 与 `AUTH-AND-KEY.md`。

---

## 3. Launcher 桌面卡片机制（实测/静态分析）

- **不是 AppWidget**：启动器里没有 `AppWidget*`/`RemoteViews` 注册路径，地图卡片是 Launcher 内部私有槽位。
- **承载方式**：Launcher 通过 `WindowManager.addView` 创建 `type=2002`（`TYPE_SYSTEM_ALERT`）的窗口包着 SurfaceView，实测画布 **960×540、RGB_565、无 alpha**，由 CPU 软件 Canvas 绘制（不是硬件加速 View）。
- **渲染代理**：原厂 Launcher 用 `IRemoteRenderInterface`（`onSurfaceCreated/Changed/Destroyed/onTouchEvent/registerCallback` 等）把 Surface 交给被认可的地图卡包；反向 `IMapWidgetControl` 有 `startRendering`/`stopRendering`/`setSVMShowMap` 回调方向。
- **控制 extras**：服务启动 extras 中出现 `map_control`（-1/1）、`rever_control`（-1/1）；权限边沿涉及 `com.hsae.permission.simulate` 从 0→1。这是开发期在自有车机上观察/适配所得，不同固件可能改变。
- **行为特征**：Launcher 在前台桌面时地图卡可见；其他应用覆盖或 Launcher 判定隐藏时 `mapControl(false,true)` 会隐藏/停止渲染；`mbStartMapTimeOut` 有超时路径。
- **第三方 `RemoteRenderService` 可见性门观测（2026-12-29，单次受控场景）**：在目标固件、静止停车、只读车辆数据的带门控实验构建上，进入系统 Settings 后先后记录 `render.pause`、`surface.destroy`；卡片渲染心跳冻结，截屏只见 Settings，无卡片叠加。以显式 HOME category Intent 回桌面后观察到 Surface 重建、首帧、动态卡片与心跳恢复，PID 保持；第二轮从发起恢复到首帧约 **17.5 s**。这是应用实验侧的边界行为，不是系统对所有第三方卡片提供通用生命周期保证；物理 HOME 键、FPS/时延目标、其他覆盖应用/固件与真实行车未验证，详见 [应用仓实测证据](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44/blob/main/docs/COMPATIBILITY-AND-EVIDENCE.md)。
- **安全提示**：本项目开源应用只读车辆数据，但仍建议在做任何 Launcher/卡片实验前备份原厂地图包并准备回滚。公开仓库不含系统 APK、平台签名材料或改包脚本。

---

## 4. 只读数据通道总表

| 来源 | 身份需求 | 更新/节奏 | 可用信号（本车实测） | 注意 |
|---|---|---|---|---|
| `Vehicle` SDK public getter | 普通 App | 主动轮询约 50–1000 ms 可调 | 基础车速/挡位/车门/安全带/胎压等 | 本车 `getParkState()` 恒返回 0，**不能当手刹真值** |
| 无 key 状态回调 `VehicleStatusListener` | 普通 App | 事件/周期 | 车窗状态 `onCarWindowStatus` 等 | 需主动请求状态（如车窗 5 s 一次有效） |
| 带 key `VehicleListener` | 包名绑定 key（`parseKey`） | 事件 | RPM、总里程、故障、蓄电池等 | 需合法授权 key；仓库不含 |
| root 日志 `TLC`/`TLCJ` | `su` | 约 13 KB/s；关键帧 0.5 s 级打印 | ICU/EPB/TCU/EMS/空调等帧与文本键 | 最全只读通道；需尾窗或增量解析 |
| TMS Binder | 系统级/特定权限 | 原始回调 | rpm/odometer/TEMP_ENG 等格式串候选 | 静态分析为主 |
| `vcrmData` 文件 | root 读取 | 快照 | 原始二进制/字符串候选 | 格式未完全解码 |

**日志坑**：

1. **4.4.3 `logcat` 无 `-G` 选项**：不能像新版本那样在线调大环形缓冲；默认环约 64 KB，会被约 13 KB/s 的 `TLC/TLCJ` 日志几秒冲掉，事后 `logcat -d` 可能查不到旧事件。需要自建 root `logcat -s TLC:D TLCJ:D > 文件` 持久化并自行轮转（例如 8 MB）。
2. **文本键死键**：`TSigFL/FR/RL/RR`、`Hd_lt_low/high`、`Hd_rt_*`、`StopLampL/R`、`BiL/BiR`、`EPB_F_LAMP` 在本车恒为 0，必须按 CAN 帧字节解。
3. **日志节奏 ≠ 总线周期**：`ICU_07_200ms` 实测约 0.5 s 一行，个别时段最长间隔 1.51 s；不要把 50/200 ms 当应用刷新率，也不要凭单帧 0 就清状态。
4. **死键/文本键与帧同名但不同源**：解析时区分 `ID:... Len:8 : XX ..` 帧行与 `key:value` 行。

---

## 5. 原始 CAN 帧速查（详见 `can/CAN-SIGNAL-NOTES.md`）

```text
ICU_07_200ms  : 6A 50 00 D0 30 b4 b5 00 00
                b4 & 0x40 → 远光
                b5 & 0x01 → 近光    b5 & 0x04 → 左转    b5 & 0x10 → 右转（同置双闪）
ICU_03_200ms  : b6 & 0x04 → 刹车灯
TCU_01_10ms_1 : b4 0x10=P 0x15=D 0x16=N 0x17=R（日志 gear 文本 = b4-0x10）
EPB_01_50ms_1 : b3/b6 01/28=已拉起 00/24=已释放 00/38=释放过程 00/3C=夹紧过程
ICU_02_200ms  : b3 & 0x01 → 主驾车门（0x50→0x51 开）
EMS_02_10ms_1 : b4 & 0x01 → 刹车（与刹车灯同步）
```

车辆静止且点火（key-on）时，除胎压外转速、电压、水温、里程、挡位、方向盘角、转向灯、故障状态都有数据流——**收不到数据时不能以“车没动”解释**。

---

## 6. 开发者自身环境的已知边界（避免误导）

> **工具安全警告（目标固件实测，2026-12-29）**：**不要对目标车机运行 `dumpsys power` 或 `DisplayPowerController` dump 作为“无副作用”探针。** 本项目取证时对目标车机运行 `dumpsys power`／触发 `DisplayPowerController.dumpLocal:1270` 的空指针崩溃（`NullPointerException`），导致 `system_server` 与 Android 框架重启；**不是整机供电或内核重启**。普通只读车辆信息 App 不调用该接口；具体触发条件与根因【未知】，其他固件是否同样受影响未验证。排查亮灭、电源或渲染时不要重复这一试探；应用可见性证据应观察自身生命周期事件与心跳（被覆盖时心跳冻结是预期）。

- 文档里的实车观测来自开发期自有车辆的自愿测试；原始抓包、照片、日志、车机序列号等**不入库**。统计数据（如 1206 s、3447 帧、最大间隔 1.51 s）是脱敏后的聚合事实。
- CPU 采样（`scan-1201-124530.txt` 等）是历史环境的只读 `dumpsys` 内容；不同车况/温度/后台应用会有差异，**不是本车正常基线承诺**。
- `dumpsys cpuinfo` 中进程百分比以单核为 100%；总量口径受 `dumpsys` 原始输出归一化影响，引用时按原文，不据此推导。
- **2026-12-29 的 CPU 口径不同**：目标机上旧脚本依赖的 `dumpsys cpuinfo` 文本解析没有可用结果，因此当日不拿它作验收；改为固定卡片进程 PID 的 `/proc/<pid>/stat` `utime+stime` 差值（Android `USER_HZ=100`）除以宿主单调墙钟。在静止、只读、带可见性门实验构建的 19 个样本、180.073 s 中，心跳推进且 PID 无重启，单核等价平均 **15.9158%**（约 15.92%）、10 s 窗口峰值 **19.2942%**（约 19.29%），低于该次 40% 单核等价预算；双核容量归一约 7.96% 仅辅助，不用于声称更低占用。该短时有界读数不是历史旧版的降幅，不是车辆正常 CPU 基线，也不外推真实行车、长时稳定性、内存或 FPS；详见 [应用仓实测证据](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44/blob/main/docs/COMPATIBILITY-AND-EVIDENCE.md)。
- 部分包/窗口/权限行为（Launcher 卡片、Binder 绑定、回桌面）在静态分析与实车间有出入；实车优先，历史快照只作追溯。
- 任何涉及控制、升级、诊断清除的系统接口均不属于只读数据通道；本档案不提供其操作步骤。

---

## 7. 相关文档

- [`can/CAN-SIGNAL-NOTES.md`](can/CAN-SIGNAL-NOTES.md) —— 帧级解码、死键、未知
- [`reverse-engineering/SECURITY-BOUNDARIES.md`](reverse-engineering/SECURITY-BOUNDARIES.md) —— 普通 App / 系统 App / root
- [`reverse-engineering/ARCHITECTURE.md`](reverse-engineering/ARCHITECTURE.md) —— 分层与调用链
- 应用侧：[VehicleInfo-HSAE-Android44](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44) · [适配边界与实测证据](https://github.com/2jspbtpwk2-web/VehicleInfo-HSAE-Android44/blob/main/docs/COMPATIBILITY-AND-EVIDENCE.md)
