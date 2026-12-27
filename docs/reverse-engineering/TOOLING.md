# 逆向工具与下载状态

## 1. GitHub 可用工具

| 工具 | 最新 release | 用途 | 状态 |
|---|---|---|---|
| jadx | v1.5.6 | DEX→Java 反编译、调用图 | GitHub release 下载超时，未安装 |
| apktool | v3.0.3 | 资源/Manifest/smali | 下载超时，未安装 |
| androguard | 已安装（Python） | DEX 类/方法/字符串/调用 | 已用 |
| aapt/dexdump | Android SDK 自带 | Manifest/权限/字节码 | 已用 |
| Ghidra | 未下载 | .so 反编译 | 未安装 |
| Frida | 未下载 | 动态 hook | 未使用（车机离线） |

## 2. 本机实际使用

```powershell
# 类/方法/Binder 清单
python tools/build_class_inventory.py  # 说明：清单生成脚本为作者私有工具，未随仓库发布；可直接阅读随附的 CLASS-INVENTORY.json

# Manifest/权限
aapt dump permissions AutoCore.apk
aapt dump badging DuerOsAdapter.apk

# 字节码
dexdump -d classes.dex
```

产物：

- `10_REVERSE_ENGINEERING/CLASS-INVENTORY.json`（10 个 APK，约 1MB）；
- `PRIVILEGE-MAP.md`、`ARCHITECTURE.md`、`AUTH-AND-KEY.md` 等。

## 3. 下载失败记录

- `https://github.com/skylot/jadx/releases/download/v1.5.6/jadx-1.5.6.zip`：连接超时 / 0 字节；
- `https://ghproxy.net/...`：能连上，但速度约 12KB/s，300 秒只下到 3.75MB/72MB，不可用；
- `https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar`：连接超时；
- 没有改 hosts/代理；不是 GitHub 仓库不存在。

## 4. 后续建议

网络恢复后：

```powershell
# jadx
jadx -d out --no-res APK

# apktool
java -jar apktool_3.0.3.jar d APK -o out
```

然后用 jadx 对 `AutoCore`/`DuerOsAdapter`/`Tools`/`dadiagnose` 做逐方法反编译；
当前静态类/接口/调用链已足够定位权限模型和数据入口。
