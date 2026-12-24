#!/usr/bin/env python3
# Patch a built ESP image to project_name=radar21en and fix its checksum and SHA-256.
import hashlib
import struct
import sys

APP_DESC_MAGIC = 0xABCD5432
APP_DESC_OFFSET = 0x20
VERSION_OFFSET = APP_DESC_OFFSET + 16
PROJECT_NAME_OFFSET = APP_DESC_OFFSET + 48
PROJECT_NAME = b"radar21en"
VERSION = b"radar360-dumper-1"


def main():
    if len(sys.argv) != 3:
        raise SystemExit(f"usage: {sys.argv[0]} FIRMWARE.bin OUTPUT.bin")

    src, dst = sys.argv[1], sys.argv[2]
    b = bytearray(open(src, "rb").read())

    if len(b) < APP_DESC_OFFSET + 256:
        raise SystemExit("image too short")
    if b[0] != 0xE9:
        raise SystemExit(f"bad image magic: 0x{b[0]:02x}")
    magic = struct.unpack_from("<I", b, APP_DESC_OFFSET)[0]
    if magic != APP_DESC_MAGIC:
        raise SystemExit(f"bad app descriptor magic: 0x{magic:08x}")

    b[VERSION_OFFSET : VERSION_OFFSET + 32] = VERSION.ljust(32, b"\0")
    b[PROJECT_NAME_OFFSET : PROJECT_NAME_OFFSET + 32] = PROJECT_NAME.ljust(
        32, b"\0"
    )

    off = 24
    checksum = 0xEF
    for _ in range(b[1]):
        if off + 8 > len(b):
            raise SystemExit("truncated segment table")
        length = struct.unpack_from("<I", b, off + 4)[0]
        start = off + 8
        end_seg = start + length
        if end_seg > len(b):
            raise SystemExit("truncated segment")
        for value in b[start:end_seg]:
            checksum ^= value
        off = end_seg

    end = (off + 16) & ~15
    if len(b) < end:
        raise SystemExit("image too short for checksum")
    b[end - 1] = checksum

    if b[23] == 1:
        if len(b) < end + 32:
            raise SystemExit("image too short for appended SHA-256")
        b[end : end + 32] = hashlib.sha256(b[:end]).digest()
        b = b[: end + 32]
    else:
        b = b[:end]

    with open(dst, "wb") as f:
        f.write(b)
    print(f"wrote {dst}: {len(b)} bytes")


if __name__ == "__main__":
    main()
