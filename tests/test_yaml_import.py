from datetime import timedelta
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.osm_geocode.const import DOMAIN


@pytest.fixture
def setup_yaml_sensor(hass: HomeAssistant, flat_address, set_tracker_coordinates):
    async def setup(**options):
        set_tracker_coordinates()
        with patch(
            "custom_components.osm_geocode.coordinator.get_address",
            return_value=flat_address,
        ):
            await async_setup_component(
                hass,
                "sensor",
                {
                    "sensor": {
                        "platform": DOMAIN,
                        "name": "Yaml Geocode",
                        "source": "device_tracker.test",
                        **options,
                    }
                },
            )
            await hass.async_block_till_done()

    return setup


async def test_yaml_scan_interval_is_imported_as_seconds(
    hass: HomeAssistant, setup_yaml_sensor
):
    await setup_yaml_sensor(scan_interval=300)

    [entry] = hass.config_entries.async_entries(DOMAIN)
    assert entry.state is ConfigEntryState.LOADED
    assert entry.options["scan_interval"] == 300
    coordinator = hass.data[DOMAIN][entry.entry_id]
    assert coordinator.update_interval == timedelta(seconds=300)


@pytest.mark.parametrize(
    ("yaml_seconds", "imported_seconds"),
    [(0, 10), (0.5, 10), (9, 10), (10, 10), (3600, 3600), (3601, 3600)],
)
async def test_yaml_scan_interval_is_clamped_to_options_form_limits(
    hass: HomeAssistant, setup_yaml_sensor, yaml_seconds, imported_seconds
):
    await setup_yaml_sensor(scan_interval=yaml_seconds)

    [entry] = hass.config_entries.async_entries(DOMAIN)
    assert entry.options["scan_interval"] == imported_seconds


async def test_yaml_without_optional_keys_shows_address(
    hass: HomeAssistant, setup_yaml_sensor, default_address_state
):
    await setup_yaml_sensor()

    [entry] = hass.config_entries.async_entries(DOMAIN)
    assert entry.options["scan_interval"] == 60
    assert hass.states.get("sensor.yaml_geocode").state == default_address_state


async def test_yaml_without_source_is_rejected(hass: HomeAssistant, caplog):
    await async_setup_component(
        hass, "sensor", {"sensor": {"platform": DOMAIN, "name": "Yaml Geocode"}}
    )
    await hass.async_block_till_done()

    assert hass.config_entries.async_entries(DOMAIN) == []
    assert "required key 'source' not provided" in caplog.text


async def test_yaml_template_and_icon_are_imported_and_used(
    hass: HomeAssistant, setup_yaml_sensor
):
    await setup_yaml_sensor(template="{{ city }}", icon="mdi:home")

    [entry] = hass.config_entries.async_entries(DOMAIN)
    assert entry.options["template"] == "{{ city }}"
    assert entry.options["icon"] == "mdi:home"
    state = hass.states.get("sensor.yaml_geocode")
    assert state.state == "Test City"
    assert state.attributes["icon"] == "mdi:home"
