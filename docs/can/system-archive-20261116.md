# HSAE NX4C 车机系统档案（速查版）

> **历史快照：2026-11-16 的现场速查初版。** 部分结论后来已被实车验证推翻或补充（例如电子手刹/转向灯最终从 CAN 帧字节解出，带 key 回调也不是唯一高级数据通道）。完整、修订后的结论见 [CAN-SIGNAL-NOTES.md](CAN-SIGNAL-NOTES.md) 与本仓库 README。证据级别：【已验证】【静态分析】【推断】【未知】

## 1. 身份

| 项 | 值 |
|---|---|
| 型号 | `nx4c_avnt_imx6q`（i.MX6Q） |
| 系统 | `NX4C_AVNT_V1.08.4` / Android 4.4.3 / API19 |
| 屏幕 | 960×1280，density 160（1dp=1px） |
| 卡片画布 | 960×540，RGB_565，**无 alpha** |
| root | `su -c id` → uid=0，无提示 |
| adb | 无线，端口每次开机可能变 |

## 2. 分层

```
Launcher   com.hsae.d531mc.launcher   桌面/卡片宿主/窗口权限
AutoCore   com.hsae.core              Binder 中间件 + JNI
TMS 域     infobank.com.tmslogic       CAN 业务
           infobank.com.tlscan         CAN 解析（libinfobank_can_lib.so）
           infobank.com.tlsui          BlueLink 界面
本项目相关  com.baidu.mapauto（卡片=采集）/ local.airuize.vehicleinfo（App=消费）
```

ServiceManager 里三个服务【已验证】：

```
22 com.hsae.auto.IBINDER_BLUE_LINK_MANAGER : ITls2HSAEService
24 com.hsae.auto.IBINDER_TMS_MANAGER       : com.hsae.core.tms.TmsVehicleInfoAidl
52 com.hsae.auto.IBINDER_VEHICLE           : IVehicle
```

## 3. 鉴权 parseKey

`Base64 → XOR 0x77 → 伪 JSON`；**只校验包名**，日期检查因 `Time` 未 `setToNow` 恒为 1970。
`data1/data2` 是权限位掩码，`-1` 全开（转速靠 bit11/0x800）。任何包名都能伪造通过【已验证】。

## 4. 四条数据通道

| # | 通道 | 状态 |
|---|---|---|
| 1 | **CAN 解析日志**（logcat `TLC`/`TLCJ`） | 最全，主力。需 root 打开开关 |
| 2 | MCU 状态回调（`Vehicle$VehicleStatusListener`） | 活着，但要 `req*` 逼一下才回 |
| 3 | 带 key 高级回调（`VehicleListener`） | **死的**，dex 里无 Java 调用方 |
| 4 | 车速/方向角专用回调 | 接口在 `com.hsae.autosdk.vehicle.` 下（顶级类，非嵌套） |

打开 CAN 日志：

```sql
-- CanDiagCond.db → CanLocalDb
INSERT OR REPLACE INTO CanLocalDb(key,value) VALUES('DEBUG_LOG_SETING_VALUE','7');
-- 然后重启 infobank.com.tlscan
```

普通 App 读不到 logcat → 用 root 重定向到 `/sdcard/VehicleInfo/can-raw.log`，App 读文件。**必须轮转（已设 8MB）。**

## 5. CAN 信号（117 条格式串核对结果）

**有**：RPM、TEMP_ENG、EngOilTemp、L_MIL、VB、PUC_STAT、TQI_ACOR、SWI_IGK、isgState、FCO(ul)、FCO_sum(ml)、odometer、Speed、DTE、fci、fcu、RefDet、LowfuelWarn、StopLampL/R、TSigFL/FR/RL/RR、BiL/BiR、Hd_lt_low/rt_low/lt_high/rt_high、Afs、harzard、DrvSeatBeltSw、AstSeatBeltSw、WasherFluidSw、CF_SWL_Ind、NumOfFlt、ACU_ActvFltSta、ACU_MIL、TCS_Lamp、DBC_WrngLmpSta、EPB_F_LAMP、MDPS lamp、FCA_WrngLvlSta、DrC、DrF、defrost、FrontBlw、tempUnit、gear state、seatDr、seatPa、TEMP_AT

**库里定义但此车无输出**：ABS_W_LAMP、EBD_W_LAMP、ESS_STAT、CF_Mdps_WLmp、CF_LKA_SysState、SCCFailInfo、HazardSw、ACU_CrshActvSta、CF_Acu_CshAct、CF_Clu_FuelDispLvl、BAT_SOC、CF_Ems_OilChg、aclActcnt、vanz、IGNTime、POS_xx、SCR_SYS_ERROR_WARN

**拿不到**：方向盘角（SAS 帧只解不暴露，回调待验证）、手刹（EPB 帧同）、四轮胎压（帧里 FF，需行驶）、保养提醒

**原始帧不能硬解**：byte0~2 是滚动计数器+CRC（每帧都变），载荷在 byte3~7；无 DBC 别硬解。

## 6. 卡片上桌面（缺一不可）

1. `startService` 起 `LauncherService`
2. 广播 `com.hsae.permission.simulate` 0 → 1
3. `map_control` 先 `-1` 再 `1`（有去重）
4. 桌面必须前台

卡片走 `IRemoteRenderInterface`（1 surfaceCreated / 2 surfaceChanged / 3 surfaceDestroyed / 4 onTouchEvent / 5 isTagValid / 6 getNavitState / 7 registerCallback / 8 unRegisterCallback）。
**Launcher 只转发 ACTION_DOWN。** 包名必须 `com.baidu.mapauto`、服务 `.card.CardService`。

## 7. 坑位（改代码前必看）

1. RGB_565 无 alpha → 半透明色要预混
2. **Bundle 键名+类型两端必须一致**，否则 ClassCastException 打死刷新线程且不报错（界面冻住）
3. 抓日志正则要处理：`Speed: 0.00`（冒号后空格）、`FCO(ul)`（括号）、`MDPS lamp`/`gear state`（空格）
4. 量纲：VB 是浮点伏特、odometer 是 km 浮点、RPM 整数
5. 日志会无限增长（约 0.5MB/min），必须轮转
6. 看门狗不能放 CardService（会被销毁），要放 DataHub
7. `getParkState` 恒 0，不能当手刹用

## 8. 构建

JDK11 + build-tools android-14 + `android-4.3.1\android.jar`，见 `build.ps1`。
**没有模拟器**，界面必须上车验证。签名统一，可覆盖升级。

## 9. 位置

```
（自备）jadx / dexdump / androguard：APK 反编译、dex 清单
```

## 10. 一句话

**三条真通道：CAN 日志（全）、MCU 回调（基础）、TMS AIDL（原始帧）；带 key 高级回调是死的。只剩方向盘角、手刹、四轮胎压没拿到，其中方向角只差实车验证。**
