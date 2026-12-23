# Reverse Geocoding Sensor for Home Assistant

Reverse geocoding generates an address from a latitude and longitude of device tracker.

> **Note:** Home Assistant's Companion App provides a built-in
> [Geocoded Location](https://companion.home-assistant.io/docs/core/sensors/)
> sensor that performs reverse geocoding on-device using Apple/Google services.
> This integration differs by using [OpenStreetMap Nominatim](https://nominatim.openstreetmap.org/)
> server-side, which gives you full control over the output format via Jinja2
> templates, consistent results across all device types, richer address detail
> from OSM data, and works with any `device_tracker` entity -- not just
> Companion App devices. For example, OSM data includes nearby point-of-interest
> names like store names (e.g. "Lidl, Piątkowska 64, Winiary, Poznań") that
> native geocoding typically omits.

Inspired by [GoogleGeocode-HASS](https://github.com/michaelmcarthur/GoogleGeocode-HASS).

![osmgeocodeui1](https://github.com/seler/osm-geocode/blob/master/osmgeocodeui1.png 'Screenshot')

![osmgeocodeui2](https://github.com/seler/osm-geocode/blob/master/osmgeocodeui2.png 'Screenshot')

### Installation:

#### HACS

- Add custom repository in HACS settings tab. Select `Integration` category.
- Search for and install the "OSM Geocode" integration.
- Restart Home Assistant.

#### Manual installation

- Copy `custom_components` into the config directory of your Home Assistant installation.
- Restart Home Assistant.

### Configuration

Add the integration in the UI: Settings → Devices & services → Add integration → "OSM Geocode".
Template, icon and update interval are in the options of the integration entry.

One sensor can be configured per device tracker.

The sensor is `unavailable` until the device tracker has coordinates. The integration retries on its own.

#### YAML (deprecated)

```yaml
sensor:
  - platform: osm_geocode
    name: Location Sensor Name
    source: device_tracker.source_device_tracker
```

YAML still works, but support will be removed in a future version. On startup the YAML sensor is imported
into a UI entry. After the import, change the settings in the UI: later edits in YAML are ignored.
The YAML block can be removed once the entry shows up in Devices & services.

#### Configuration variables:

`source` _(Required)_: device_tracker that produces latitude and longitude

`name` _(Required)_: A name to display on the sensor

`scan_interval` _(Optional)_: Update interval in seconds, from `10` to `3600`. Default: `60`. YAML values outside this range are set to the nearest limit.

`icon` _(Optional)_: Icon to display. Default: `"mdi:map-marker"`.

`template` _(Optional)_: Jinja2 template of the sensor state.

Possible attributes: `zone`, `latitude`, `longitude`, `category`, `type`, `importance`, `addresstype`, `name`,
`display_name`, `house_number`, `road`, `city_district`, `city`, `town`, `village`, `county`, `state`,
`postcode`, `country`, `country_code`. OpenStreetMap returns only the attributes it has for the place.

The default template shows the zone name when the tracker is in a zone, and the address otherwise:

```jinja
{% if zone and zone != 'not_home' %}
  {{ zone }}
{% else %}
  {% set street = [house_number | default(''), road | default('')] | select | join(' ') %}
  {% set locality = city | default(town) | default(village) | default('') %}
  {% set parts = [name | default(''), street, city_district | default(''), locality] %}
  {{ parts | select | unique | join(', ') or display_name | default('') }}
{% endif %}
```
