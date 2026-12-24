# radar360-dumper

Temporary firmware for the GeekMagic Radar 360 (`radar21en`) that serves the stock firmware from the other OTA slot over Wi-Fi.

The stock updater writes it to the spare OTA slot. The dumper only reads the stock slot, so your stock firmware is never overwritten. It does not persist, and a power cycle boots stock again.

## Build

Requires [Task](https://taskfile.dev/), [PlatformIO](https://platformio.org/), and Python 3.

```bash
task build
```

This compiles the firmware, patches it to `project_name=radar21en`, and checks it. The result is `radar360-dumper-radar21en.bin`.

## Upload

The radar must be on your Wi-Fi and reachable. Wait about a minute after it boots.

Pass the radar's IP address to the upload task:

```bash
task upload RADAR360_IP=192.168.1.50
```

Or export it once:

```bash
export RADAR360_IP=192.168.1.50
task upload
```

You can also upload manually:

```bash
curl -H 'Content-Type: application/octet-stream' \
  --data-binary @radar360-dumper-radar21en.bin \
  http://192.168.1.50/api/ota
```

The radar reboots into the dumper and starts an open Wi-Fi AP called `Radar360Dumper`.

## Download

Join `Radar360Dumper` from a laptop. Phones may refuse the open AP because it has no internet.

The dumper's AP address is `192.168.4.1`. Download the dump:

```bash
task download
```

This saves `stock-slot.bin`, the full 5 MiB OTA slot padded with `0xFF`. You can also open http://192.168.4.1/ in a browser or run:

```bash
curl -o stock-slot.bin http://192.168.4.1/stock.bin
```

Power cycle the radar when you are done.

## References

Hardware, firmware, and boot details came from these Radar 360 projects:

- [Team-Chopper/radar360-firmware-mods](https://github.com/Team-Chopper/radar360-firmware-mods)
- [jamielovelock/RadarMASH](https://github.com/jamielovelock/RadarMASH)

This dumper is unaffiliated and unendorsed code. It is not copied from either project.
