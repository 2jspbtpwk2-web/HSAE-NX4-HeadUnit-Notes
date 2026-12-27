# 高权限应用逐项拆解

## AutoCore（`com.hsae.core`，UID1000）

- 角色：D531 中间件/车辆服务端；
- 关键类：
  - `VehicleStub`：`IVehicle` Binder；
  - `VehicleManager`：状态、回调、parseKey；
  - `TmsVehicleInfoManager`/`TmsServiceServer`：TMS 原始数据；
  - `CarController`/`IcanData`：MCU/CAN；
  - `DiagnoseManager`：诊断；
  - `SourceManager`：音源；
- 关键结论：
  - 高级回调有包名 key；
  - `getStatus(int)` 只 3 个分支；
  - `registerVehivleRemoteListener` 走无 key 的 status callback；
  - 车窗控制直接落到 `CarController`。

## DuerOsAdapter（`com.hsae.d531mc.duerosadapter`，UID1000）

- 角色：DuerOS 语音场景适配；
- `AutoTurnnelController`/`IntelligentModeListener`：
  - 直接 `driverWindowControl`/`astWindowControl`；
  - 场景：透气、困了、抽烟；
- 没有 listener key 校验；靠 UID1000/平台签名；
- 不是数据读取 App，是控制适配器。

## Launcher（`com.hsae.d531mc.launcher`，UID1000）

- 角色：桌面/卡片/Authority；
- `HomeScreenView$SurfaceState` 检查 `MAP_ACTIVITY_CONTROL`；
- 编译值 false，不 `bindMapService`；
- 有 `SYSTEM_OVERLAY_WINDOW`/`MANAGE_USB` 等系统权限；
- 第三方地图卡失败在 Launcher 分支，不是卡 APK。

## Tools（`com.hsae.d531mc.tools`，UID1000）

- 角色：升级/恢复；
- `ISoc.upgrade` → `SocManager` → MCU/SoC；
- 有 `REBOOT`/`ACCESS_CACHE_FILESYSTEM`；
- 升级包是自定义容器，高风险；与只读数据无关。

## dadiagnose（`com.hsae.d531mc.dadiagnose`，UID1000）

- 角色：诊断/DTC；
- `MiddlewareManager` 注册车辆诊断回调；
- `UDS`/DTC 数据需要权限和格式；
- 有 `WRITE_SECURE_SETTINGS` 等。

## TLU（`infobank.com.tlsui`，UID1000）

- 角色：Blue Link/TMS UI；
- 依赖 `infobank.com.tmslogic`/TMS；
- 与 TMS 原始接口相关，但不是车辆 CAN 解码器。

## ViewMonitor / globalcali / globalmain（UID1000）

- 倒车/环视/全景标定；
- 车辆状态/摄像头/显示；
- 不属于数据授权主路径。

## TmsInterfaceTest（`com.hsae.main`，UID10018，Debug 签名）

- 角色：TMS 接口测试；
- 权限低，Debug 签名；
- 可用于观察 TMS 接口行为（如果服务允许），但不代表系统权限。
