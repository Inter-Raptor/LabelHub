"""Bluetooth path selection scoped to one LabelHub client, never global."""

from bleak.exc import BleakError
from homeassistant.components import bluetooth


def remote(scanner):
    return getattr(scanner, "connector", None) is not None


def options(hass):
    result = {
        "auto": "Automatique · Home Assistant",
        "local": "Bluetooth local · Pi / USB",
    }
    for scanner in bluetooth.async_current_scanners(hass):
        if scanner.connectable and remote(scanner) and scanner.source:
            result["proxy:" + scanner.source] = "Proxy · " + (
                scanner.name or scanner.source
            )
    return result


def matches(scanner, route):
    if route == "local":
        return not remote(scanner)
    return remote(scanner) and route == "proxy:" + str(scanner.source)


def find_path(hass, address, route):
    paths = bluetooth.async_scanner_devices_by_address(hass, address, connectable=True)
    return max(
        (p for p in paths if matches(p.scanner, route)),
        key=lambda p: p.advertisement.rssi,
        default=None,
    )


def pinned_client(route, address):
    """HA normally reselects an adapter on connect, even given a BLEDevice.

    Keep HA's backend creation, slots and cleanup. Isolate the two internal
    habluetooth hooks here and fail before writing if a newer HA changes them.
    """
    from habluetooth import HaBleakClientWrapper

    if not all(
        hasattr(HaBleakClientWrapper, name)
        for name in (
            "_async_get_best_available_backend_and_device",
            "_async_get_backend_for_ble_device",
        )
    ):
        raise BleakError(
            "Sélection manuelle incompatible avec cette version de Home Assistant. Mode automatique disponible."
        )

    class SelectedClient(HaBleakClientWrapper):
        selected = False

        def _async_get_best_available_backend_and_device(self, manager):
            paths = manager.async_scanner_devices_by_address(address, True)
            for p in sorted(paths, key=lambda p: p.advertisement.rssi, reverse=True):
                if matches(p.scanner, route):
                    backend = self._async_get_backend_for_ble_device(
                        manager, p.scanner, p.ble_device
                    )
                    if backend is not None:
                        self.selected = True
                        return backend
            raise BleakError("Adaptateur choisi indisponible ou occupé")

        async def connect(self, *args, **kwargs):
            self.selected = False
            result = await super().connect(*args, **kwargs)
            if not self.selected:
                await self.disconnect()
                raise BleakError("Impossible de confirmer le chemin Bluetooth choisi")
            return result

    return SelectedClient
