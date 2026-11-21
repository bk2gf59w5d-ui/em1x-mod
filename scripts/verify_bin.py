# -*- coding: utf-8 -*-
"""Verify an E-M1X v2.4 patched firmware BIN without unpacking.

Usage:
    python verify_bin.py E1349999.BIN [--fcs]
"""
import struct
import sys

HEAD = 0x20
PERM = [2, 0, 3, 1, 5, 7, 4, 6, 11, 10, 9, 8, 14, 12, 13, 15]
INV = [0] * 16
for _i, _k in enumerate(PERM):
    INV[_k] = _i


def descramble(body):
    out = bytearray(len(body))
    for i in range(0, len(body), 16):
        for j in range(16):
            out[i + j] = body[i + INV[j]]
    return bytes(b ^ 0xFF for b in out)


def sum32(data):
    n = len(data) - (len(data) % 4)
    return sum(struct.unpack("<%dI" % (n // 4), data[:n])) & 0xFFFFFFFF


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    check_fcs = "--fcs" in sys.argv
    data = open(path, "rb").read()
    off = 0
    blocks = 0
    ok = 0
    code = None
    while off < len(data):
        head = data[off:off + HEAD]
        body_len = struct.unpack("<I", head[0x0C:0x10])[0]
        flags = struct.unpack("<H", head[0x14:0x16])[0]
        body = data[off + HEAD:off + HEAD + body_len]
        tail = data[off + HEAD + body_len:off + 2 * HEAD + body_len]
        unsc = descramble(body) if flags else body
        calc = (-sum32(head + unsc + tail[:0x1C])) & 0xFFFFFFFF
        stored = struct.unpack("<I", tail[0x1C:0x20])[0]
        ok += (calc == stored)
        if blocks == 0:
            code = unsc
        blocks += 1
        off += 2 * HEAD + body_len
    model = struct.unpack(">H", data[2:4])[0]
    version = struct.unpack("<H", data[0x10:0x12])[0]
    print(f"blocks: {blocks}, checksum {ok}/{blocks} OK")
    print(f"model: 0x{model:04X}  version: 0x{version:04X}  size: {len(data):,}")
    v1 = code[0x33E3C8:0x33E3CA] == bytes.fromhex("c804")
    v2 = code[0x33E3CC:0x33E3D4] == bytes.fromhex("fccc70707070cbcb")
    print(f"video patch: {'OK' if v1 and v2 else 'MISSING'}")
    if check_fcs:
        f = code[0x68BEB2:0x68BEB4] == bytes.fromhex("cbcb")
        print(f"focus-stacking patch: {'OK' if f else 'MISSING'}")
    ok_all = ok == blocks and model == 0x1340 and version == 0x2400 and v1 and v2
    if check_fcs:
        ok_all = ok_all and f
    print("RESULT:", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
