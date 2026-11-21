#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

MODE="${1:-video_fcs}"
FW="OLY_E_134_2400_0000_0000.BIN"

if [ ! -f "$FW" ]; then
  echo "Downloading official E-M1X v2.4 firmware..."
  python3 scripts/download_fw.py E134
fi

mkdir -p out
python3 scripts/make_patched_fw.py "$FW" "out/E1349999.BIN" "$MODE"
if [ "$MODE" = "video_fcs" ]; then
  python3 scripts/verify_bin.py "out/E1349999.BIN" --fcs
else
  python3 scripts/verify_bin.py "out/E1349999.BIN"
fi
echo "Output: $(pwd)/out/E1349999.BIN"
