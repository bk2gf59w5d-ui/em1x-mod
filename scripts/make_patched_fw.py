# -*- coding: utf-8 -*-
"""Patch an unpacked-repacked Olympus firmware .BIN (works on the raw BIN).

Re-implements the scramble/checksum logic of oly_fw_manip in pure Python so we
can patch the E-M1X v2.4 firmware without the buggy stock packer.

Usage:
    python make_patched_fw.py <original.BIN> <out.BIN> video|video_fcs
"""
import hashlib
import os
import struct
import sys

HEAD = 0x20

# 16-byte permutation used by Olympus firmware scrambling
SCRAMBLE_PERM = [2, 0, 3, 1, 5, 7, 4, 6, 11, 10, 9, 8, 14, 12, 13, 15]
INV_PERM = [0] * 16
for _i, _k in enumerate(SCRAMBLE_PERM):
    INV_PERM[_k] = _i


def _shuffle(data: bytes, perm) -> bytes:
    out = bytearray(len(data))
    for i in range(0, len(data), 16):
        for j in range(16):
            out[i + j] = data[i + perm[j]]
    return bytes(out)


def scramble(body: bytes) -> bytes:
    return bytes(b ^ 0xFF for b in _shuffle(body, SCRAMBLE_PERM))


def descramble(body: bytes) -> bytes:
    return bytes(b ^ 0xFF for b in _shuffle(body, INV_PERM))


def sum32(data: bytes) -> int:
    n = len(data) - (len(data) % 4)
    return sum(struct.unpack("<%dI" % (n // 4), data[:n])) & 0xFFFFFFFF


def block_checksum(head: bytes, body_unscrambled: bytes, tail: bytes) -> int:
    return (-sum32(head + body_unscrambled + tail[:0x1C])) & 0xFFFFFFFF


# Patches: (body_offset, old_hex, new_hex)
# Ported 1:1 from the community-tested E-M1 II v3.6 mod (mmasee / PhotoDmiK),
# whose code layout in _get_limits is byte-identical to E-M1X v2.4.
PATCH_VIDEO = [
    (0x33E3C8, "c809", "c804"),                      # beq +9 -> +4: mode 4 joins the huge-limit path
    (0x33E3CC, "2ccc06ca052c201c", "fccc70707070cbcb"),  # mov 1740/bra/mov 7200 -> mov 0x70707070 + CB CB
]
PATCH_FCS = [
    (0x68BEB2, "c904", "cbcb"),   # bne skip -> CB CB: always take the "enable" assignment (same site as v3.6 0x635A2A)
]


def parse_blocks(data: bytes):
    off = 0
    blocks = []
    while off < len(data):
        head = data[off:off + HEAD]
        body_len = struct.unpack("<I", head[0x0C:0x10])[0]
        flags = struct.unpack("<H", head[0x14:0x16])[0]
        body = data[off + HEAD: off + HEAD + body_len]
        tail = data[off + HEAD + body_len: off + 2 * HEAD + body_len]
        assert len(tail) == HEAD
        blocks.append({"head": head, "body": body, "tail": tail, "flags": flags})
        off += 2 * HEAD + body_len
    assert off == len(data)
    return blocks


def apply_patch(body: bytes, patches):
    b = bytearray(body)
    for off, old, new in patches:
        ob = bytes.fromhex(old)
        nb = bytes.fromhex(new)
        assert b[off:off + len(ob)] == ob, (
            f"offset 0x{off:X}: expected {old}, got {b[off:off+len(ob)].hex()}")
        b[off:off + len(nb)] = nb
    return bytes(b)


def main():
    if len(sys.argv) < 4 or sys.argv[3] not in ("video", "video_fcs"):
        print(__doc__)
        sys.exit(1)
    src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    patches = list(PATCH_VIDEO)
    if mode == "video_fcs":
        patches += PATCH_FCS
    data = open(src, "rb").read()
    blocks = parse_blocks(data)
    print(f"{len(blocks)} blocks, file size {len(data):,}")
    out = bytearray()
    for idx, blk in enumerate(blocks):
        if blk["flags"] != 0:
            unsc = descramble(blk["body"])
        else:
            unsc = blk["body"]
        if idx == 0:
            for off, old, new in patches:
                ob = bytes.fromhex(old)
                nb = bytes.fromhex(new)
                assert unsc[off:off + len(ob)] == ob, (
                    f"block0 0x{off:X}: expected {old}, got {unsc[off:off+len(ob)].hex()}")
                print(f"patch 0x{off:X}: {old} -> {new}")
            unsc = apply_patch(unsc, patches)
        # sanity: our descramble matches oly_fw_manip output on block 0
        if idx == 0:
            ref = os.path.join(os.path.dirname(src), "ref_main_code.bin")
            if os.path.exists(ref):
                r = open(ref, "rb").read()
                assert unsc == r or apply_patch(r, patches) == unsc, "descramble mismatch!"
        tail = bytearray(blk["tail"])
        chk = block_checksum(blk["head"], unsc, bytes(tail))
        tail[0x1C:0x20] = struct.pack("<I", chk)
        if blk["flags"] != 0:
            body_out = scramble(unsc)
        else:
            body_out = unsc
        out += blk["head"] + body_out + bytes(tail)
    assert len(out) == len(data)
    open(dst, "wb").write(out)
    print(f"written {dst} ({len(out):,} bytes)")
    print("SHA256:", hashlib.sha256(bytes(out)).hexdigest())


if __name__ == "__main__":
    main()
