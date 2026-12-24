# radar360-dumper

Temporary firmware for the GeekMagic Radar 360 (`radar21en`) that serves the firmware installed in the other OTA slot over Wi-Fi.

The stock updater writes it to the spare OTA slot. The dumper only reads the other slot, so the installed firmware is never overwritten. If the radar was running stock firmware, you get stock firmware. If it was running another firmware, you get that firmware instead. The dumper does not persist, and a power cycle boots the previously installed firmware again.

## Build

Requires [Task](https://taskfile.dev/), [PlatformIO](https://platformio.org/), and Python 3.

```bash
task build
```

This compiles the firmware, patches it to `project_name=radar21en`, and checks it. The result is `dist/dumper-firmware-radar21en.bin`.

## Upload

The radar must be reachable from your computer. Wait about a minute after it boots.

Upload defaults to the radar's AP address, `192.168.4.1`. Join the radar's setup AP if it has one, then run:

```bash
task upload
```

If the radar is on your home Wi-Fi instead, pass its Wi-Fi IP:

```bash
RADAR360_IP=192.168.1.50 task upload
```

Or export it once:

```bash
export RADAR360_IP=192.168.1.50
task upload
```

You can also upload manually. Change the address if the radar is on your Wi-Fi:

```bash
curl -H 'Content-Type: application/octet-stream' \
  --data-binary @dist/dumper-firmware-radar21en.bin \
  http://192.168.4.1/api/ota
```

Power-cycle the radar once. It boots into the dumper and starts an open Wi-Fi AP called `Radar360Dumper`.

## Download

Join `Radar360Dumper` from a laptop. Phones may refuse the open AP because it has no internet.

The dumper's AP address is `192.168.4.1`. Download the firmware:

```bash
task download
```

This saves `dist/installed-firmware-radar21en.bin`, the full 5 MiB OTA slot padded with `0xFF`. You can also open http://192.168.4.1/ in a browser or run:

```bash
mkdir -p dist
curl -o dist/installed-firmware-radar21en.bin http://192.168.4.1/installed-firmware-radar21en.bin
```

Power cycle the radar when you are done.

## References

Hardware, firmware, and boot details came from these Radar 360 projects:

- [Team-Chopper/radar360-firmware-mods](https://github.com/Team-Chopper/radar360-firmware-mods)
- [jamielovelock/RadarMASH](https://github.com/jamielovelock/RadarMASH)

This dumper is unaffiliated and unendorsed code. It is not copied from either project.
