# 安全边界：普通 App / 系统 App / root

## 1. 三个不同身份

| 身份 | 典型 | 能做什么 | 不能做什么 |
|---|---|---|---|
| 普通 App | `local.airuize.vehicleinfo` UID 10025 | public getter、基础 StatusListener、读外部存储 | 高级 VehicleListener（无 key）、系统 Binder、写车控 |
| 系统 App | UID1000 + 平台签名 | Binder 写接口、部分系统权限 | 仍不能绕过 `parseKey` 拿高级数据 |
| root shell | adb `su` | 读系统文件、vcrmData、CAN 库、日志 | 不等于 App 进程有系统签名/UID |

## 2. 平台签名

系统应用签名：

```
CN=Android, O=Android, EMAILADDRESS=android@freescale.com
SHA-256: 7fbae817b7db24642d8959c347b561c003c6cfde2cb10f909c932f21a4d6d804
```

这是 APK 的**公钥证书**，不是私钥。  
没有平台私钥，不能把普通 APK 变成同一平台签名应用；改 `sharedUserId`/复制到 `/system/app` 也不能替代签名。

## 3. Binder 权限

- AutoCore 的 `IVehicle`/`IDiagnose`/`ISoc` 等服务注册在 `ServiceManager`；
- 调用方是否能使用，取决于 Android 权限/UID/签名，以及方法内部检查；
- `VehicleManager.registerVehicleCallback` 额外检查包名 key；
- 看到 Binder 名字不等于普通 App 能调用。

## 4. 数据边界

### 普通 App 可以

- `getSpeed/getGearStatus/getTpmsStatus/getDistanceToEmpty` 等 public getter；
- `registerListener(VehicleStatusListener)` 基础回调；
- `registerExtensionListener`（无 key，部分状态）；
- 读 `/sdcard/VehicleInfo/*`。

### 普通 App 不能

- `registerListener(VehicleListener, key)`：key 必须绑定本包；
- 系统 Binder 写接口（车窗/升级/诊断清除）；
- 直接读 `/data/data/...`；
- 继承 UID1000。

### root shell 可以

- 读 `vcrmData`、系统 APK、CAN 库、logcat；
- 抓原始 CAN/TMS 数据；
- 但仍是**高权限兜底**，需要 root 常驻脚本/格式解析。

## 5. 不建议

- 改 AutoCore/系统服务绕过 `parseKey`；
- 伪造/复用 Radio key；
- 改包名重编码 key；
- 没有恢复方案时刷系统/改 Launcher；
- 把车辆控制混进只读 App。
