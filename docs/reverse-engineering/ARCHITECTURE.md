# 系统架构与核心调用链

## 1. 分层

```
第三方/预装 App
  ├─ 普通 App：直接调用 HSAE SDK 的 public getter
  ├─ 预装 UID1000/平台签名 App：调用 Binder 写接口/系统权限
  └─ 语音/Launcher/Tools
        │
        ▼
com.hsae.autosdk（客户端代理）
  Vehicle / Air / Diagnose / Tms / Soc / Authority / Source ...
        │ Binder
        ▼
com.hsae.core (AutoCore, UID1000)
  VehicleStub / VehicleManager / TmsVehicleInfoManager / DiagnoseManager /
  SourceManager / CarController / IcanData
        │ UART/CAN/SPI
        ▼
MCU / 车身 / CAN / 摄像头 / 音频
```

## 2. AutoCore 服务层

从 `CLASS-INVENTORY.json`：AutoCore 398 个相关类、40 个 `com.hsae.auto.IBINDER_*` 服务名。

关键 Binder：
```
com.hsae.auto.IBINDER_VEHICLE
com.hsae.auto.IBINDER_TMS_MANAGER
com.hsae.auto.IBINDER_DIAGNOSE
com.hsae.auto.IBINDER_AUDIO_SOURCE
com.hsae.auto.IBINDER_SOURCE
com.hsae.auto.IBINDER_AIR
com.hsae.auto.IBINDER_REVERSE
com.hsae.auto.IBINDER_SOC
com.hsae.auto.IBINDER_NAVIGATION
com.hsae.auto.IBINDER_SETTINGS
...
```

- `VehicleStub`：`IVehicle` Binder 实现，转 `VehicleManager`；
- `VehicleManager`：车辆状态、回调、TPMS、门窗、车速、挡位、手刹；
- `CarController`/`IcanData`/`TmsController`：落到 MCU/CAN；
- `SourceManager`：音源/焦点；
- `AuthorityManager`：媒体/地图/天气等 App 权限，不是车辆数据 key。

## 3. 车辆数据链

```
App -> Vehicle.getSpeed()/getGearStatus()/getTpmsStatus()
   -> IVehicle.Stub -> VehicleStub -> VehicleManager
   -> IcanData/CarController -> MCU/CAN
```

- 简单 getter 无 key；
- 高级回调：
```
App -> Vehicle.registerListener(VehicleListener, Context, key)
  -> IVehicle.registerVehicleCallback(callback, packageName, key)
  -> VehicleManager.registerVehicleCallback
  -> parseKey(key, packageName)
```
- `registerVehicleStatusCallback`（无 key）只接基础接口；
- `registerVehivleRemoteListener` 也走 `registerVehicleStatusCallback`，没有 parseKey 路径（待实车）。

## 4. 车窗/控制链

```
DuerOsAdapter / AutoTurnnelController
  -> Vehicle.driverWindowControl(int)
  -> IVehicle -> VehicleStub -> VehicleManager
  -> CarController.driverWindowControl(byte)
  -> MCU
```

- 没有看到 listener key 校验；
- 门槛是预装 UID1000/平台签名/Binder 权限；
- 这是写车控，不属于只读 App。

## 5. 诊断/升级/TMS

- dadiagnose（UID1000）→ `DiagnoseManager`/`IDiagnose` → DTC/模块；
- Tools（UID1000）→ `ISoc.upgrade()` → `SocManager` → MCU/SoC；
- TLU/TMS → `TmsVehicleInfoAidl`/`TmsVehicleInfoCallBack` → 原始 byte/string。

## 6. Launcher 地图卡

- `HomeScreenView$SurfaceState` 检查 `MAP_ACTIVITY_CONTROL`；
- 该字段编译值 false；
- 不执行 `bindMapService`；
- 所以第三方 `RemoteRenderService` 卡不会被绑定。
