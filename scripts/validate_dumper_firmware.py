#!/usr/bin/env python3
# Check a patched ESP image against the stock Radar 360 updater requirements.
import sys
from pathlib import Path

from esp_image import fail, parse_image


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} IMAGE.bin")

    path = Path(sys.argv[1])
    data = path.read_bytes()
    parsed = parse_image(data)

    if len(data) != len(parsed.data):
        fail(f"unexpected size {len(data)}, expected {len(parsed.data)}")

    print("Dumper firmware validated")


if __name__ == "__main__":
    main()
