# Zehnder Q controls

ESP32 firmware (ESPHome) that listens to a **Zehnder ComfoAir Q450/Q600** ventilation unit on its
ComfoNet CAN bus and adds control behaviour the unit does not have on its own. **Three systems are
maintained here** (UC1, UC2 and UC3), each on its own board and each built from its own top-level file.
Two more files are in the repository but are not maintained systems: a bench test and a paused development project.

| System | Top-level file | What it does | Hardware |
|---|---|---|---|
| **UC1 - free-cooling dampers** | `FreeCoolingDampers.yaml` | Output **10 V while the Q runs at fan level 3, 0 V otherwise**, to open/close Lindab UltraLink FTCU dampers. Default (boot, no data, no CAN) is closed. | AtomS3**R** + Mini CAN Unit + GP8413 DAC, status screen |
| **UC2 - humidity boost** | `HumidityBoost.yaml` | When the Q starts overruling for humidity, **force a timed boost to fan level 3** (default 300 s) and repeat while the Q is still overruling. The Q returns itself to Auto when the timer ends. | plain AtomS3 + Mini CAN Unit, status screen |
| **UC3 - flow-proportional dampers** | `FlowProportionalDampers.yaml` | Output follows the Q's airflow demand (PDO 226): **0 V at level 2, 10 V at level 3, linear in between** (humidity modulation, boost and manual High included). | AtomS3**R** + Mini CAN Unit + GP8413 DAC, status screen |
| *Bench test (not a system)* | `dac_sweep_test.yaml` | Steps the DAC from 0 to 10 V in 1 V steps (4 s each) to check the DAC and your meter. Replaces UC1 on the board. | AtomS3R + GP8413 |
| *Development, paused (not a system)* | `ZehnderQAdaptor.yaml` | Impersonates the Zehnder *Option Box* to inject 0-10 V analogue inputs. **Paused**, not for production. | AtomS3R + Mini CAN + DAC |

> **AtomS3 and AtomS3R are different boards** with different display pins and backlight. UC1 and UC3 are
> built for the S3**R**, UC2 for the plain S3. Identify a board before flashing it:
> [docs/hardware-and-pitfalls.md](docs/hardware-and-pitfalls.md#which-board-is-this).

## Documentation

- [docs/build-flash-recover.md](docs/build-flash-recover.md) - **start here to rebuild**: tools, first flash, updates, WiFi recovery, restoring stock firmware
- [docs/uc1-dampers.md](docs/uc1-dampers.md) - UC1 behaviour, entities, what to check on site
- [docs/uc3-flow-proportional.md](docs/uc3-flow-proportional.md) - UC3 behaviour, the PDO 226 evidence, settings
- [docs/uc2-humidity-boost.md](docs/uc2-humidity-boost.md) - UC2 behaviour, the evidence behind it, safeguards, known limits
- [docs/hardware-and-pitfalls.md](docs/hardware-and-pitfalls.md) - wiring, pins, boards, and the mistakes already made (read before debugging hardware)
- [docs/din-rail-mount.md](docs/din-rail-mount.md) - 3D-printed DIN-rail plate for the DAC2, Mini CAN and AtomS3R stack (STL + generator in `mounts/`)
- [docs/q-protocol-notes.md](docs/q-protocol-notes.md) - CAN/PDO findings reverse-engineered from live captures

## Repository layout

```
FreeCoolingDampers.yaml (UC1), HumidityBoost.yaml (UC2),
FlowProportionalDampers.yaml (UC3)                                  one top-level file per maintained system
dac_sweep_test.yaml, ZehnderQAdaptor.yaml                           bench test, and the paused development project
base_local.yml, canbus_local.yml                                    shared core (CAN decoding, requests)
analogue_inputs_local.yml, dac_local.yml, impersonation_local.yml   optional shared parts
uc1_*.yml, uc2_*.yml, uc3_*.yml                                     the three behaviours + their status screens
display_atoms3_*.yml, display_atoms3r_*.yml                         screen drivers for each board type
documentation_local.yml                                             adds the "Documentation" entry on every device
components/zehnder_comfoair_q/                                      our modified copy of the upstream CAN component
components/gp8413/                                                  DAC driver (DFRobot GP8413, 15-bit, I2C 0x59)
mounts/                                                             printable parts for the control box (DIN-rail carrier, wire retainer, drill guide, lid labels), STL + generators
tools/record_states.py                                              passive CSV recorder of a device's entities
upstream/                                                           git submodule: yoziru/esphome-zehnder-comfoair, pinned
fonts/                                                              DejaVu Sans Mono (screen text)
secrets.example.yaml                                                copy to secrets.yaml and fill in (never committed)
```

## Quick start

```bash
git clone --recurse-submodules https://github.com/rodwilliams/zehnder-q-controls.git
cd zehnder-q-controls
cp secrets.example.yaml secrets.yaml      # then edit it
python3 -m venv .venv && .venv/bin/pip install esphome==2025.7.5
.venv/bin/esphome compile HumidityBoost.yaml
```

ESPHome is pinned to **2025.7.5**; newer versions changed APIs these files use (see build doc).
Full procedure, including the first USB flash, in [docs/build-flash-recover.md](docs/build-flash-recover.md).

## Security notes

- `secrets.yaml` holds the WiFi login, fallback-hotspot password, API key and OTA password. It is
  excluded by `.gitignore` - **never commit it**.
- **The OTA password in the current deployment is empty** (as in the upstream example), so anyone on
  the same WiFi network can reflash a board. Set `ota_password` before a deployment on a shared network.
  How secrets, the OTA password and USB recovery work: [docs/build-flash-recover.md](docs/build-flash-recover.md#secrets-and-wireless-ota-updates).
- The device web page has no login. To limit exposure the control projects try WiFi for 45 s at boot and
  **switch it off if there is no network**; hold the screen button ~2.5 s for a 15-minute service window
  ([WiFi policy](docs/build-flash-recover.md#wifi-policy-join-at-boot-otherwise-off)).

## Credits and licence

Derived from [yoziru/esphome-zehnder-comfoair](https://github.com/yoziru/esphome-zehnder-comfoair)
(GPL-3.0), which in turn builds on the Zehnder ComfoNet protocol work in
[michaelarnauts/aiocomfoconnect](https://github.com/michaelarnauts/aiocomfoconnect). This repository is
therefore licensed **GPL-3.0** - see [LICENSE](LICENSE) and [NOTICE](NOTICE).
