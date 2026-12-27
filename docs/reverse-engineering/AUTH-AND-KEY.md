# 授权模型：VehicleListener key / AuthorityManager

## 1. VehicleListener 授权（关键）

```
Vehicle.registerListener(VehicleListener, Context, key)
  -> IVehicle.registerVehicleCallback(callback, packageName, key)
  -> VehicleManager.registerVehicleCallback(...)
  -> parseKey(key, packageName)
```

`VehicleManager.registerVehicleCallback` 反编译逻辑：

- callback/package/key 非空；
- `parseKey` 返回 null → false；
- 否则 `int[2]` 权限掩码写入 `hashMapIF0_15` / `hashMapIF16_31`，并注册 callback。

### parseKey

- `Base64.decode(key)`；
- `xorOperation(..., false)`，XOR 掩码 = **119 (0x77)**；
- JSON：
  ```json
  {"packagename":"...","year":"...","month":"...","day":"...","data1":"...","data2":"..."}
  ```
- 校验包名/日期/权限；
- 返回 int[2] 或 null。

### 实测 key

`Radio.apk` 中找到完整 key，解码后：

```
packagename = com.hsae.d531mc.radio
year = 2037, month = 12, day = 31
data1 = 0, data2 = 0
```

- 是完整 key，但绑定 Radio；
- 对 `local.airuize.vehicleinfo` 会因包名不匹配失败；
- 完整 key 在项目 `06_AUTH/PRIVATE`，不放进公开报告；
- **不要伪造/改包名**：属于绕过授权。

## 2. 为什么 UID1000/系统应用不自动通过

`registerVehicleCallback` 的代码没有“UID=1000 跳过 parseKey”的分支。
所以：

- 系统签名/UID1000 只是 Android 权限；
- 高级车辆回调仍然要包名 key；
- 装成系统应用不等于拿到 key。

## 3. AuthorityManager 管什么

`AuthorityConst` 只有：

```
BAIDU_MAP / BAIDU_MAP_SILENT
BAIDU_VR / BAIDU_VR_SILENT
QQ / QQ_SILENT
TINGBAN / TINGBAN_SILENT
TUAN_YOU / TUAN_YOU_SILENT
USM / USM_SILENT
WEATHER / WEATHER_SILENT
```

`AuthorityManager` 提供 `checkAuthority(int)`、`setAuthority(int[],int[])`、`registerListener`；它是 **媒体/地图/天气类 App 权限**，没有 Vehicle 数据 key 这一类。

## 4. 无 key 路径（待验证）

- `Vehicle.registerVehivleRemoteListener(IVehicleCallback)`：
  - 走 `registerVehicleStatusCallback`；
  - 没有 parseKey/key 检查；
  - 需要真正 Binder 回调；`RemoteListenerProbe.jar` 已准备；
  - 不等同于官方授权，需实车验证。

## 5. 结论

- 高级数据 = **包名绑定 key**，不是 root/UID/AuthorityManager 能补的；
- 正规路径：厂商给 `local.airuize.vehicleinfo` 签发 key；
- 技术路径：`registerVehivleRemoteListener` 无 key 探针；
- 兜底：root CAN/vcrmData。
