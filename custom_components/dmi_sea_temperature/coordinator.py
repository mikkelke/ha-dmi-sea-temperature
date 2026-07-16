"""DataUpdateCoordinator for DMI Sea Temperature."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DmiApiError, DmiOceanObsApi, Observation
from .const import CONF_STATION_ID, DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

type DmiSeaTempConfigEntry = ConfigEntry[DmiSeaTempCoordinator]


class DmiSeaTempCoordinator(DataUpdateCoordinator[Observation]):
    """Polls the latest water temperature for one station."""

    config_entry: DmiSeaTempConfigEntry

    def __init__(
        self, hass: HomeAssistant, config_entry: DmiSeaTempConfigEntry
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.api = DmiOceanObsApi(async_get_clientsession(hass))
        self.station_id: str = config_entry.data[CONF_STATION_ID]

    async def _async_update_data(self) -> Observation:
        try:
            observation = await self.api.async_get_latest_water_temp(self.station_id)
        except DmiApiError as err:
            raise UpdateFailed(str(err)) from err
        if observation is None:
            raise UpdateFailed(
                f"Station {self.station_id} returned no water temperature data"
            )
        return observation
