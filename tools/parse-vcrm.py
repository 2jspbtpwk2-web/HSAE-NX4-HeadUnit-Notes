#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读 vcrmData / logcat 初筛。格式未知，不凭候选浮点断言字段。"""
import re
import sys
from pathlib import Path

KEYS = ("TEMP_ENG", "EngOilTemp", "rpm:", "odometer", "VCRM", "vcrm", "DTE:")


def scan(path: Path):
    print(f"\n=== {path} size={path.stat().st_size} ===")
    data = path.read_bytes()
    print("head:", data[:64].hex(" "))
    print("tail:", data[-64:].hex(" "))
    text = data.decode("latin1", "ignore")
    for key in KEYS:
        for m in re.finditer(re.escape(key), text):
            lo = max(0, m.start() - 80)
            hi = min(len(text), m.end() + 160)
            ctx = text[lo:hi].replace("\x00", ".")
            print(f"[{key}] @0x{m.start():x}: {ctx[:240]}")
    # 只列候选，不判定
    import struct
    floats = []
    for off in range(0, max(0, len(data) - 4), 4):
        (v,) = struct.unpack_from("<f", data, off)
        if 30 <= v <= 130:
            floats.append((hex(off), round(v, 2)))
    print("candidate float32 30..130:", floats[:40], "count", len(floats))


def main():
    if len(sys.argv) < 2:
        print("usage: parse-vcrm.py <capture_dir|file>")
        return 2
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.is_dir():
            for name in ("vcrmData.bin", "signals.log", "logcat.txt"):
                q = p / name
                if q.exists():
                    scan(q)
        elif p.exists():
            scan(p)
    print("\n注意：字段/倍率需多次工况采样 + logcat 对照确认。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
