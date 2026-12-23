DOMAIN = "osm_geocode"

NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"

CONF_SOURCE = "source"
CONF_TEMPLATE = "template"
CONF_ICON = "icon"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_ICON = "mdi:map-marker"
DEFAULT_SCAN_INTERVAL = 60
MIN_SCAN_INTERVAL_SECONDS = 10
MAX_SCAN_INTERVAL_SECONDS = 3600

DEFAULT_TEMPLATE = """\
{% if zone and zone != 'not_home' %}\
{{ zone }}\
{% else %}\
{% set street = [house_number | default(''), road | default('')] | select | join(' ') %}\
{% set locality = city | default(town) | default(village) | default('') %}\
{% set parts = [name | default(''), street, city_district | default(''), locality] %}\
{{ parts | select | unique | join(', ') or display_name | default('') }}\
{% endif %}"""
