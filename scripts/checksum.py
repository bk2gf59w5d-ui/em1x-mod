# -*- coding: utf-8 -*-
"""Verify / recompute the per-block checksum of an Olympus firmware .BIN.

Checksum algorithm (verified on E-M1X v2.4, 8/8 blocks):
    datasum  = sum of head + UNSCRAMBLED body + tail[:-4], as little-endian
               uint32 array, wrapping mod 2^32
    checksum = -datasum (mod 2^32), stored little-endian at tail offset 0x1C

Usage:
    python checksum.py <firmware.BIN> <unpacked.xml>
    python checksum.py <firmware.BIN> <unpacked.xml> --fix    # write corrected tails
"""
import os
import struct
import sys
import xml.etree.ElementTree as ET


def sum32(data: bytes) -> int:
    n = len(data) - (len(data) % 4)
    return sum(struct.unpack("<%dI" % (n // 4), data[:n])) & 0xFFFFFFFF


def block_checksum(head: bytes, body: bytes, tail: bytes) -> int:
    return (-sum32(head + body + tail[:0x1C])) & 0xFFFFFFFF


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fix = "--fix" in sys.argv
    if len(args) < 2:
        print(__doc__)
        sys.exit(1)
    bin_path, xml_path = args
    workdir = os.path.dirname(xml_path)
    blobs = open(bin_path, "rb").read()
    root = ET.parse(xml_path).getroot()
    off = 0
    ok_count = 0
    total = 0
    for blk in root.findall("block"):
        body_len = int(blk.get("len"), 16)
        rel = blk.get("file").replace(".\\", "")
        body = open(os.path.join(workdir, rel), "rb").read()
        head = blobs[off:off + 0x20]
        tail = bytearray(blobs[off + 0x20 + body_len: off + 0x40 + body_len])
        stored = struct.unpack("<I", tail[0x1C:0x20])[0]
        calc = block_checksum(head, body, bytes(tail))
        total += 1
        if calc == stored:
            ok_count += 1
            print(f"block {total}: OK  stored={stored:08X} calc={calc:08X}")
        else:
            print(f"block {total}: FAIL stored={stored:08X} calc={calc:08X}")
            if fix:
                tail[0x1C:0x20] = struct.pack("<I", calc)
                blobs = blobs[:off + 0x20 + body_len] + bytes(tail) + \
                    blobs[off + 0x40 + body_len:]
        off += 0x20 + body_len + 0x20
    print(f"checksum {ok_count}/{total} OK")
    if fix:
        out = bin_path + ".fixed.bin"
        open(out, "wb").write(blobs)
        print(f"written {out}")


if __name__ == "__main__":
    main()
