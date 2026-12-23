import asyncio
import unittest
from unittest.mock import AsyncMock, Mock, patch
from types import SimpleNamespace
import yaml
from pathlib import Path
from homeassistant.helpers.selector import selector
from custom_components import clabel_ble as app
from custom_components.clabel_ble import protocol, button, config_flow


class Tests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.entry = SimpleNamespace(
            unique_id="AA:BB:CC:DD:EE:FF",
            title="CT221B-1234",
            runtime_data=asyncio.Lock(),
            state=app.ConfigEntryState.LOADED,
            entry_id="test",
        )
        self.fake = Mock()
        self.fake.connect = AsyncMock()
        self.fake.disconnect = AsyncMock()
        self.fake.write_gatt_char = AsyncMock()
        self.fake.services.get_service.return_value.get_characteristic.return_value.properties = [
            "write"
        ]
        self.hass = Mock()
        self.hass.data = {app.DOMAIN: None}
        self.hass.config_entries.async_entries.return_value = [self.entry]
        self.client = self.enterContext(
            patch.object(app, "establish_connection", return_value=self.fake)
        )
        self.enterContext(patch.object(app.bluetooth, "async_ble_device_from_address"))

    async def test_button(self):
        b = button.TestButton(self.entry)
        b.hass = self.hass
        await b.async_press()
        calls = self.fake.write_gatt_char.await_args_list
        self.assertEqual([len(c.args[1]) for c in calls], [20, 20, 12])
        self.assertEqual(
            b"".join(c.args[1] for c in calls),
            b'CLS\r\nTEXT 12,12,"2",0,1,1,"Hello World"\r\nPRINT 1,1\r\n',
        )
        self.assertTrue(all(c.kwargs["response"] for c in calls))
        self.fake.disconnect.assert_awaited_once()

    async def test_break(self):
        self.fake.write_gatt_char.side_effect = [None, OSError()]
        with self.assertRaises(app.HomeAssistantError):
            await app.async_print(self.hass, self.entry, "Hello World")
        self.client.assert_called_once()
        self.fake.disconnect.assert_awaited_once()
        self.assertFalse(self.entry.runtime_data.locked())

    async def test_action(self):
        await app.async_setup(self.hass, {})
        call = self.hass.services.async_register.call_args
        await call.args[2](
            SimpleNamespace(data=call.kwargs["schema"]({"text": "Café"}))
        )
        self.client.assert_awaited_once()
        self.assertIn(b"Cafe", protocol.encode("Café"))

    async def test_validation(self):
        for s in ["", "a\nPRINT 2", 'a"b', "é" * 49, "🐱"]:
            with self.assertRaises(ValueError):
                protocol.encode(s)
        async with self.entry.runtime_data:
            with self.assertRaises(app.HomeAssistantError):
                await app.async_print(self.hass, self.entry, "Test")
        self.client.assert_not_called()

    async def test_selectors(self):
        fields = yaml.safe_load(
            Path("custom_components/clabel_ble/services.yaml").read_text()
        )["print_label"]["fields"]
        for field in fields.values():
            selector(field["selector"])

    async def test_discovery(self):
        flow = config_flow.ClabelFlow()
        flow.hass = self.hass
        info = SimpleNamespace(name=self.entry.title, address=self.entry.unique_id)
        with (
            patch.object(flow, "_async_current_ids", return_value=set()),
            patch.object(
                app.bluetooth, "async_discovered_service_info", return_value=[info]
            ),
        ):
            form = await flow.async_step_user()
            self.assertEqual(form["step_id"], "user")
            self.assertEqual(
                form["data_schema"]({"address": info.address})["address"], info.address
            )

    async def test_empty_timeout(self):
        self.client.side_effect = TimeoutError()
        info = SimpleNamespace(time=app.monotonic() - 177, rssi=-71)
        with (
            patch.object(app.bluetooth, "async_last_service_info", return_value=info),
            self.assertLogs(app._LOGGER, "WARNING"),
        ):
            with self.assertRaisesRegex(
                app.HomeAssistantError, "TimeoutError.*177 s.*-71"
            ):
                await app.async_print(self.hass, self.entry, "Test")
        self.fake.write_gatt_char.assert_not_called()
        self.assertFalse(self.entry.runtime_data.locked())

    async def test_delayed_device(self):
        with (
            patch.object(
                app.bluetooth,
                "async_ble_device_from_address",
                side_effect=[None, Mock()],
            ),
            patch.object(asyncio, "sleep", new_callable=AsyncMock),
        ):
            await app.async_print(self.hass, self.entry, "Test")
        self.client.assert_awaited_once()
        self.assertEqual(self.client.call_args.kwargs["max_attempts"], 3)

    async def test_missing(self):
        with (
            patch.object(
                app.bluetooth, "async_ble_device_from_address", return_value=None
            ),
            patch.object(asyncio, "sleep", new_callable=AsyncMock),
        ):
            with self.assertRaisesRegex(app.HomeAssistantError, "non détectée"):
                await app.async_print(self.hass, self.entry, "Test")
        self.client.assert_not_called()

    async def test_preference_restore(self):
        from custom_components.clabel_ble import bearer
        from dbus_fast import MessageType, Variant

        device = app.bluetooth.async_ble_device_from_address.return_value
        device.details = {"path": "/org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF"}
        bus = Mock()
        bus.connect = AsyncMock()
        changes = ["last-seen"]

        async def call(msg):
            if msg.member == "Set":
                changes.append(msg.body[2].value)
            return SimpleNamespace(
                message_type=MessageType.METHOD_RETURN, body=[Variant("s", changes[-1])]
            )

        bus.call = call
        with patch.object(bearer, "MessageBus", return_value=bus):
            await app.async_print(self.hass, self.entry, "Test", True)
            self.assertEqual(changes, ["last-seen", "le", "last-seen"])
            self.client.side_effect = TimeoutError()
            with (
                patch.object(
                    app.bluetooth, "async_last_service_info", return_value=None
                ),
                self.assertLogs(app._LOGGER, "WARNING"),
                self.assertRaises(app.HomeAssistantError),
            ):
                await app.async_print(self.hass, self.entry, "Test", True)
            self.assertEqual(changes[-2:], ["le", "last-seen"])

    async def test_missing_preference(self):
        from custom_components.clabel_ble import bearer

        device = app.bluetooth.async_ble_device_from_address.return_value
        device.details = {"path": "/org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF"}
        bus = Mock()
        bus.connect = AsyncMock()
        bus.call = AsyncMock(side_effect=RuntimeError("UnknownProperty"))
        with (
            patch.object(bearer, "MessageBus", return_value=bus),
            self.assertRaisesRegex(app.HomeAssistantError, "UnknownProperty"),
        ):
            await app.async_print(self.hass, self.entry, "Test", True)
        self.client.assert_not_called()


class DeviceRegistration(unittest.IsolatedAsyncioTestCase):
    async def test_printer_entities_share_one_device(self):
        from custom_components.clabel_ble import binary_sensor, sensor

        entry = SimpleNamespace(unique_id="AA:BB:CC:DD:EE:FF", title="CT221B-1234")
        entities = []
        for mod in (button, sensor, binary_sensor):
            await mod.async_setup_entry(
                None, entry, lambda rows, *args: entities.extend(rows)
            )
        self.assertEqual(len(entities), 8)
        self.assertEqual(len({e.unique_id for e in entities}), 8)
        for e in entities:
            self.assertEqual(
                e.device_info["identifiers"], {(app.DOMAIN, entry.unique_id)}
            )
        self.assertEqual(entities[0].device_info["model"], "CT221B")

    async def test_offline_has_no_device(self):
        from custom_components.clabel_ble import binary_sensor, sensor

        register = Mock()
        for mod in (button, sensor, binary_sensor):
            await mod.async_setup_entry(
                None, SimpleNamespace(unique_id="offline"), register
            )
        register.assert_not_called()
