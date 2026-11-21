# -*- coding: utf-8 -*-
"""Locate the known patch anchors in an unpacked Olympus main-code file.

Usage:
    python find_patch_points.py 00.main-code-01.bin [load_address_hex]
"""
import re
import sys

GET_LIMITS = bytes.fromhex(
    "08 1c a0 06 c8 14 a0 03 c8 10 a0 08 c8 0c a0 09 c8 08 "
    "a0 04 c8 09 ca 0d"
)
MOV_1740 = bytes.fromhex("2c cc 06")       # 1740 = 29*60 s video limit
MOV_7200 = bytes.fromhex("2c 20 1c")       # 7200 s (2 h) low-res mode
FCS_STRING = b"fcs_check_focus_stacking_enable"
FCS_CHECK = bytes.fromhex("71 a1 c8 07 80 01")


def find(data: bytes, name: str, pat: bytes, load: int):
    hits = [m.start() for m in re.finditer(re.escape(pat), data)]
    print(f"{name}: {len(hits)} hit(s)")
    for h in hits[:8]:
        print(f"  0x{h:08x}  (abs {load + h:08x})")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    load = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x407E0000
    data = open(path, "rb").read()
    print(f"file: {path} ({len(data):,} bytes)  load: 0x{load:08x}")
    find(data, "get_limits (cmp sequence)", GET_LIMITS, load)
    find(data, "mov 1740,D0", MOV_1740, load)
    find(data, "mov 7200,D0", MOV_7200, load)
    find(data, "fcs string", FCS_STRING, load)
    find(data, "fcs whitelist check", FCS_CHECK, load)


if __name__ == "__main__":
    main()
