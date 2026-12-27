> **历史快照**：这是项目早期（2026-11-15）的资料，其中少量推断（例如只依赖文本键 `TSig*`/`Hd_lt*` 判断灯光、`getParkState` 手刹值）后来被实车与帧级分析修正；请以 [CAN-SIGNAL-NOTES.md](../CAN-SIGNAL-NOTES.md) 与 [signal-map-20261127.md](signal-map-20261127.md) 为准。

# 车况数据字典（现场核对版，2026-11-15）

> 目的：**先定义每个原始值的含义/单位/有效性，再决定 UI 显示什么**。
> 结论：当前 UI 有几处直接把原始 int/数组下标当显示值，必须改；在确认前，未验证字段一律显示 `--`，不显示原始数字。

---

## 1. 已能从原厂常量/代码确认

### 1.1 挡位 `getGearStatus()`（`Constant$GearStatus`）

| raw | 含义 | UI 应显示 |
|---:|---|---|
| 0 | P | P |
| 1 | L | L（或按设计不显示） |
| 2 | NO_2 | 不直接显示 |
| 3 | NO_3 | 不直接显示 |
| 4 | DS_MODE | DS |
| 5 | D | D |
| 6 | N | N |
| 7 | R | R |

当前错误：UI 用 `parkRaw==0` 判定 P、`gearRaw>0` 判定 D；R/N/DS 会被误判。**必须按上表映射。**

### 1.2 电子手刹 `getParkState()`（`Constant$ParkBrake`）

| raw | 含义 | UI 应显示 |
|---:|---|---|
| 0 | **EPB_FRC_ERR（手刹故障/无效）** | 故障/`--`，不能显示 0 |
| 1 | RELEASED（已释放） | 已释放 |
| 2 | CLAMPED（已夹紧） | 已拉起 |
| 3 | CLAMPING（夹紧中） | 夹紧中 |
| 4 | RELEASING（释放中） | 释放中 |
| 5 | DYNAMIC_BRAKING（动态制动） | 动态制动 |
| 6 | RELEASING_BY_SWITCH | 释放中 |
| 7 | CLAMPING_BY_SWITCH | 夹紧中 |

当前错误：UI 直接把 `parkRaw` 显示成 `手刹 0`，并用 0 判定 P。**0 是故障状态，不是 P。**

### 1.3 胎压 `getTpmsStatus()`（AutoCore `VehicleManager` 反编译）

- 底层 `mTpms` 是 **4 个轮胎 × 2 个值**。
- `getTpmsStatus()` 展平成 **8 个 int**：
  ```
  [轮0值, 轮0状态, 轮1值, 轮1状态, 轮2值, 轮2状态, 轮3值, 轮3状态]
  ```
- `onTpmsInfoResponse(value, which, state)` 写入 `mTpms[which][0]=value; mTpms[which][1]=state`。
- 当前 UI 把前 4 个当成“左前/右前/左后/右后压力”，**下标是错的**；应取 `0,2,4,6` 作为四个轮胎的 `value`，`1,3,5,7` 是状态。
- 当前车 `getTpmsStatus()` 全 0 → 无有效数据；不能显示 0kPa，应显示 `--`。
- `value` 的单位仍需真车传感器数据确认（当前全 0）；`state` 是状态码，不能当压力/温度显示。

### 1.4 安全带 `getSaftBelt()`

- AutoCore `mSafetyBelt` 长度 **2**：`[mainBelt, subBelt]`（主驾/副驾）。
- 当前 UI 用 `belts[idx]` 取 4 个位置；后两个不存在，会 `--`；并且 `>0=未系` 的极性还需实车确认（现场未做系/解对比）。
- 在极性确认前，不要显示“未系/已系”以外的新数字；保持聚合状态或 `--`。

### 1.5 车门/车窗

- 车门：`getDoorState()` 来自 `onDoorResponse(Z Z Z Z Z)`，**5 个布尔**；UI 只展示 4 个，需确认第 5 个是尾门/引擎盖；`true=open` 的方向需实车确认。
- 车窗：`getWindowState/getWindowStatus/...` 候选，长度未确认；`true=开/未升起` 是当前代码假设。
- 在顺序/方向确认前，不要新增原始数字；状态显示保留但标注待验证。

