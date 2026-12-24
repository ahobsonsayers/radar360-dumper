# radar360-dumper

Temporary firmware for the GeekMagic Radar 360 (`radar21en`). It serves the stock firmware from the other OTA slot over Wi-Fi so you can download it.

The stock updater writes it to the spare OTA slot. The dumper only reads the stock slot, so your stock firmware is never overwritten. The dumper does not persist. A power cycle boots stock again.

## Build

You need Task, PlatformIO, and Python 3.

```bash
task build
```

This writes `radar360-dumper-radar21en.bin`, patched to `project_name=radar21en` and checked before use.

## Upload

The radar must be on your Wi-Fi and reachable. Wait about a minute after it boots.

Set `RADAR360_IP` to the radar's IP address:

```bash
task upload RADAR360_IP=192.168.1.50
```

Or export it once:

```bash
export RADAR360_IP=192.168.1.50
task upload
```

Manual upload:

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

This saves `stock-slot.bin`, the full 5 MiB OTA slot with `0xFF` padding. You can also open http://192.168.4.1/ in a browser or run `curl -o stock-slot.bin http://192.168.4.1/stock.bin`.

Power cycle the radar when you are done.

## References

Hardware, firmware, and boot details came from these Radar 360 projects:

- [Team-Chopper/radar360-firmware-mods](https://github.com/Team-Chopper/radar360-firmware-mods)
- [jamielovelock/RadarMASH](https://github.com/jamielovelock/RadarMASH)

This dumper is unaffiliated and unendorsed code. It is not copied from either project.
