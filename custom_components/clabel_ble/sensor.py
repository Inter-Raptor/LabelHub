from datetime import datetime, timezone, timedelta
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.helpers.device_registry import DeviceInfo
from . import DOMAIN

SCAN_INTERVAL = timedelta(seconds=30)
FIELDS = {
    "rssi": ("Signal Bluetooth", "dBm"),
    "last": ("Dernier envoi", None),
    "count": ("Envois LabelHub", None),
    "remaining": ("Rouleau estimé", None),
    "pending": ("En attente", None),
    "seen_at": ("Dernière détection", None),
}


async def async_setup_entry(hass, entry, async_add_entities):
    if entry.unique_id != "offline":
        async_add_entities([Metric(entry, k) for k in FIELDS], True)


class Metric(SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry, key):
        self.entry = entry
        self.key = key
        self._attr_unique_id = f"{entry.unique_id}_{key}"
        self._attr_name, self._attr_native_unit_of_measurement = FIELDS[key]
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.unique_id)})
        self._attr_icon = "mdi:printer"
        if key in ("last", "seen_at"):
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    async def async_update(self):
        hub = self.hass.data[DOMAIN]
        pid = self.entry.entry_id
        c = hub.db["printers"].get(pid, {})
        v = c.get(self.key)
        if self.key == "count":
            v = c.get("count", 0)
        if self.key == "rssi":
            v = hub.signal(self.entry)["rssi"]
        if self.key == "pending":
            v = sum(
                j["status"] in ("waiting", "draft", "failed", "review")
                and j["printer"] == pid
                for j in hub.db["jobs"]
            )
        if self.key == "last" and v:
            v = datetime.fromtimestamp(v, timezone.utc)
        if self.key == "seen_at":
            age = hub.signal(self.entry)["age"]
            v = (
                datetime.now(timezone.utc) - timedelta(seconds=age)
                if age is not None
                else None
            )
        self._attr_native_value = v
