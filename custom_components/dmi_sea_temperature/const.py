"""Constants for the DMI Sea Temperature integration."""

from datetime import timedelta

DOMAIN = "dmi_sea_temperature"

API_BASE = "https://opendataapi.dmi.dk/v2/oceanObs"
STATIONS_URL = f"{API_BASE}/collections/station/items"
OBSERVATIONS_URL = f"{API_BASE}/collections/observation/items"

PARAMETER_WATER_TEMP = "tw"

CONF_STATION_ID = "station_id"
CONF_STATION_NAME = "station_name"

# DMI publishes new observations every 10 minutes. Per DMI's fair-use
# guidelines we poll on the data's actual update cycle, no faster.
UPDATE_INTERVAL = timedelta(minutes=10)

# If the newest observation is older than this, the sensor is marked
# unavailable (some stations silently stop reporting).
MAX_OBSERVATION_AGE = timedelta(hours=6)

# Stations whose latest reading is older than this are hidden from the
# station picker during setup.
STALE_STATION_CUTOFF = timedelta(days=2)

ATTR_OBSERVED = "observed"
ATTR_STATION_ID = "station_id"
ATTR_QC_STATUS = "qc_status"
