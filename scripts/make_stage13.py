# -*- coding: utf-8 -*-
"""Generate the E-M1X Stage13 firmware locally from official v2.4.

No complete firmware is bundled with this program. The input is the official
E-M1X v2.4 image from OM Digital Solutions; the output is rebuilt locally with
the byte patches in patches/stage13_v2400.json.

Usage:
    python make_stage13.py STOCK.BIN OUT/E1349999.BIN
    python make_stage13.py --download OUT/E1349999.BIN
"""
import argparse
import hashlib
import html
import json
import os
import struct
import sys
import urllib.request

from download_fw import query
from make_patched_fw import (
    block_checksum,
    descramble,
    parse_blocks,
    scramble,
)

STOCK_SHA = "275995ec4cbe58fc40d0a54f670fd4308e2261584fa4c0b1089206a4250cb712"
STAGE13_SHA = "1aa9812cc8d041ebee0106e48c37bef7f42582fa1e1cd319d86449f18218b96e"
STOCK_NAME = "OLY_E_134_2400_0000_0000.BIN"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def default_manifest():
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "patches", "stage13_v2400.json")


def find_stock(explicit):
    if explicit:
        return explicit
    for candidate in (
        os.path.join(os.getcwd(), STOCK_NAME),
        os.path.join(os.getcwd(), "out", STOCK_NAME),
    ):
        if os.path.exists(candidate):
            return candidate
    return None


def download_stock(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    info = query("E134")
    url = html.unescape(info.get("url", ""))
    name = info.get("file_name", STOCK_NAME)
    expected_size = int(info.get("file_size", "0") or 0)
    if not url:
        raise RuntimeError("OM updater did not return an E-M1X firmware URL")
    target = os.path.join(output_dir, name)
    print(f"downloading official {info.get('model_name', 'E-M1X')} {name}")
    request = urllib.request.Request(url, headers={"User-Agent": "Olympus"})
    with urllib.request.urlopen(request, timeout=120) as response, open(target, "wb") as handle:
        while True:
            chunk = response.read(1 << 20)
            if not chunk:
                break
            handle.write(chunk)
    data = open(target, "rb").read()
    if expected_size and len(data) != expected_size:
        raise RuntimeError(f"download size mismatch: {len(data)} != {expected_size}")
    if sha256(data) != STOCK_SHA:
        raise RuntimeError(
            "downloaded firmware is not the pinned E-M1X v2.4 image; "
            "OM may have published a newer version"
        )
    print(f"saved official firmware: {target}")
    return target


def load_manifest(path):
    with open(path, "r", encoding="utf-8") as handle:
        document = json.load(handle)
    if document.get("format") != "oly-fw-byte-patches/1":
        raise ValueError("unsupported patch manifest format")
    if document.get("profile") != "E-M1X Stage13":
        raise ValueError("patch manifest is not for E-M1X Stage13")
    if document["base"]["sha256"].lower() != STOCK_SHA:
        raise ValueError("patch manifest names a different stock firmware")
    if document["output"]["sha256"].lower() != STAGE13_SHA:
        raise ValueError("patch manifest names a different Stage13 output")
    return document


def verify_checksums(blocks):
    for index, block in enumerate(blocks):
        plain = descramble(block["body"]) if block["flags"] else block["body"]
        calculated = block_checksum(block["head"], plain, block["tail"])
        stored = struct.unpack("<I", block["tail"][0x1C:0x20])[0]
        if calculated != stored:
            raise ValueError(f"stock block {index} checksum mismatch")


def apply_manifest(stock_data, document):
    blocks = parse_blocks(stock_data)
    verify_checksums(blocks)
    block_index = document["block"]
    if block_index != 0 or len(blocks) < 1:
        raise ValueError("manifest targets an unsupported block")
    target = blocks[block_index]
    plain = bytearray(descramble(target["body"]) if target["flags"] else target["body"])

    occupied = set()
    for patch in document["patches"]:
        offset = int(patch["offset"], 16)
        replacement = bytes.fromhex(patch["data"])
        if not replacement or offset < 0 or offset + len(replacement) > len(plain):
            raise ValueError(f"invalid patch range at {patch['offset']}")
        if occupied.intersection(range(offset, offset + len(replacement))):
            raise ValueError(f"overlapping patch at {patch['offset']}")
        occupied.update(range(offset, offset + len(replacement)))
        plain[offset:offset + len(replacement)] = replacement

    if len(occupied) != document["changed_bytes"]:
        raise ValueError("patch manifest changed-byte count mismatch")

    new_tail = bytearray(target["tail"])
    new_tail[0x1C:0x20] = struct.pack(
        "<I", block_checksum(target["head"], bytes(plain), bytes(new_tail))
    )
    encoded = scramble(bytes(plain)) if target["flags"] else bytes(plain)

    output = bytearray()
    for index, block in enumerate(blocks):
        if index == block_index:
            output += block["head"] + encoded + bytes(new_tail)
        else:
            output += block["head"] + block["body"] + block["tail"]
    if len(output) != len(stock_data):
        raise ValueError("generated output size differs from stock firmware")
    return bytes(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock", nargs="?", help="official E-M1X v2.4 BIN")
    parser.add_argument("output", nargs="?", default=os.path.join("out", "E1349999.BIN"))
    parser.add_argument("--download", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--no-download", action="store_true",
                        help="fail when the official firmware is not present")
    parser.add_argument("--no-pause", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--manifest", default=default_manifest())
    args = parser.parse_args()

    stock_path = find_stock(args.stock)
    if stock_path is None:
        if args.no_download:
            parser.error("official firmware not found; pass STOCK.BIN or omit --no-download")
        print("official firmware not found; downloading E-M1X v2.4 from OM")
        stock_path = download_stock(os.path.dirname(os.path.abspath(args.output)))

    stock_data = open(stock_path, "rb").read()
    if sha256(stock_data) != STOCK_SHA:
        raise ValueError(
            f"stock SHA-256 is {sha256(stock_data)}, expected {STOCK_SHA}; "
            "only official E-M1X v2.4 is supported"
        )
    document = load_manifest(args.manifest)
    result = apply_manifest(stock_data, document)
    digest = sha256(result)
    if digest != STAGE13_SHA:
        raise ValueError(f"generated SHA-256 {digest} does not match Stage13")

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "wb") as handle:
        handle.write(result)
    print(f"wrote {args.output} ({len(result):,} bytes)")
    print(f"SHA256: {digest}")
    print("8/8 block checksums verified")
    print("Stage13 generation: PASS")
    if getattr(sys, "frozen", False) and not args.no_pause:
        input("Press Enter to close...")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
