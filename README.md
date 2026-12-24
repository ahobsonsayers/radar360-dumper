# radar360-dumper

Temporary firmware for the GeekMagic Radar 360 (`radar21en`) that lets you download a copy of the firmware already installed on the radar over Wi-Fi.

Use it to back up the stock firmware before flashing something else, or to recover whatever firmware is installed.

> [!NOTE]
> GeekMagic now publishes official firmware binaries at [firmware.geekmagic.cc/radar360](https://firmware.geekmagic.cc/radar360/). Therefore this project is no longer really needed, but it was built as a bit of fun and might be useful to others.

## How it works

The radar has two OTA slots. One holds the firmware it normally runs. The other is spare and used for updates.

- Uploading this dumper writes it to the spare slot and reboots into it. The installed firmware stays untouched.
- The dumper starts an open Wi-Fi AP called `Radar360Dumper` at `192.168.4.1` and shows the network name and address on screen.
- Open `http://192.168.4.1/` or run `task download-installed-firmware` to download a full copy of the installed firmware.
- The dumper sets the next boot back to the installed slot. It saves nothing, so a power cycle boots the radar's usual firmware again.

## Requirements

- A GeekMagic Radar 360 (`radar21en`)
- [Task](https://taskfile.dev/), [PlatformIO](https://platformio.org/), and Python 3 to build

## Build

```bash
task build
```

This compiles the firmware, patches it to `project_name=radar21en`, and validates it. The output is `dist/dumper-firmware-radar21en.bin`.

## Upload

Make sure the radar is reachable from your computer and wait about a minute after it boots.

Join the radar's setup AP if it has one, then run:

```bash
task upload-dumper-firmware
```

If the radar is on your home Wi-Fi instead, pass its Wi-Fi IP:

```bash
RADAR360_IP=192.168.1.50 task upload-dumper-firmware
```

To upload manually, change the address below if the radar is on your Wi-Fi:

```bash
curl -H 'Content-Type: application/octet-stream' \
  --data-binary @dist/dumper-firmware-radar21en.bin \
  http://192.168.4.1/api/ota
```

The radar reboots into the dumper automatically, shows a basic info screen, and starts the `Radar360Dumper` AP.

## Download

Join `Radar360Dumper` from a laptop. Phones may refuse the open AP because it has no internet.

The dumper's address is `192.168.4.1`. Download the installed firmware:

```bash
task download-installed-firmware
```

This saves `dist/installed-firmware-radar21en.bin`, the full 5 MiB OTA slot padded with `0xFF`, and validates it.

To validate the file separately:

```bash
task validate-downloaded-firmware
```

Known stock image hashes live in `scripts/validate_downloaded_firmware.py`. The check prints the version and reports the hash as a match, a skip for an unknown version, or a mismatch.

You can also visit http://192.168.4.1/ in a browser or run:

```bash
mkdir -p dist
curl -f -o dist/installed-firmware-radar21en.bin \
  http://192.168.4.1/installed-firmware-radar21en.bin
```

Power cycle the radar when you are done to boot the installed firmware again.

## Acknowledgements

These resources were vital to putting this together.

- [Team-Chopper/radar360-firmware-mods](https://github.com/Team-Chopper/radar360-firmware-mods)
- [jamielovelock/RadarMASH](https://github.com/jamielovelock/RadarMASH)
