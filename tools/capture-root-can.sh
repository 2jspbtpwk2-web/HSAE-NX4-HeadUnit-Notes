#!/system/bin/sh
# 只读：抓取 vcrmData + logcat 信号
set -u
OUT=/sdcard/VehicleInfo/can
mkdir -p "$OUT"
echo "=== capture at $(date) ==="
if [ -r /data/data/infobank.com.tlscan/vcrmData ]; then
  cp /data/data/infobank.com.tlscan/vcrmData "$OUT/vcrmData.bin"
  echo "vcrmData copied"
else
  echo "vcrmData not readable"
fi
logcat -d -v time > "$OUT/logcat.txt"
grep -E 'rpm:|odometer|TEMP_ENG|EngOilTemp|VCRM|vcrm' "$OUT/logcat.txt" > "$OUT/signals.log" 2>/dev/null || true
ls -l "$OUT"
echo "=== done ==="
