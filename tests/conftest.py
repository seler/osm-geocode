import pytest
from homeassistant.const import ATTR_LATITUDE, ATTR_LONGITUDE


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield

NOMINATIM_RESPONSE = {
    "features": [
        {
            "properties": {
                "name": "Test Place",
                "display_name": "Test Place, Test Road 1, Test City, Test Country",
                "address": {
                    "road": "Test Road",
                    "house_number": "1",
                    "city": "Test City",
                    "city_district": "Test District",
                    "country": "Test Country",
                },
            }
        }
    ]
}


@pytest.fixture
def nominatim_response():
    return NOMINATIM_RESPONSE


@pytest.fixture
def flat_address(nominatim_response):
    address = nominatim_response["features"][0]["properties"].copy()
    address.update(address.pop("address"))
    return address


@pytest.fixture
def default_address_state():
    return "Test Place, 1 Test Road, Test District, Test City"


@pytest.fixture
def set_tracker_coordinates(hass):
    def set_coordinates():
        hass.states.async_set(
            "device_tracker.test",
            "not_home",
            {ATTR_LATITUDE: 52.2297, ATTR_LONGITUDE: 21.0122},
        )

    return set_coordinates
