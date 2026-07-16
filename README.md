# DMI Sea Temperature

[![CI](https://github.com/mikkelke/ha-dmi-sea-temperature/actions/workflows/ci.yml/badge.svg)](https://github.com/mikkelke/ha-dmi-sea-temperature/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/mikkelke/ha-dmi-sea-temperature)](https://github.com/mikkelke/ha-dmi-sea-temperature/releases)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/mikkelke/ha-dmi-sea-temperature/main/custom_components/dmi_sea_temperature/brand/icon.png" alt="DMI Sea Temperature icon" width="96" align="right">

Home Assistant custom integration that provides **measured** sea water temperature
from the Danish Meteorological Institute's (DMI) open oceanObs API — real in-water
readings from DMI's ~40 harbor stations across Denmark, updated every 10 minutes.

Unlike satellite-based sources (which estimate offshore surface temperature and
blend in historical averages), this is the same instrument data DMI itself
publishes, so it matches what swimmers actually experience at the coast.

## Features

- UI-based setup — no YAML, no API key (DMI's open data API is keyless since December 2025)
- Station picker listing every active DMI station that measures water temperature
- Rejects stations that have silently stopped reporting (some have)
- One temperature sensor per station with `observed` timestamp, station id, and QC status as attributes
- Sensor turns unavailable if the newest observation is older than 6 hours
- Polls on DMI's actual 10-minute publication cycle, per DMI fair-use guidelines
- English and Danish translations

## Installation

### HACS (recommended)

[![Open your Home Assistant instance and open this repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mikkelke&repository=ha-dmi-sea-temperature&category=integration)

1. Click the button above — or, in HACS, open the three-dot menu → *Custom repositories* and add
   `https://github.com/mikkelke/ha-dmi-sea-temperature` with category **Integration**.
2. Download **DMI Sea Temperature**.
3. Restart Home Assistant.

Updates show up in HACS like any other integration.

### Manual

1. Download the [latest release](https://github.com/mikkelke/ha-dmi-sea-temperature/releases/latest)
   and copy `custom_components/dmi_sea_temperature` into your Home Assistant
   `config/custom_components/` folder.
2. Restart Home Assistant.

## Configuration

Configuration is done entirely through the Home Assistant UI.

[![Open your Home Assistant instance and start setting up this integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=dmi_sea_temperature)

1. Go to **Settings → Devices & Services**.
2. Click **Add Integration** and search for **DMI Sea Temperature**.
3. **Select your station**: pick the DMI measuring station from the dropdown,
   e.g. *Københavns Havn II (30334)*. Only active stations that measure water
   temperature are listed, and stations whose latest reading is days old are
   rejected with a `station_stale` error.
4. Click **Submit**.

Add the integration again to track more stations — each station becomes its own
device with its own sensor.

## Entities

One sensor per configured station, named after the station:

| Entity | Example | Description |
| --- | --- | --- |
| `sensor.<station>_water_temperature` | `sensor.kobenhavns_havn_ii_water_temperature` | Latest measured water temperature (°C) |

### Attributes

| Attribute | Description |
| --- | --- |
| `observed` | UTC timestamp of the measurement |
| `station_id` | DMI station id |
| `qc_status` | DMI's quality-control flag for the observation |

The sensor becomes `unavailable` if the newest observation is older than 6 hours,
so a silently dead station never shows a stale temperature as current.

## Notes on the data

DMI measures water temperature a couple of meters below the surface inside
harbors. Readings near ferry traffic can fluctuate; if you want a smoothed
value, add a [statistics](https://www.home-assistant.io/integrations/statistics/)
helper over the sensor with a 1-hour window.

Data: © Danmarks Meteorologiske Institut, [DMI open data](https://www.dmi.dk/frie-data),
subject to DMI's [terms of use](https://www.dmi.dk/friedata/dokumentation/terms-of-use).
The DMI crown logo is the property of DMI and is used here to identify the data source.

## Reporting issues

Found a bug or a station behaving oddly? [Open an issue](https://github.com/mikkelke/ha-dmi-sea-temperature/issues)
with the station id and, if possible, the relevant lines from your Home Assistant log.
