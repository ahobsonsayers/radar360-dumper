#!/usr/bin/env python3
# Check a patched ESP image against the stock Radar 360 updater requirements.
import hashlib
import struct
import sys

APP_DESC_MAGIC = 0xABCD5432
APP_DESC_OFFSET = 0x20
PROJECT_NAME_OFFSET = APP_DESC_OFFSET + 48
PROJECT_NAME = b"radar21en"
MAX_SIZE = 0x500000


def fail(message):
    raise SystemExit(f"FAIL: {message}")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} IMAGE.bin")

    path = sys.argv[1]
    b = open(path, "rb").read()

    if len(b) > MAX_SIZE:
        fail(f"size {len(b)} exceeds {MAX_SIZE}")
    if len(b) < APP_DESC_OFFSET + 256:
        fail("image too short")
    if b[0] != 0xE9:
        fail(f"bad image magic 0x{b[0]:02x}")

    chip_id = struct.unpack_from("<H", b, 12)[0]
    if chip_id != 9:
        fail(f"chip id is {chip_id}, expected 9 (ESP32-S3)")

    magic = struct.unpack_from("<I", b, APP_DESC_OFFSET)[0]
    if magic != APP_DESC_MAGIC:
        fail(f"bad app descriptor magic 0x{magic:08x}")

    field = b[PROJECT_NAME_OFFSET : PROJECT_NAME_OFFSET + 32]
    if field != PROJECT_NAME.ljust(32, b"\0"):
        fail(f"project_name is not {PROJECT_NAME.decode()!r}")

    off = 24
    checksum = 0xEF
    for _ in range(b[1]):
        if off + 8 > len(b):
            fail("truncated segment table")
        length = struct.unpack_from("<I", b, off + 4)[0]
        start = off + 8
        end_seg = start + length
        if end_seg > len(b):
            fail("truncated segment")
        for value in b[start:end_seg]:
            checksum ^= value
        off = end_seg

    end = (off + 16) & ~15
    if len(b) < end:
        fail("image too short for checksum")
    if b[end - 1] != checksum:
        fail(f"checksum 0x{b[end-1]:02x} != expected 0x{checksum:02x}")

    if b[23] == 1:
        if len(b) != end + 32:
            fail(f"unexpected size {len(b)}, expected {end + 32}")
        digest = hashlib.sha256(b[:end]).digest()
        if b[end : end + 32] != digest:
            fail("appended SHA-256 mismatch")
    else:
        if len(b) != end:
            fail(f"unexpected size {len(b)}, expected {end}")

    version = b[APP_DESC_OFFSET + 16 : APP_DESC_OFFSET + 48]
    version = version.split(b"\0", 1)[0].decode(errors="replace")
    print(
        f"OK: {path} size={len(b)} chip=ESP32-S3 project={PROJECT_NAME.decode()} version={version} checksum=ok sha256_ok"
    )


if __name__ == "__main__":
    main()
