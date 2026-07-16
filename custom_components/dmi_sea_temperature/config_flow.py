"""Config flow for DMI Sea Temperature."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import DmiApiError, DmiOceanObsApi, Station
from .const import (
    CONF_STATION_ID,
    CONF_STATION_NAME,
    DOMAIN,
    STALE_STATION_CUTOFF,
)


class DmiSeaTempConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow: pick a DMI station that measures water temperature."""

    VERSION = 1

    def __init__(self) -> None:
        self._stations: dict[str, Station] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Let the user pick a station."""
        errors: dict[str, str] = {}
        api = DmiOceanObsApi(async_get_clientsession(self.hass))

        if not self._stations:
            try:
                stations = await api.async_get_water_temp_stations()
            except DmiApiError:
                return self.async_abort(reason="cannot_connect")
            if not stations:
                return self.async_abort(reason="no_stations")
            self._stations = {s.station_id: s for s in stations}

        if user_input is not None:
            station = self._stations[user_input[CONF_STATION_ID]]

            await self.async_set_unique_id(station.station_id)
            self._abort_if_unique_id_configured()

            # Reject stations that have silently stopped reporting
            # (e.g. Københavns Havn 30336, dormant since 2023).
            try:
                observation = await api.async_get_latest_water_temp(
                    station.station_id
                )
            except DmiApiError:
                errors["base"] = "cannot_connect"
            else:
                now = datetime.now(timezone.utc)
                if (
                    observation is None
                    or now - observation.observed > STALE_STATION_CUTOFF
                ):
                    errors["base"] = "station_stale"
                else:
                    return self.async_create_entry(
                        title=station.name,
                        data={
                            CONF_STATION_ID: station.station_id,
                            CONF_STATION_NAME: station.name,
                        },
                    )

        options = [
            SelectOptionDict(value=s.station_id, label=f"{s.name} ({s.station_id})")
            for s in sorted(self._stations.values(), key=lambda s: s.name)
        ]
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_STATION_ID): SelectSelector(
                        SelectSelectorConfig(
                            options=options,
                            mode=SelectSelectorMode.DROPDOWN,
                            sort=False,
                        )
                    )
                }
            ),
            errors=errors,
        )
