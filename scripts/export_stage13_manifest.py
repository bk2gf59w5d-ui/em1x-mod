# -*- coding: utf-8 -*-
"""Create the digest-anchored Stage13 byte-patch manifest.

This is a maintainer tool. Users only need make_stage13.py and the generated
patches/stage13_v2400.json; neither input firmware is distributed with it.

Usage:
    python export_stage13_manifest.py STOCK.BIN STAGE13.BIN patches/stage13_v2400.json
"""
import hashlib
import json
import os
import struct
import sys

from make_patched_fw import descramble, parse_blocks

STOCK_SHA = "275995ec4cbe58fc40d0a54f670fd4308e2261584fa4c0b1089206a4250cb712"
STAGE13_SHA = "1aa9812cc8d041ebee0106e48c37bef7f42582fa1e1cd319d86449f18218b96e"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def body(block):
    return descramble(block["body"]) if block["flags"] else block["body"]


def changed_runs(old, new):
    if len(old) != len(new):
        raise ValueError("input and output main blocks have different sizes")
    runs = []
    start = None
    for i, (a, b) in enumerate(zip(old, new)):
        if a != b and start is None:
            start = i
        elif a == b and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(new)))
    return runs


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 1
    stock_path, target_path, output_path = sys.argv[1:]
    stock_data = open(stock_path, "rb").read()
    target_data = open(target_path, "rb").read()
    if len(stock_data) != len(target_data):
        raise ValueError("stock and Stage13 files have different sizes")
    if sha256(stock_data) != STOCK_SHA:
        raise ValueError("stock file is not official E-M1X v2.4")
    if sha256(target_data) != STAGE13_SHA:
        raise ValueError("target file is not the recorded Stage13 build")

    stock_blocks = parse_blocks(stock_data)
    target_blocks = parse_blocks(target_data)
    if len(stock_blocks) != len(target_blocks):
        raise ValueError("block counts differ")

    patches = []
    for index, (old_block, new_block) in enumerate(zip(stock_blocks, target_blocks)):
        old = body(old_block)
        new = body(new_block)
        runs = changed_runs(old, new)
        if runs and index != 0:
            raise ValueError(f"unexpected changes outside block 0: block {index}")
        for start, end in runs:
            patches.append({
                "offset": f"0x{start:X}",
                "data": new[start:end].hex(),
            })

    model = struct.unpack(">H", stock_blocks[0]["head"][2:4])[0]
    version = struct.unpack("<H", stock_blocks[0]["head"][0x10:0x12])[0]
    changed = sum(len(bytes.fromhex(item["data"])) for item in patches)
    document = {
        "format": "oly-fw-byte-patches/1",
        "profile": "E-M1X Stage13",
        "base": {
            "model": f"0x{model:04X}",
            "version": f"0x{version:04X}",
            "size": len(stock_data),
            "sha256": STOCK_SHA,
        },
        "output": {
            "size": len(target_data),
            "sha256": STAGE13_SHA,
        },
        "block": 0,
        "changed_bytes": changed,
        "patch_segments": len(patches),
        "patches": patches,
    }
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(document, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(f"wrote {output_path}: {len(patches)} segments, {changed} changed bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
