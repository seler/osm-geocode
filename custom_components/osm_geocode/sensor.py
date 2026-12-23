import logging
from datetime import timedelta

import voluptuous as vol
from homeassistant.components.sensor import PLATFORM_SCHEMA, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import template as templater
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_ICON,
    CONF_SCAN_INTERVAL,
    CONF_SOURCE,
    CONF_TEMPLATE,
    DEFAULT_ICON,
    DEFAULT_TEMPLATE,
    DOMAIN,
    MAX_SCAN_INTERVAL_SECONDS,
    MIN_SCAN_INTERVAL_SECONDS,
)
from .coordinator import OSMGeocodeCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORM_SCHEMA = PLATFORM_SCHEMA.extend(
    {
        vol.Required(CONF_SOURCE): cv.entity_id,
        vol.Required(CONF_NAME): cv.string,
        vol.Optional(CONF_TEMPLATE): cv.string,
        vol.Optional(CONF_ICON): cv.string,
        vol.Optional(CONF_SCAN_INTERVAL): vol.All(
            cv.time_period,
            vol.Clamp(
                min=timedelta(seconds=MIN_SCAN_INTERVAL_SECONDS),
                max=timedelta(seconds=MAX_SCAN_INTERVAL_SECONDS),
            ),
        ),
    }
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: OSMGeocodeCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([OSMGeocodeSensor(coordinator, entry)])


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    _LOGGER.warning(
        "Configuration of osm_geocode via YAML is deprecated and will be "
        "removed in a future version. Please use the UI to configure this "
        "integration"
    )
    import_data = dict(config)
    if CONF_SCAN_INTERVAL in config:
        import_data[CONF_SCAN_INTERVAL] = int(
            config[CONF_SCAN_INTERVAL].total_seconds()
        )
    hass.async_create_task(
        hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": "import"},
            data=import_data,
        )
    )


class OSMGeocodeSensor(CoordinatorEntity, SensorEntity):

    def __init__(
        self,
        coordinator: OSMGeocodeCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"osm_geocode_{entry.data[CONF_SOURCE]}"
        self._attr_name = entry.data.get(CONF_NAME)

    @property
    def native_value(self) -> str:
        template_str = (
            self._entry.options.get(CONF_TEMPLATE, "") or DEFAULT_TEMPLATE
        )
        return templater.Template(template_str, self.hass).async_render(
            self.coordinator.data
        )

    @property
    def icon(self) -> str:
        return self._entry.options.get(CONF_ICON, DEFAULT_ICON)

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.data
