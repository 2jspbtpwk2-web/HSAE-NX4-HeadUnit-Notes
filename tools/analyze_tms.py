#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TMS 帧差分分析：把 KeyProbe 抓到的 TMS 帧按 tag 拆开，做时序差分，
用来把 tag 和物理量（转速/电压/水温/里程/挡位/方向盘/转向灯）对上。

用法: python analyze_tms.py <capture.txt> [rpm_hint] [odo_hint]
"""
import sys
import re
from collections import defaultdict, OrderedDict

LINE = re.compile(r"(\d\d-\d\d \d\d:\d\d:\d\d\.\d+).*TMS byte len=(\d+) hex=([0-9a-fA-F]+)")


def parse_tlv(frame: bytes):
    """fe 05 + (tag,len,value)*"""
    if len(frame) < 3 or frame[0] != 0xFE:
        return None
    out = OrderedDict()
    i = 2
    while i + 2 <= len(frame):
        tag = frame[i]
        ln = frame[i + 1]
        if i + 2 + ln > len(frame):
            break
        out[tag] = frame[i + 2:i + 2 + ln]
        i += 2 + ln
    consumed = i
    return out, consumed, len(frame)


def le16(b, off=0):
    if len(b) < off + 2:
        return None
    return b[off] | (b[off + 1] << 8)


def le32(b, off=0):
    if len(b) < off + 4:
        return None
    return b[off] | (b[off + 1] << 8) | (b[off + 2] << 16) | (b[off + 3] << 24)


def main():
    path = sys.argv[1]
    rpm_hint = int(sys.argv[2]) if len(sys.argv) > 2 else None
    odo_hint = int(sys.argv[3]) if len(sys.argv) > 3 else None

    rows = []          # (ts, len, bytes)
    for line in open(path, encoding="utf-8", errors="replace"):
        m = LINE.search(line)
        if not m:
            continue
        ts, ln, hx = m.group(1), int(m.group(2)), m.group(3)
        try:
            data = bytes.fromhex(hx)
        except ValueError:
            continue
        if len(data) != ln:
            continue
        rows.append((ts, ln, data))

    print(f"解析到 {len(rows)} 帧，时间 {rows[0][0]} → {rows[-1][0]}" if rows else "没有帧")
    if not rows:
        return

    # 只分析 52 字节帧
    frames = [(ts, d) for ts, ln, d in rows if ln == 52]
    print(f"其中 52 字节帧 {len(frames)} 条\n")

    parsed = []
    bad = 0
    for ts, d in frames:
        r = parse_tlv(d)
        if not r:
            bad += 1
            continue
        tags, consumed, total = r
        if consumed != total:
            bad += 1
            continue
        parsed.append((ts, tags))
    print(f"TLV 解析成功 {len(parsed)} 条，结构不符 {bad} 条\n")

    # 统计每个 tag
    tag_values = defaultdict(list)
    tag_len = {}
    for ts, tags in parsed:
        for t, v in tags.items():
            tag_values[t].append((ts, v))
            tag_len[t] = len(v)

    print("=" * 78)
    print(f"{'tag':>6} {'len':>4} {'出现':>6} {'唯一值':>7}  常见值（前 6）")
    print("=" * 78)
    for t in sorted(tag_values):
        vals = [v for _, v in tag_values[t]]
        uniq = []
        for v in vals:
            if v not in uniq:
                uniq.append(v)
        sample = ", ".join(v.hex() for v in uniq[:6])
        print(f"0x{t:02x}   {tag_len[t]:>4} {len(vals):>6} {len(uniq):>7}  {sample}")

    # 找 RPM 候选：8 字节里任一 16 位小端接近 hint（或 hint*10 / hint/10）
    print()
    print("=" * 78)
    print("数值候选（按物理量提示反查）")
    print("=" * 78)
    for label, hint in (("转速", rpm_hint), ("里程", odo_hint)):
        if hint is None:
            continue
        print(f"\n--- {label} 提示值={hint} ---")
        cands = []
        for t in sorted(tag_values):
            vals = [v for _, v in tag_values[t]]
            uniq = []
            for v in vals:
                if v not in uniq:
                    uniq.append(v)
            if len(uniq) < 2:
                continue
            for off in (0, 2, 4, 6):
                for scale, name in ((1, "1:1"), (10, "x10"), (0.1, "x0.1"), (100, "x100")):
                    hits = 0
                    for v in uniq:
                        n = le16(v, off)
                        if n is None:
                            continue
                        if abs(n * scale - hint) <= max(2, hint * 0.05):
                            hits += 1
                    if hits:
                        cands.append((hits, t, off, name, len(uniq)))
        cands.sort(reverse=True)
        for hits, t, off, name, nuniq in cands[:8]:
            print(f"  tag 0x{t:02x} offset={off} 倍率={name} 命中 {hits}/{nuniq} 个取值")

    # 变化最活跃的 tag（可能对应转速/车速这类连续量）
    print()
    print("=" * 78)
    print("变化最频繁的 tag（连续量候选）")
    print("=" * 78)
    activity = []
    for t in sorted(tag_values):
        vals = [v for _, v in tag_values[t]]
        changes = sum(1 for a, b in zip(vals, vals[1:]) if a != b)
        activity.append((changes, t, len(vals)))
    activity.sort(reverse=True)
    for changes, t, n in activity[:10]:
        print(f"  tag 0x{t:02x}: 变化 {changes}/{n} 次")

    # 单调递增候选（里程）
    print()
    print("=" * 78)
    print("单调递增候选（里程）")
    print("=" * 78)
    for t in sorted(tag_values):
        for off in (0, 2, 4, 6):
            nums = []
            for _, v in tag_values[t]:
                n = le32(v, off)
                if n is not None:
                    nums.append(n)
            if len(nums) < 10:
                continue
            inc = sum(1 for a, b in zip(nums, nums[1:]) if b > a)
            if inc > len(nums) * 0.9:
                print(f"  tag 0x{t:02x} offset={off}: {nums[0]} → {nums[-1]} 递增 {inc}/{len(nums)-1}")
                print(f"      样本: {nums[:8]}")


if __name__ == "__main__":
    main()
