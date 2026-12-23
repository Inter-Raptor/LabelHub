from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.device_registry import DeviceInfo
from . import DOMAIN, async_print


async def async_setup_entry(hass, entry, async_add_entities):
    if entry.unique_id != "offline":
        async_add_entities([TestButton(entry)])


class TestButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "test_label"
    _attr_icon = "mdi:printer"

    def __init__(self, entry):
        self.entry = entry
        self._attr_unique_id = f"{entry.unique_id}_test"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            name=entry.title,
            manufacturer="CLABEL",
            model="CT221B",
        )

    async def async_press(self):
        await async_print(self.hass, self.entry, "Hello World")
