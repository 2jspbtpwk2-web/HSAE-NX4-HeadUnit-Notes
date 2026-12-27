# 车窗控制：高权限应用的真实实现

## 1. 调用点

`DuerOsAdapter`：

- `com.hsae.d531mc.duerosadapter.function.system.AutoTurnnelController`
- `...function.scenario.IntelligentModeListener`

反编译可见直接调用：

```java
Vehicle.getInstance().driverWindowControl(int);
Vehicle.getInstance().astWindowControl(int);
```

场景包括：

- “想透气 / 困了 / 抽烟”等语音场景；
- 需要同时控制天窗/车窗。

## 2. 下层

```
Vehicle.driverWindowControl(int)
  -> IVehicle -> VehicleStub
  -> VehicleManager.driverWindowControl(int)
  -> CarController.driverWindowControl(byte)
  -> MCU / 车身
```

`astWindowControl` 同理（副驾/其他车窗）。

## 3. 权限门槛

- 这些调用没有走 `parseKey`；
- DuerOsAdapter 是 **预装 UID1000、平台签名**；
- 真正的门槛是 Android 系统身份/Binder 权限，不是 listener key；
- Tools/Launcher/dadiagnose 等同样 UID1000，但职责不同。

## 4. 结论

- 车窗控制代码本身不复杂，就是直接写接口；
- 普通 App 即使能看到方法，也没有系统身份/权限；
- 车辆信息 App 是只读，不应加入车窗控制；
- 如果未来做控制，必须单独授权、单独风险评估、独立 App。
