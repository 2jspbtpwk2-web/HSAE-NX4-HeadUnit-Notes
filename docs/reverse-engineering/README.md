# 车机高权限软件逆向 · 总览

> 范围：HSAE NX4C 车机中 **UID 1000/系统预装、签名=Freescale 平台证书** 的应用。
> 方法：只读静态分析（aapt/dexdump/androguard），未在车上执行、未改系统。
> 结论：这是一个“**平台签名应用 → HSAE Binder 服务 → MCU/CAN**”的分层系统；普通 App 拿不到高级数据不是代码水平问题，而是平台权限 + 包名授权 key。

## 工具状态

- GitHub 找到 `jadx 1.5.6`、`apktool 3.0.3`；
- 下载被当前网络阻断（GitHub release 超时），未安装；
- 已用本机 `aapt` + `dexdump` + `androguard` 完成类/接口/调用路径分析；
- `CLASS-INVENTORY.json` 是 10 个高权限 APK 的类/方法/Binder 字符串清单。

## 文件

| 文件 | 内容 |
|---|---|
| `PRIVILEGE-MAP.md` | 哪些应用是 UID1000、平台签名、各自权限 |
| `ARCHITECTURE.md` | Binder/SDK/MCU 分层、核心调用链 |
| `AUTH-AND-KEY.md` | VehicleListener key、parseKey、AuthorityManager |
| `WINDOW-CONTROL.md` | 车窗控制真实实现 |
| `TMS-DIAGNOSE-UPGRADE.md` | TMS、诊断、升级链路 |
| `SECURITY-BOUNDARIES.md` | 普通 App/系统 App/root 的边界 |
| `CLASS-INVENTORY.json` | 类/方法/Binder 清单 |
| `TOOLING.md` | GitHub 工具与下载问题 |
