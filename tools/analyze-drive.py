#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
标定分析器：把 capture-drive.ps1 抓回来的 logcat / probe json 拆成
「哪个回调、出现了几次、数值范围、样本」一张表，用来把 raw 对到物理量。

用法:
    python analyze-drive.py <capture-dir>
"""
import json
import os
import re
import sys
from collections import OrderedDict

CALLBACK_RE = re.compile(r"(on[A-Za-z0-9_]+)\((.*)\)\s*$")


def parse_logcat(path):
    """从 logcat 里抽 KeyProbe 的回调行 -> {name: [values...]}"""
    out = OrderedDict()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "KeyProbe" not in line:
                continue
            idx = line.find("I/KeyProbe")
            if idx < 0:
                continue
            msg = line[idx:]
            # I/KeyProbe( 123): xxx
            m = re.search(r"I/KeyProbe\(\s*\d+\):\s*(.*)$", msg)
            if not m:
                continue
            body = m.group(1).strip()
            mm = CALLBACK_RE.search(body)
            if not mm:
                continue
            name, argstr = mm.group(1), mm.group(2)
            out.setdefault(name, []).append(argstr)
    return out


def parse_probe_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def stats(vals):
    nums = []
    for v in vals:
        for part in v.split(","):
            part = part.strip()
            try:
                nums.append(float(part))
            except ValueError:
                pass
    if not nums:
        return None
    return min(nums), max(nums), nums[-1], len(nums)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    if not os.path.isdir(d):
        print("not a directory:", d)
        return 1

    logs = [os.path.join(d, f) for f in os.listdir(d) if "logcat" in f and f.endswith(".txt")]
    jsons = [os.path.join(d, f) for f in os.listdir(d) if f.startswith("keyprobe") and f.endswith(".json")]

    total = OrderedDict()
    for p in logs:
        for name, vals in parse_logcat(p).items():
            total.setdefault(name, []).extend(vals)

    print("=" * 78)
    print("CALLBACK 统计")
    print("=" * 78)
    if not total:
        print("没有任何回调 —— 车机没推数据（或注册失败）")
    for name, vals in sorted(total.items(), key=lambda kv: -len(kv[1])):
        s = stats(vals)
        if s:
            lo, hi, last, n = s
            print(f"{name:38} n={len(vals):<4} min={lo:<10g} max={hi:<10g} last={last:<10g} samples={n}")
        else:
            print(f"{name:38} n={len(vals):<4} last={vals[-1][:40]}")
        print(f"{'':38} 样本: {vals[:3]}")

    print()
    print("=" * 78)
    print("标定对照表（把实测值和下面这些已知量对上）")
    print("=" * 78)
    print("""
onEngineRotatingSpeedResponse(float)  -> RPM
    怠速期望 700~900，踩到 3000 转期望 ~3000
    命中上面 -> 直接用；是 10 倍 -> /10；是 100 倍 -> /100

onBatteryPowerResponse(int)           -> 电瓶电压
    熄火 12.0~12.8V，着车 13.8~14.4V
    值在 12000~14500 -> mV，/1000
    值在 120~145     -> 0.1V，/10
    值在 12~15       -> 已是 V

onTotalMileageResponse(long)          -> 总里程
    和仪表/App 读到的总里程对比
    相等 -> km；差 10 倍 -> 0.1km 或 m；差 1000 倍 -> m

onVehicleSpeedInfoResponse(int)       -> 车速（备用源，主源是 getSpeedKMHUnit）
    和卡片上的 km/h 对比，一般 1:1
""")

    for p in jsons:
        try:
            j = parse_probe_json(p)
        except Exception as e:
            print("json fail", p, e)
            continue
        print("=" * 78)
        print("PROBE JSON:", os.path.basename(p))
        print("=" * 78)
        print(json.dumps(j, ensure_ascii=False, indent=2)[:3000])

    shots = [f for f in os.listdir(d) if f.endswith(".png")]
    if shots:
        print()
        print("截图:", len(shots), "张 ->", ", ".join(sorted(shots)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
