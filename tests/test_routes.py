"""Routing tests without Bluetooth hardware."""

import asyncio
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock, patch

from bleak.backends.device import BLEDevice
from bleak.exc import BleakError

from custom_components import clabel_ble as app
from custom_components.clabel_ble import routes


class Routes(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.mac = "01:02:03:04:05:06"
        self.manager = Mock()
        self.local = NS(name="Pi", source="pi", connectable=True, connector=None)
        self.proxy = NS(
            name="C3",
            source="esp",
            connectable=True,
            connector=NS(client=Mock, can_connect=lambda: True),
        )
        self.paths = [
            NS(
                scanner=s,
                advertisement=NS(rssi=rssi),
                ble_device=BLEDevice(self.mac, "printer", details),
            )
            for s, rssi, details in [
                (self.local, -45, {"path": "/org/bluez/hci0/dev_01_02_03_04_05_06"}),
                (self.proxy, -70, {"source": "esp"}),
            ]
        ]
        self.manager.async_scanner_devices_by_address.return_value = self.paths
        self.enterContext(
            patch("habluetooth.wrappers.get_manager", return_value=self.manager)
        )
        self.enterContext(
            patch.object(
                routes.bluetooth,
                "async_scanner_devices_by_address",
                return_value=self.paths,
            )
        )

    async def test_pinned(self):
        for route, target in [("local", self.local), ("proxy:esp", self.proxy)]:
            cls = routes.pinned_client(route, self.mac)
            client = cls(self.mac)
            result = client._async_get_best_available_backend_and_device(self.manager)
            self.assertIs(result.scanner, target)
        self.proxy.connector.can_connect = lambda: False
        with self.assertRaises(BleakError):
            client._async_get_best_available_backend_and_device(self.manager)
        self.manager.async_scanner_devices_by_address.return_value = self.paths[:1]
        with self.assertRaises(BleakError):
            client._async_get_best_available_backend_and_device(self.manager)

    async def test_proxy_skips_bluez(self):
        hass = NS(
            data={
                app.DOMAIN: NS(
                    db={"printers": {"a": {"route": "proxy:esp", "prefer": True}}}
                )
            }
        )
        entry = NS(
            entry_id="a", runtime_data=asyncio.Lock(), unique_id=self.mac, title="Test"
        )
        with (
            patch.object(app, "_send", AsyncMock()) as send,
            patch("custom_components.clabel_ble.bearer.MessageBus") as bus,
        ):
            await app.send_bytes(hass, entry, b"test", None)
            bus.assert_not_called()
            self.assertIs(send.await_args.args[3], self.paths[1].ble_device)
            self.assertEqual(send.await_args.args[-1], "proxy:esp")
