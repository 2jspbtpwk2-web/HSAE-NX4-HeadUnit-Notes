# TMS / 诊断 / 升级链路

## 1. TMS

相关类：

```
com.hsae.core.tms.TmsVehicleInfoManager
com.hsae.core.tms.TmsVehicleInfoAidl
com.hsae.core.tms.TmsVehicleInfoCallBack
com.hsae.core.tms.TmsServiceServer
com.hsae.core.uart.TmsController
com.hsae.core.uart.TmsDispatcher
```

Binder：

```
com.hsae.auto.IBINDER_TMS_MANAGER
```

接口：

```java
TmsVehicleInfoAidl.registerCallback(TmsVehicleInfoCallBack)
TmsVehicleInfoAidl.sendOrderByByte(byte[])
TmsVehicleInfoAidl.sendOrderByString(String[])
TmsVehicleInfoCallBack.callBackByteData(byte[])
TmsVehicleInfoCallBack.callBackStringData(String[])
```

特点：

- 原始字节/字符串，不是结构化车辆字段；
- `libinfobank_can_lib.so` 里可见 `rpm:%d`、`odometer:%.1f`、`TEMP_ENG:%f`；
- 需要协议/格式逆向；
- TMS 测试 APK `com.hsae.main` 是 Debug 签名、UID10018，可作测试入口但权限低。

## 2. 诊断/DTC

相关：

```
com.hsae.autosdk.diagnose.Diagnose
DiagnoseListener.gotMCUDTCStatus(String, byte[])
DiagnoseManager
com.hsae.auto.IBINDER_DIAGNOSE
```

- dadiagnose APK UID1000，有 `WRITE_SECURE_SETTINGS` 等；
- 普通 App 可能可以注册部分诊断回调，但需要确认权限和 payload 格式；
- DTC byte[] 语义未标定，不能直接当故障数。

## 3. 升级

```
Tools.apk (UID1000)
  -> ISoc.upgrade()
  -> AutoCore SocManager
  -> MCU/SoC
```

- 需要 `REBOOT`、`ACCESS_CACHE_FILESYSTEM` 等平台权限；
- 升级包是自定义签名容器，不是普通 zip；
- 不应在没有原厂回滚包/恢复路径时操作；
- 与只读数据无关。

## 4. 结论

- TMS 是潜在的低层数据入口，但协议不公开；
- 诊断接口可拿 DTC，但需要权限/格式；
- 升级链路高风险，不纳入当前数据方案。
