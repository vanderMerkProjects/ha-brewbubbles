# Brew Bubbles — Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![HA minimum version](https://img.shields.io/badge/Home%20Assistant-%3E%3D2024.6-blue.svg)](https://www.home-assistant.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Validate](https://github.com/vandermerkprojects/ha-brewbubbles/actions/workflows/validate.yml/badge.svg)](https://github.com/vandermerkprojects/ha-brewbubbles/actions/workflows/validate.yml)
[![Hassfest](https://github.com/vandermerkprojects/ha-brewbubbles/actions/workflows/hassfest.yml/badge.svg)](https://github.com/vandermerkprojects/ha-brewbubbles/actions/workflows/hassfest.yml)
[![Lint](https://github.com/vandermerkprojects/ha-brewbubbles/actions/workflows/lint.yml/badge.svg)](https://github.com/vandermerkprojects/ha-brewbubbles/actions/workflows/lint.yml)

> **Running the ESPHome firmware?** Boards flashed with [brew-bubbles-esphome](https://github.com/vanderMerkProjects/brew-bubbles-esphome), the ESPHome firmware for Brew Bubbles, don't need this integration. Add them through Home Assistant's built-in ESPHome integration instead; see [Boards running the ESPHome firmware](#boards-running-the-esphome-firmware).

Custom integration for the [Brew Bubbles](https://github.com/lbussy/brew-bubbles) fermentation activity monitor by Lee Bussy. Exposes a Brew Bubbles device running the original 2.x firmware as a fully featured Home Assistant device with sensors, a temperature-unit selector, and OTA firmware updates — no YAML required.

---

## Features

| Entity | Type | Description |
|--------|------|-------------|
| Bubbles per Minute | Sensor | Real-time fermentation activity (bubbles/min) |
| Vessel Temperature | Sensor | Wort temperature from the onboard DS18B20 probe |
| Ambient Temperature | Sensor | Ambient temperature from the secondary DS18B20 probe |
| Temperature Unit | Select (config) | Switch the device between °C and °F |
| Firmware | Update | Shows installed vs. latest firmware; triggers OTA |

- Polls the device every **60 seconds** for live sensor data
- Checks for firmware updates every **6 hours**
- Device diagnostics available under Settings → Devices & Services
- Reconfigure the device address at any time without removing the integration

---

## Boards running the ESPHome firmware

This integration talks to the HTTP API of the Brew Bubbles 2.x firmware; 2.2.3 is its final release. Boards flashed with the [Brew Bubbles ESPHome configuration](https://github.com/vanderMerkProjects/brew-bubbles-esphome/tree/main/esphome) don't have that API. Home Assistant adds them through its built-in **ESPHome** integration, which covers everything this integration provides:

| This integration | ESPHome firmware |
|------------------|------------------|
| Bubbles per Minute | Bubbles per Minute (same 15-reading average, `bubbles/min`) |
| Vessel / Ambient Temperature | Vessel / Ambient Temperature (°C) |
| Temperature Unit select | Not needed: Home Assistant converts °C to your unit system or a per-entity unit |
| Firmware update entity | ESPHome update entities, when the ESPHome Device Builder add-on manages the board |
| — | Bubbles per Minute (last minute), Total Bubbles, temperature offsets, Wi-Fi signal, restart button |

When you move a board to ESPHome:

- Delete its entry here, then rename the new ESPHome entities to the old entity IDs. History and automations that refer to those entity IDs carry on.
- Automations that use device triggers, conditions or actions refer to the old device and need to be pointed at the new ESPHome device.
- The Temperature Unit select has no ESPHome counterpart. Update or remove automations that use it.
- The replacement firmware update entity exists only when the ESPHome Device Builder add-on manages the board, and Home Assistant 2024.7 and later create it disabled. Enable it if it is disabled, then rename it to the old entity ID, so automations that use the old update entity keep working.

If you try to add an ESPHome board here, setup stops with an "unexpected response" error. A board with no web server on port 80 gives a "failed to connect" error instead.

---

## Requirements

- Home Assistant **2024.6** or later
- A Brew Bubbles device running the original 2.x firmware on your local network (for the ESPHome firmware, see [above](#boards-running-the-esphome-firmware))
- The device must be reachable from the HA host by IP address or hostname

---

## Installation

### Via HACS (recommended)

1. Open **HACS → Integrations → ⋮ → Custom repositories**
2. Add `https://github.com/vandermerkprojects/ha-brewbubbles` and choose category **Integration**
3. Click **Download** and restart Home Assistant
4. Go to **Settings → Devices & Services → Add Integration** and search for *Brew Bubbles*

### Manual

1. Copy the `custom_components/brewbubbles/` folder into your HA `config/custom_components/` directory
2. Restart Home Assistant
3. Go to **Settings → Devices & Services → Add Integration** and search for *Brew Bubbles*

---

## Configuration

The integration is fully UI-driven. When adding it you will be asked for:

| Field | Description |
|-------|-------------|
| Host | IP address or hostname of your Brew Bubbles device (e.g. `192.168.1.50` or `brewbubbles.local`) |

No YAML configuration is required. To update the device address later, go to **Settings → Devices & Services → Brew Bubbles → ⋮ → Reconfigure**.

---

## Sensors

### Bubbles per Minute (BPM)

Reports the device's bubbles-per-minute value, the average of its last 15 one-minute readings, polled every 60 seconds. For long-term trend analysis consider pairing this with a [Statistics sensor](https://www.home-assistant.io/integrations/statistics/) or smoothing in Grafana / InfluxDB.

### Vessel & Ambient Temperature

Reads the DS18B20 probes attached to the Brew Bubbles unit. If a probe is disconnected or faulty, the device returns −127 °C — this integration marks the sensor as **unavailable** rather than reporting the error value.

Temperature units (°C / °F) follow the device setting and can be changed via the **Temperature Unit** select entity.

---

## Firmware updates

When a newer Brew Bubbles firmware is published to [GitHub Releases](https://github.com/lbussy/brew-bubbles/releases), the **Firmware** update entity will indicate an update is available. 2.2.3 is the final upstream release, so a device on 2.2.3 shows as up to date. Triggering the install from HA sends an OTA request to the device — the device downloads and flashes the new firmware automatically.

> **Note:** The device must have internet access for the OTA download to succeed.

---

## Diagnostics

To help troubleshoot unexpected behaviour:

**Settings → Devices & Services → Brew Bubbles → your device → Download Diagnostics**

This downloads a JSON snapshot of the raw API data. Device address fields are automatically redacted before download.

---

## Enabling debug logging

Add the following to your `configuration.yaml` and restart:

```yaml
logger:
  default: warning
  logs:
    custom_components.brewbubbles: debug
```

---

## Contributing

Bug reports and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for details.