### 1.6 转向灯 `getTurnLight()`

- 当前代码假设：0=关、1=左、2=右、3=双闪。
- 该映射需结合 `onCarTurnSignal(Z Z)` / `ReverseConst$TurnLightState` 实车确认；未确认前仍显示“开/关”聚合，不显示原始 1/2/3。

---

## 2. 当前无数据/未验证

| 字段 | 现场值/状态 | 结论 |
|---|---|---|
| `rpm()` | `--` | 3 参 `VehicleListener` 注册返回 false；无回调；`rpm` 原始值含义/单位未验证 |
| `battery()` | `--` | `onBatteryPowerResponse` 无回调；raw 单位（mV/0.1V/V）未验证 |
| `mileage()` | `--` | `onTotalMileageResponse` 无回调；raw 单位未验证 |
| `fault()` / DTC | 无 | 无 Diagnose/DTC 数据；故障数量语义未验证 |
| ABS/EPS/VCD | `--` | 回调无数据；0/1/其它含义未验证 |
| 水温 | 不显示 | HSAE SDK 无接口；CAN `TEMP_ENG` 需 root/逆向 |
| 电压 | `--` | 不能把 raw 直接按 V 显示；等单位确认 |

---

## 3. 当前 UI 里的“原始数据”清单（需要改）

| UI 位置 | 当前显示 | 问题 |
|---|---|---|
| 车辆页/8 宫格“手刹” | `0` / 原始 `parkRaw` | 0 是 EPB 故障，不是手刹状态 |
| P/R/N/D | 用 `parkRaw==0`/`gearRaw>0` 推导 | 挡位常量是 0/1/2/3/4/5/6/7，会误判 |
| 仪表盘“转速” | `--`（无数据） | 有回调后也不应直接显示 raw，需确认单位 |
| 仪表盘电压行 | `--`（无数据） | raw 不能直接当 V |
| 行程页总里程 | `--`（无数据） | raw 单位需确认 |
| 车辆页胎压 | `--`（全 0 跳过） | 下标顺序错误；不能把 value/state 混成四轮 |
| 车外温度/空调 | `0 °C` | 可能 0 是无效值；不能把 0 当真实温度 |
| 安全带 | 聚合“已系/未系” | 数组长度 2，极性未确认 |
| 故障弹窗 | `N 项` | `fault()` 语义未确认；无数据时不应显示 |
| 车门/车窗 | 状态文字 | 布尔顺序/方向未确认 |

---

## 4. 下一版修改原则（不现场改）

1. 新增 `SignalSemantics`/`VehicleSignals` 层：raw → 语义/单位/有效性，UI 只读语义值。
2. 统一无效值：`-1`/`0`/空数组/越界 = `--`；禁止原始数字直接进 UI。
3. 挡位：按 `GearStatus` 常量（P=0,R=7,N=6,D=5,L=1,DS=4）。
4. 手刹：按 `ParkBrake` 常量显示“已释放/已拉起/夹紧中/释放中/故障”，0 显示故障/`--`。
5. 胎压：按 `[value,state]` ×4 读取，压力取 `0,2,4,6`；单位/阈值确认后再显示。
6. 安全带：按 `[main,sub]` 长度 2；先实测 0/1 极性。
7. 温度/电压/里程/转速：无单位标定就显示 `--`，不猜。
8. 故障/ABS/EPS：无 DTC 语义前不显示数字/不弹窗。
9. 所有字段在 UI 上必须带单位或状态词，不能是裸 int。

---

## 5. 证据

- 反编译：`AutoCore.apk` 的 `Constant$GearStatus`、`Constant$ParkBrake`、`VehicleManager.getTpmsStatus/onTpmsInfoResponse/getSaftBelt`。
- 现场：`vehicle-probe.txt`（TPMS 8×0）、`app-v085.log`（`register VehicleListener=false`）、`vi085.png`、`app-05-drive.png`（手刹 0/挡位 P）。
- 包：`CarSession-20261115-Findings.zip`。
