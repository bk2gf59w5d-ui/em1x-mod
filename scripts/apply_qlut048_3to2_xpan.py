"""Apply QLUT048 + 3:2 XPan to a locally generated E-M1X Stage13 image."""

import argparse
import base64
import hashlib
import json
import struct
from pathlib import Path

from make_patched_fw import (
    block_checksum,
    descramble,
    parse_blocks,
    scramble,
)


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "qlut048_3to2_xpan_from_stage13.json"


def sha256(data):
    return hashlib.sha256(data).hexdigest().upper()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage13", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    manifest = json.loads(PATCH.read_text(encoding="utf-8"))
    source = args.stage13.read_bytes()
    source_digest = sha256(source)
    if source_digest != manifest["source"]["sha256"]:
        raise SystemExit(
            f"source SHA-256 mismatch: {source_digest} != "
            f"{manifest['source']['sha256']}"
        )

    blocks = parse_blocks(source)
    target = blocks[0]
    body = bytearray(
        descramble(target["body"]) if target["flags"] else target["body"]
    )
    for item in manifest["patches"]:
        offset = int(item["offset"], 16)
        old = base64.b64decode(item["old"])
        new = base64.b64decode(item["new"])
        actual = bytes(body[offset : offset + len(old)])
        if actual != old:
            raise SystemExit(
                f"patch at 0x{offset:X}: {actual.hex()} != {old.hex()}"
            )
        body[offset : offset + len(new)] = new

    tail = bytearray(target["tail"])
    tail[0x1C:0x20] = struct.pack(
        "<I", block_checksum(target["head"], bytes(body), bytes(tail))
    )
    encoded = scramble(bytes(body)) if target["flags"] else bytes(body)

    output = bytearray()
    for block in blocks:
        if block is target:
            output += target["head"] + encoded + bytes(tail)
        else:
            output += block["head"] + block["body"] + block["tail"]
    if len(output) != len(source):
        raise SystemExit(
            f"output size {len(output)} != source size {len(source)}"
        )

    check_blocks = parse_blocks(bytes(output))
    for index, block in enumerate(check_blocks):
        plain = descramble(block["body"]) if block["flags"] else block["body"]
        stored = struct.unpack_from("<I", block["tail"], 0x1C)[0]
        if block_checksum(block["head"], plain, block["tail"]) != stored:
            raise SystemExit(f"output block {index} checksum mismatch")

    output_digest = sha256(output)
    if output_digest != manifest["output"]["sha256"]:
        raise SystemExit(
            f"output SHA-256 mismatch: {output_digest} != "
            f"{manifest['output']['sha256']}"
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(output)
    print(f"changed bytes: {manifest['changed_bytes']} in "
          f"{manifest['segments']} segments")
    print("block checksums: 8/8")
    print(f"SHA-256: {output_digest}")
    print("RESULT: PASS")


if __name__ == "__main__":
    main()

