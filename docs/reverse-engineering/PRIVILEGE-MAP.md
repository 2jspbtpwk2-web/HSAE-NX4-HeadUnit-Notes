# 高权限应用与权限图

## 1. 统一签名

下列系统应用全部使用 **Freescale 平台/测试证书**：

```
EMAILADDRESS=android@freescale.com, CN=Android, OU=Android, O=Android,
L=Mountain View, ST=California, C=US
SHA-256: 7fbae817b7db24642d8959c347b561c003c6cfde2cb10f909c932f21a4d6d804
```

这不是普通第三方证书；Android 4.4 的 `sharedUserId=android.uid.system`/系统权限依赖它。
`TmsInterfaceTest` 例外：`CN=Android Debug`，UID 10018，不是系统权限应用。

## 2. 应用清单（来自 apps.csv）

| APK | 包名 | UID | 角色 | 关键点 |
|---|---|---:|---|---|
| AutoCore.apk | `com.hsae.core` | 1000 | D531 中间件 | Vehicle/TMS/诊断/音源/空调等 Binder 服务 |
| DuerOsAdapter.apk | `com.hsae.d531mc.duerosadapter` | 1000 | 语音适配 | 直接调车窗/天窗控制 |
| Launcher.apk | `com.hsae.d531mc.launcher` | 1000 | 桌面 | 地图卡/Authority/系统窗口 |
| Tools.apk | `com.hsae.d531mc.tools` | 1000 | 升级工具 | `ISoc.upgrade`、REBOOT |
| dadiagnose | `com.hsae.d531mc.dadiagnose` | 1000 | 系统诊断 | DTC/诊断、WRITE_SECURE_SETTINGS |
| TLU_singed | `infobank.com.tlsui` | 1000 | Blue Link/TMS UI | TMS/TLS 车联网 |
| ViewMonitor | `com.hsae.d531mc.vm` | 1000 | 倒车/环视 | 车身/摄像头 |
| globalcali | `tianshuang.globalcali` | 1000 | 全景标定 | Binder/车辆 |
| globalmain | `tianshuang.globalmain` | 1000 | 全景泊车 | 车辆/摄像头 |
| TmsInterfaceTest | `com.hsae.main` | 10018 | TMS 测试 | Debug 签名，权限低 |

## 3. 权限面（aapt 实测）

### AutoCore
`INJECT_EVENTS`、`WRITE_SETTINGS`、`MOUNT_UNMOUNT_FILESYSTEMS`、`RECORD_AUDIO`、`SYSTEM_ALERT_WINDOW`、`FORCE_STOP_PACKAGES`、`MODIFY_PHONE_STATE`、`CHANGE_CONFIGURATION`、`SET_TIME_ZONE`、`com.hsae.permission.systemsetting.provide` 等。

### DuerOsAdapter
`INSTALL_PACKAGES`、`GET_TASKS`、`RECORD_AUDIO`、`SYSTEM_ALERT_WINDOW`、`WRITE_EXTERNAL_STORAGE`。

### Launcher
`MANAGE_USB`、`INTERACT_ACROSS_USERS`、`STOP_APP_SWITCHES`、`REORDER_TASKS`、`SYSTEM_OVERLAY_WINDOW`、`com.hsae.permission.systemsetting.provide`。

### Tools
`REBOOT`、`ACCESS_CACHE_FILESYSTEM`、`WRITE_MEDIA_STORAGE`、`MOUNT_UNMOUNT_FILESYSTEMS`、`szlanyou.ota.permission.ACCESS_SZLANYOU_OTA`。

### dadiagnose
`WRITE_SECURE_SETTINGS`、`RECORD_AUDIO`、`CAMERA`、`MODIFY_AUDIO_SETTINGS`、`SYSTEM_ALERT_WINDOW`。

## 4. 结论

- 这些应用能控制车窗/升级/诊断，首先因为它们是 **UID1000 + 平台签名**；
- 普通 App 即使有 root 文件权限，也不能直接继承它们的 Binder 身份；
- 高级车辆数据还有一层 **VehicleListener 包名 key**，与 UID 无关；
- 不要用“把 APK 放进 /system/app”当成授权，签名/UID/Binder 权限链条不完整。
