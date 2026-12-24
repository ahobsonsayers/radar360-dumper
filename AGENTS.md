# AGENTS.md

## Build and checks

- `task build` runs `pio run -e radar360-dumper`, patches `project_name=radar21en` with `scripts/patch_firmware.py`, then validates with `scripts/validate_dumper_firmware.py`.
- Upload only the patched `dist/dumper-firmware-radar21en.bin`. The stock updater rejects `.pio/build/radar360-dumper/firmware.bin` because its `project_name` is wrong.
- Requires `task` and `pio` on `PATH`, plus Python 3. There are no tests. `task validate-dumper-firmware` and `esptool image-info` are the validation steps.
- After changing patch or validation logic, cross-check the image with `esptool image-info` as well as `task validate-dumper-firmware`.

## Firmware invariants

- The dumper runs once from the other OTA slot and must never become the permanent boot image.
- Keep `verifyRollbackLater()` returning true. Never call `esp_ota_mark_app_valid_cancel_rollback()`, OTA write/erase APIs, or write the stock slot.
- At startup, call `esp_ota_set_boot_partition(other)` so power cycle boots the previously installed firmware again.
- Keep `WiFi.persistent(false)` before starting the AP so NVS is not touched.
- Read the other OTA slot only with `esp_partition_read`. Stream in 4 KB chunks and call `esp_task_wdt_reset()` each chunk.
- The device has no USB data port. The only entry is stock `POST /api/ota`.
- Keep it minimal. No pin code, no extra libraries beyond the Arduino core, and no permanent AP or stored credentials. The status screen is a direct-SPI draw with no display library.

## Layout and name coupling

- Firmware source is `src/main.cpp`. `scripts/*.py` use only the Python standard library.
- `Taskfile.yaml` owns common tasks: `build`, `validate-dumper-firmware`, `clean`, `upload-dumper-firmware`, `download-installed-firmware`, `validate-downloaded-firmware`. There is no `build.sh`.
- Taskfile env vars are `DUMPER_FIRMWARE`, `INSTALLED_FIRMWARE`, and `RADAR360_AP_IP`. `task upload-dumper-firmware` defaults to `RADAR360_AP_IP`; override with `RADAR360_IP=... task upload-dumper-firmware`.
- `installed-firmware-radar21en.bin` is hardcoded in `src/main.cpp` as the HTTP route and download filename. Keep `INSTALLED_FIRMWARE` in sync with it.
- `dumper-firmware-radar21en.bin` is hardcoded in `.github/workflows/build.yaml` artifact paths. Keep `DUMPER_FIRMWARE` in sync with it.
- `.pio/` and `dist/` are generated and gitignored.
- Keep references in the README `References` section. Do not recreate `REFERENCES.md`.
- Do not copy code from Team-Chopper or RadarMASH. The repo states it is independent code.
