"""Tests for the DMI Sea Temperature integration."""

from datetime import datetime, timedelta, timezone
import re

from aioresponses import aioresponses
import pytest

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.dmi_sea_temperature.const import (
    CONF_STATION_ID,
    CONF_STATION_NAME,
    DOMAIN,
    OBSERVATIONS_URL,
    STATIONS_URL,
)

STATIONS_URL_RE = re.compile(re.escape(STATIONS_URL) + r"(\?.*)?$")
OBS_URL_RE = re.compile(re.escape(OBSERVATIONS_URL) + r"(\?.*)?$")


def _station_feature(station_id: str, name: str, params: list[str]):
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [12.5997, 55.6894]},
        "properties": {
            "stationId": station_id,
            "name": name,
            "parameterId": params,
            "status": "Active",
        },
    }


def _obs_payload(station_id: str, value: float, observed: datetime):
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [12.5997, 55.6894]},
                "properties": {
                    "stationId": station_id,
                    "parameterId": "tw",
                    "value": value,
                    "observed": observed.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "qcStatus": "auto",
                },
            }
        ],
    }


STATIONS_PAYLOAD = {
    "type": "FeatureCollection",
    "features": [
        _station_feature("30334", "Københavns Havn II", ["tw", "sealev_dvr"]),
        _station_feature("30363", "Dragør Havn II", ["tw"]),
        _station_feature("99999", "No Temp Havn", ["sealev_dvr"]),
    ],
}


@pytest.fixture
def mock_api():
    with aioresponses() as m:
        yield m


async def test_config_flow_creates_entry(hass: HomeAssistant, mock_api) -> None:
    """Full happy path: pick a station, entry created, sensor works."""
    now = datetime.now(timezone.utc)
    mock_api.get(STATIONS_URL_RE, payload=STATIONS_PAYLOAD)
    # config flow freshness check + coordinator first refresh
    mock_api.get(OBS_URL_RE, payload=_obs_payload("30334", 21.2, now), repeat=True)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION_ID: "30334"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Københavns Havn II"
    assert result["data"] == {
        CONF_STATION_ID: "30334",
        CONF_STATION_NAME: "Københavns Havn II",
    }
    await hass.async_block_till_done()

    state = hass.states.get("sensor.kobenhavns_havn_ii_water_temperature")
    assert state is not None
    assert float(state.state) == 21.2
    assert state.attributes["station_id"] == "30334"
    assert state.attributes["qc_status"] == "auto"


async def test_config_flow_rejects_stale_station(
    hass: HomeAssistant, mock_api
) -> None:
    """A station whose last reading is years old shows an error."""
    stale = datetime.now(timezone.utc) - timedelta(days=900)
    mock_api.get(STATIONS_URL_RE, payload=STATIONS_PAYLOAD)
    mock_api.get(OBS_URL_RE, payload=_obs_payload("30334", 5.4, stale))

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION_ID: "30334"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "station_stale"}


async def test_config_flow_cannot_connect(hass: HomeAssistant, mock_api) -> None:
    """API down during station listing aborts the flow."""
    mock_api.get(STATIONS_URL_RE, status=503)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "cannot_connect"


async def test_duplicate_station_aborts(hass: HomeAssistant, mock_api) -> None:
    """Adding the same station twice aborts."""
    now = datetime.now(timezone.utc)
    MockConfigEntry(
        domain=DOMAIN,
        unique_id="30334",
        data={CONF_STATION_ID: "30334", CONF_STATION_NAME: "Københavns Havn II"},
    ).add_to_hass(hass)

    mock_api.get(STATIONS_URL_RE, payload=STATIONS_PAYLOAD)
    mock_api.get(OBS_URL_RE, payload=_obs_payload("30334", 21.2, now), repeat=True)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION_ID: "30334"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_sensor_unavailable_when_data_old(
    hass: HomeAssistant, mock_api
) -> None:
    """Sensor goes unavailable if newest observation exceeds MAX_OBSERVATION_AGE."""
    old = datetime.now(timezone.utc) - timedelta(hours=12)
    mock_api.get(OBS_URL_RE, payload=_obs_payload("30334", 18.0, old), repeat=True)

    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="30334",
        data={CONF_STATION_ID: "30334", CONF_STATION_NAME: "Københavns Havn II"},
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.kobenhavns_havn_ii_water_temperature")
    assert state is not None
    assert state.state == "unavailable"


async def test_setup_and_unload_entry(hass: HomeAssistant, mock_api) -> None:
    """Entry sets up and unloads cleanly."""
    now = datetime.now(timezone.utc)
    mock_api.get(OBS_URL_RE, payload=_obs_payload("30363", 19.3, now), repeat=True)

    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="30363",
        data={CONF_STATION_ID: "30363", CONF_STATION_NAME: "Dragør Havn II"},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.dragor_havn_ii_water_temperature")
    assert state is not None
    assert float(state.state) == 19.3

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.dragor_havn_ii_water_temperature").state == "unavailable"
