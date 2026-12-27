> **历史快照**：这是项目早期（2026-11-16）的资料，其中少量推断（例如只依赖文本键 `TSig*`/`Hd_lt*` 判断灯光、`getParkState` 手刹值）后来被实车与帧级分析修正；请以 [CAN-SIGNAL-NOTES.md](../CAN-SIGNAL-NOTES.md) 与 [signal-map-20261127.md](signal-map-20261127.md) 为准。

# 信号对照表 — 两个软件与数据一一对应

> 2026-11-16 22:50 更新。逐条核对：日志字段 → 卡片解析 → 卡片显示 → Bundle → App 显示。
> 依据：`libinfobank_can_lib.so` 的 117 条格式串 + 18728 行实抓日志 + 两边源码。

---

## 一、核心五项（实机验证过的）

| 信号 | 日志字段 | 卡片解析 | 卡片显示 | Bundle 键/类型 | App 显示 |
|---|---|---|---|---|---|
| 车速 | `speed:` / `Speed:` | `Snapshot.speed` | 车速大数字 | `speed` / int | 驾驶页中央 |
| 转速 | `RPM:` | `Snapshot.rpm` | 转速格 715 | `rpm` / **int** | 驾驶页转速表 |
| 电压 | `VB:` | `voltageRaw`（mV） | 电压格 14.2 V | `voltage` / **double V** | 驾驶页电压行 + 环境区 |
| 水温 | `TEMP_ENG` | `coolantC` | 水温格 99 °C | `coolant` / double | 环境区·水温 |
| 里程 | `odometer:` | `odoKm`（km） | 里程格 34682 | `odoKm` / **int** | 里程区·总里程 |

## 二、第二批（日志有，已接但未上机验证）

| 信号 | 日志字段 | 卡片 Bundle | 卡片显示 | App 显示 |
|---|---|---|---|---|
| 续航 | `DTE:` | `range` | 续航格 | 能耗·原厂估算续航 + 低油续航 |
| 转向灯 | `TSigFL/FR/RL/RR` | `turn` | 车辆状态·转向 | 灯光·左/右转向 |
| 安全带 | `CF_Gway_DrvSeatBeltSw` / `AstSeatBeltSw` | `belt` | 车辆状态·安全带 | 安全·主/副驾 |
| 大灯 | `Hd_lt_low/rt_low/lt_high/rt_high` | `headLamp` | 关键数据·大灯 | 灯光·大灯 |
| 刹车灯 | `StopLampL/R` | `stopLamp` | — | 灯光·刹车灯 |
| 转向辅助 | `BiL/BiR` | `assistLamp` | — | 灯光·辅助灯 |
| 故障灯 | `L_MIL`/`TCS_Lamp`/`MDPS lamp`/`ACU_MIL`/`NumOfFlt` | `faultMask` | 车辆状态·故障 | 故障·ABS-TCS / EPS-VDC |
| 气囊 | `CF_SWL_Ind` / `ACU_ActvFltSta` | `airbagFault` | 关键数据·气囊 | 故障·气囊 |
| 前碰撞 | `FCA_WrngLvlSta` | `fca` | — | 故障·前碰撞预警 |
| 机油温度 | `EngOilTemp` | `oilTemp` | 关键数据·机油温度 | 环境·机油温度 |
| 瞬时油耗 | `fci` | `fuelInstant` | 关键数据·瞬时油耗 | 能耗·瞬时油耗 |
| 平均油耗 | `FCO(ul)`→`FCO_UL` | `fuelTotal` | 关键数据·平均油耗 | 能耗·平均油耗 |
| 怠速启停 | `isgState` | `isg` | 关键数据·怠速启停 | 环境·怠速启停 |
| 车外温度 | `TEMP_AT` | `ambient` | — | 环境·车外温度 |
| 座椅占用 | `seatDr` / `seatPa` | `seatDrv`/`seatPass` | — | 全量信号页 |
| 空调 | `DrC`/`DrF`/`defrost`/`FrontBlw` | `can_keys` | — | 空调区 4 格 |
| 洗涤液 | `CF_Gway_WasherFluidSw` | `washer` | — | 全量信号页 |
| 挡位（CAN） | `gear state:`→`GEAR_STATE` | — | 挡位仍用 SDK getter | 全量信号页 |
| 电子手刹灯 | `EPB_F_LAMP` | — | — | 全量信号页 |
| 双闪 | `harzard` | — | — | 全量信号页 |

## 三、全量信号表

日志里能抓到的**全部** `名字:值`（实测 104 个键）通过 `can_keys` / `can_vals`
推给 App，车辆页有「全量信号（N 项）」一屏可查，`app-diag.json` 里也有 `canSignals`。

## 四、拿不到的（4 项）

| 信号 | 排查结论 |
|---|---|
| 方向盘角 | `SAS_01_10ms_1` 帧存在，库里有 `SAS11_A` 但无格式串；SDK 专用回调已修，等上车验证 |
| 手刹状态 | `getParkState` 恒 0；`EPB_F_LAMP` 是故障灯不是状态；`EPB11_A` 只解不暴露 |
| 四轮胎压数值 | 帧里 `FF FF FF FF`，需行驶才回传 |
| 保养提醒 | `CF_Ems_OilChg` 日志 0 命中 |

---

## 五、本轮修掉的 6 类错误

| # | 问题 | 后果 | 修法 |
|---|---|---|---|
| 1 | 卡片 `putFloat("rpm")` / `putLong("odo")` / `putInt("voltage")`，App 分别按 `getInt`/`getInt("odoKm")`/`getDouble` 读 | **Bundle 类型/键名不匹配 → ClassCastException，App 刷新线程可能直接死** | 统一契约：rpm/odoKm 用 int，voltage 用 double(V) |
| 2 | 通用正则要求冒号后紧跟数字 | `Speed: 0.00` 抓不到（车速备用源丢失） | 改成 `:\s*` |
| 3 | 名字含括号的抓不到 | `FCO(ul)` 抓不到 → **平均油耗永远 `--`** | 单独加 `P_FCO_UL`，存成 `FCO_UL` |
| 4 | 名字含空格的抓不到 | `MDPS lamp` → **EPS 故障位永远不置位**；`gear state` 丢失 | 单独加 `P_MDPS` / `P_GEAR`，存成 `MDPS_LAMP` / `GEAR_STATE` |
| 5 | App 驾驶页电压写死 `String val = UNKNOWN` | 电压永远 `--` | 接 `can.voltage` |
| 6 | App 总里程/本次行程/平均油耗/瞬时油耗/低油续航全是硬编码占位 | 5 个格子永远空 | 接 `can.odoKm` / 里程差 / `fuelTotal` / `fuelInstant` / `DTE` |

## 六、验证方式

1. **键名+类型**：脚本比对 `DataHub.put*` 与 `DataClient.get*` → 全部对得上，类型全部一致
2. **解析覆盖**：脚本复刻 Java 正则跑 18728 行日志 → 104 个键，代码需要的全部命中
3. **显示层**：源码逐条比对，无残留硬编码占位（保养提醒除外，无数据）
