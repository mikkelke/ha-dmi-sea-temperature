"""Sensor platform for DMI Sea Temperature."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import (
    ATTR_OBSERVED,
    ATTR_QC_STATUS,
    ATTR_STATION_ID,
    CONF_STATION_NAME,
    DOMAIN,
    MAX_OBSERVATION_AGE,
)
from .coordinator import DmiSeaTempConfigEntry, DmiSeaTempCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DmiSeaTempConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor from a config entry."""
    async_add_entities([DmiSeaTemperatureSensor(entry.runtime_data, entry)])


class DmiSeaTemperatureSensor(
    CoordinatorEntity[DmiSeaTempCoordinator], SensorEntity
):
    """Latest measured water temperature at a DMI station."""

    _attr_has_entity_name = True
    _attr_translation_key = "water_temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1
    _attr_attribution = "Data from the Danish Meteorological Institute (DMI)"

    def __init__(
        self, coordinator: DmiSeaTempCoordinator, entry: DmiSeaTempConfigEntry
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_water_temperature"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.station_id)},
            name=entry.data[CONF_STATION_NAME],
            manufacturer="Danmarks Meteorologiske Institut",
            model="Ocean observation station",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://www.dmi.dk/havtemperatur",
        )

    @property
    def available(self) -> bool:
        """Unavailable when the newest observation is too old."""
        if not super().available or self.coordinator.data is None:
            return False
        age = dt_util.utcnow() - self.coordinator.data.observed
        return age <= MAX_OBSERVATION_AGE

    @property
    def native_value(self) -> float | None:
        """Return the water temperature in °C."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.value

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Expose the observation time and QC status."""
        if self.coordinator.data is None:
            return None
        return {
            ATTR_OBSERVED: self.coordinator.data.observed.isoformat(),
            ATTR_STATION_ID: self.coordinator.data.station_id,
            ATTR_QC_STATUS: self.coordinator.data.qc_status,
        }
