#!/usr/bin/env python3
import hashlib
import sys
from pathlib import Path

from esp_image import fail, parse_image

KNOWN_IMAGE_SHA256: dict[str, str] = {
    "0.4.41": "6e9ef775c418b348305d33c68446f81ed5e22993bd40592df17cef472cce8382",
    "0.4.42": "ff6e72cbba0dfa6c8e664151815601a680de2f1d92706236f9a822169e6fb079",
}


def validate(path: Path) -> None:
    data = path.read_bytes()
    parsed = parse_image(data)
    padding = data[len(parsed.data) :]

    if padding.count(0xFF) != len(padding):
        fail("non-0xFF data after image")

    image_hash = hashlib.sha256(parsed.data).hexdigest()
    known_hash = KNOWN_IMAGE_SHA256.get(parsed.version)

    if known_hash is None:
        hash_status = "skipped"
    elif known_hash == image_hash:
        hash_status = "match"
    else:
        hash_status = "mismatch"

    print("Downloaded firmware validated")
    print(f"version: {parsed.version}")
    print(f"hash: {hash_status}")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} IMAGE.bin")

    validate(Path(sys.argv[1]))


if __name__ == "__main__":
    main()
