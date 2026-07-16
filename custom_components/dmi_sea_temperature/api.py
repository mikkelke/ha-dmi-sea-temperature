"""Minimal async client for DMI's open oceanObs API.

As of December 2025 the DMI open data APIs require no authentication.
See https://www.dmi.dk/friedata/dokumentation/authentication
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import aiohttp

from .const import OBSERVATIONS_URL, PARAMETER_WATER_TEMP, STATIONS_URL

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=30)


class DmiApiError(Exception):
    """Raised when the DMI API cannot be reached or returns an error."""


@dataclass(slots=True)
class Station:
    """An active DMI ocean station that measures water temperature."""

    station_id: str
    name: str
    latitude: float | None
    longitude: float | None


@dataclass(slots=True)
class Observation:
    """A single water temperature observation."""

    value: float
    observed: datetime
    station_id: str
    qc_status: str | None


def _parse_observed(raw: str) -> datetime:
    """Parse DMI's ISO-8601 UTC timestamp (e.g. 2026-07-16T14:00:00Z)."""
    return datetime.fromisoformat(raw.replace("Z", "+00:00"))


class DmiOceanObsApi:
    """Thin wrapper around the two endpoints this integration needs."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        try:
            async with self._session.get(
                url, params=params, timeout=REQUEST_TIMEOUT
            ) as resp:
                if resp.status != 200:
                    raise DmiApiError(f"DMI API returned HTTP {resp.status} for {url}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise DmiApiError(f"Error connecting to DMI API: {err}") from err

    async def async_get_water_temp_stations(self) -> list[Station]:
        """Return active stations that measure water temperature (tw)."""
        data = await self._get_json(
            STATIONS_URL, {"status": "Active", "limit": 1000}
        )
        stations: list[Station] = []
        for feature in data.get("features", []):
            props = feature.get("properties") or {}
            if PARAMETER_WATER_TEMP not in (props.get("parameterId") or []):
                continue
            coords = (feature.get("geometry") or {}).get("coordinates") or [None, None]
            stations.append(
                Station(
                    station_id=props["stationId"],
                    name=props.get("name") or props["stationId"],
                    longitude=coords[0],
                    latitude=coords[1],
                )
            )
        return stations

    async def async_get_latest_water_temp(
        self, station_id: str
    ) -> Observation | None:
        """Return the latest water temperature observation for a station.

        Returns None if the station has never reported water temperature.
        """
        data = await self._get_json(
            OBSERVATIONS_URL,
            {
                "stationId": station_id,
                "parameterId": PARAMETER_WATER_TEMP,
                "period": "latest",
            },
        )
        features = data.get("features") or []
        if not features:
            return None
        props = features[0].get("properties") or {}
        try:
            return Observation(
                value=float(props["value"]),
                observed=_parse_observed(props["observed"]),
                station_id=props.get("stationId", station_id),
                qc_status=props.get("qcStatus"),
            )
        except (KeyError, TypeError, ValueError) as err:
            raise DmiApiError(f"Unexpected observation payload: {props}") from err
