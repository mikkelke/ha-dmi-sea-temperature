# DMI Sea Temperature

[![CI](https://github.com/mikkelke/ha-dmi-sea-temperature/actions/workflows/ci.yml/badge.svg)](https://github.com/mikkelke/ha-dmi-sea-temperature/actions/workflows/ci.yml)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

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

### HACS (custom repository)

1. HACS → three-dot menu → *Custom repositories*
2. Add this repository URL, category **Integration**
3. Install **DMI Sea Temperature** and restart Home Assistant

### Manual

1. Copy `custom_components/dmi_sea_temperature` into your Home Assistant `config/custom_components/` folder
2. Restart Home Assistant

## Configuration

*Settings → Devices & Services → Add Integration → **DMI Sea Temperature***,
then pick your station (e.g. *Københavns Havn II (30334)*). Add the integration
again to track more stations.

## Notes on the data

DMI measures water temperature a couple of meters below the surface inside
harbors. Readings near ferry traffic can fluctuate; if you want a smoothed
value, add a [statistics](https://www.home-assistant.io/integrations/statistics/)
helper over the sensor with a 1-hour window.

Data: © Danmarks Meteorologiske Institut, [DMI open data](https://www.dmi.dk/frie-data),
subject to DMI's [terms of use](https://www.dmi.dk/friedata/dokumentation/terms-of-use).
