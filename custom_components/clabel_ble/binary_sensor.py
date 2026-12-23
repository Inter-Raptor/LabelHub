from datetime import timedelta
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from . import DOMAIN

SCAN_INTERVAL = timedelta(seconds=30)


async def async_setup_entry(hass, entry, async_add_entities):
    if entry.unique_id != "offline":
        async_add_entities([Seen(entry)], True)


class Seen(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Détection récente"
    _attr_icon = "mdi:bluetooth"

    def __init__(self, entry):
        self.entry = entry
        self._attr_unique_id = f"{entry.unique_id}_seen"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.unique_id)})

    async def async_update(self):
        self._attr_is_on = self.hass.data[DOMAIN].signal(self.entry)["seen"]
