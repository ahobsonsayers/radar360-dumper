#!/usr/bin/env python3
import hashlib
import struct
from typing import NamedTuple

APP_DESC_MAGIC = 0xABCD5432
APP_DESC_OFFSET = 0x20
VERSION_OFFSET = APP_DESC_OFFSET + 16
PROJECT_NAME_OFFSET = APP_DESC_OFFSET + 48
PROJECT_NAME = b"radar21en"
MAX_SIZE = 0x500000


class ParsedImage(NamedTuple):
    version: str
    data: bytes


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def parse_image(data: bytes) -> ParsedImage:
    if len(data) > MAX_SIZE:
        fail(f"size {len(data)} exceeds {MAX_SIZE}")

    if len(data) < APP_DESC_OFFSET + 256:
        fail("image too short")

    if data[0] != 0xE9:
        fail(f"bad image magic 0x{data[0]:02x}")

    chip_id = struct.unpack_from("<H", data, 12)[0]

    if chip_id != 9:
        fail(f"chip id is {chip_id}, expected 9 (ESP32-S3)")

    magic = struct.unpack_from("<I", data, APP_DESC_OFFSET)[0]

    if magic != APP_DESC_MAGIC:
        fail(f"bad app descriptor magic 0x{magic:08x}")

    project_field = data[PROJECT_NAME_OFFSET : PROJECT_NAME_OFFSET + 32]

    if project_field != PROJECT_NAME.ljust(32, b"\0"):
        fail(f"project_name is not {PROJECT_NAME.decode()!r}")

    off = 24
    checksum = 0xEF

    for _ in range(data[1]):
        if off + 8 > len(data):
            fail("truncated segment table")

        length = struct.unpack_from("<I", data, off + 4)[0]
        start = off + 8
        end_seg = start + length

        if end_seg > len(data):
            fail("truncated segment")

        for value in data[start:end_seg]:
            checksum ^= value

        off = end_seg

    end = (off + 16) & ~15

    if len(data) < end + 32:
        fail("image too short for checksum and appended SHA-256")

    if data[end - 1] != checksum:
        fail(f"checksum 0x{data[end - 1]:02x} != expected 0x{checksum:02x}")

    if data[23] != 1:
        fail("missing appended SHA-256")

    expected_digest = hashlib.sha256(data[:end]).digest()
    actual_digest = data[end : end + 32]

    if actual_digest != expected_digest:
        fail("appended SHA-256 mismatch")

    image = data[: end + 32]
    version_field = data[VERSION_OFFSET : VERSION_OFFSET + 32]
    version_bytes = version_field.split(b"\0", 1)[0]
    version = version_bytes.decode(errors="replace")
    return ParsedImage(version, image)
