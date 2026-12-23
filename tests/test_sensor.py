from datetime import timedelta
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_LATITUDE, ATTR_LONGITUDE, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.template import Template
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.osm_geocode.const import (
    CONF_ICON,
    CONF_SCAN_INTERVAL,
    CONF_SOURCE,
    CONF_TEMPLATE,
    DEFAULT_ICON,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TEMPLATE,
    DOMAIN,
)


@pytest.fixture
def mock_config_entry(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_SOURCE: "device_tracker.test",
            CONF_NAME: "Test Geocode",
        },
        options={
            CONF_TEMPLATE: "",
            CONF_ICON: DEFAULT_ICON,
            CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL,
        },
        unique_id="osm_geocode_device_tracker.test",
    )
    entry.add_to_hass(hass)
    return entry


async def test_sensor_setup_from_config_entry(
    hass: HomeAssistant,
    mock_config_entry,
    flat_address,
    set_tracker_coordinates,
    default_address_state,
):
    set_tracker_coordinates()

    with patch(
        "custom_components.osm_geocode.coordinator.get_address",
        return_value=flat_address,
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    state = hass.states.get("sensor.test_geocode")
    assert state is not None
    assert state.state == default_address_state
    assert state.attributes["latitude"] == 52.2297
    assert state.attributes["longitude"] == 21.0122
    assert state.attributes["zone"] == "not_home"


async def test_sensor_icon_from_options(
    hass: HomeAssistant, mock_config_entry, flat_address
):
    hass.states.async_set(
        "device_tracker.test",
        "home",
        {ATTR_LATITUDE: 52.0, ATTR_LONGITUDE: 21.0},
    )
    with patch(
        "custom_components.osm_geocode.coordinator.get_address",
        return_value=flat_address,
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    state = hass.states.get("sensor.test_geocode")
    assert state.attributes["icon"] == DEFAULT_ICON


async def test_sensor_unique_id(
    hass: HomeAssistant, mock_config_entry, flat_address
):
    hass.states.async_set(
        "device_tracker.test",
        "home",
        {ATTR_LATITUDE: 52.0, ATTR_LONGITUDE: 21.0},
    )
    with patch(
        "custom_components.osm_geocode.coordinator.get_address",
        return_value=flat_address,
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    from homeassistant.helpers import entity_registry as er
    entity_registry = er.async_get(hass)
    entry = entity_registry.async_get("sensor.test_geocode")
    assert entry is not None
    assert entry.unique_id == "osm_geocode_device_tracker.test"


@pytest.mark.parametrize(
    ("address", "expected"),
    [
        ({"zone": "home", "road": "Main Street", "city": "Springfield"}, "home"),
        (
            {"zone": "not_home", "name": "", "house_number": "17",
             "road": "Main Street", "town": "Smalltown"},
            "17 Main Street, Smalltown",
        ),
        (
            {"zone": "not_home", "road": "Main Street", "village": "Tinyville"},
            "Main Street, Tinyville",
        ),
        (
            {"zone": "not_home", "name": "Main Street", "road": "Main Street",
             "city_district": "Springfield", "city": "Springfield"},
            "Main Street, Springfield",
        ),
        (
            {"zone": "not_home", "name": "", "display_name": "Some County, Country"},
            "Some County, Country",
        ),
    ],
    ids=["zone", "town", "village", "repeated_parts", "no_street_or_locality"],
)
async def test_default_template(hass: HomeAssistant, caplog, address, expected):
    assert Template(DEFAULT_TEMPLATE, hass).async_render(address) == expected
    assert "Template variable warning" not in caplog.text


async def test_setup_retries_until_source_with_coordinates_appears(
    hass: HomeAssistant,
    mock_config_entry,
    flat_address,
    set_tracker_coordinates,
    default_address_state,
):
    with patch(
        "custom_components.osm_geocode.coordinator.get_address",
        return_value=flat_address,
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()
        assert mock_config_entry.state is ConfigEntryState.SETUP_RETRY

        set_tracker_coordinates()
        await _poll(hass, minutes=2)

    assert mock_config_entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.test_geocode").state == default_address_state


async def test_sensor_recovers_after_tracker_loses_coordinates(
    hass: HomeAssistant,
    mock_config_entry,
    flat_address,
    set_tracker_coordinates,
    default_address_state,
):
    set_tracker_coordinates()
    with patch(
        "custom_components.osm_geocode.coordinator.get_address",
        return_value=flat_address,
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

        hass.states.async_set("device_tracker.test", "unavailable", {})
        await _poll(hass, minutes=2)
        assert hass.states.get("sensor.test_geocode").state == "unavailable"

        set_tracker_coordinates()
        await _poll(hass, minutes=4)

    assert hass.states.get("sensor.test_geocode").state == default_address_state


async def _poll(hass: HomeAssistant, minutes: int) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=minutes))
    await hass.async_block_till_done(wait_background_tasks=True)
