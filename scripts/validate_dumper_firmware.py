#!/usr/bin/env python3
# Check a patched ESP image against the stock Radar 360 updater requirements.
import sys
from pathlib import Path

from esp_image import PROJECT_NAME, fail, parse_image


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} IMAGE.bin")

    path = Path(sys.argv[1])
    data = path.read_bytes()
    parsed = parse_image(data)

    if len(data) != len(parsed.data):
        fail(f"unexpected size {len(data)}, expected {len(parsed.data)}")

    print(
        f"OK: {path} size={len(data)} chip=ESP32-S3 project={PROJECT_NAME.decode()} version={parsed.version} checksum=ok sha256_ok"
    )


if __name__ == "__main__":
    main()
