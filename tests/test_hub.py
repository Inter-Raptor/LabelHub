import base64
import io
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch
from PIL import Image
from homeassistant.core import HomeAssistant
from homeassistant.components import frontend
from custom_components import clabel_ble as app
from custom_components.clabel_ble import hub, render


class Stock(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.home = tempfile.TemporaryDirectory()
        self.hass = HomeAssistant(self.home.name)
        self.hass.http = Mock()
        self.hass.http.async_register_static_paths = AsyncMock()
        self.hass.data[frontend.DATA_EXTRA_MODULE_URL] = Mock()
        await app.async_setup(self.hass, {})
        self.hub = self.hass.data[app.DOMAIN]
        self.hub.entries = lambda: {}
        self.loc = next(iter(self.hub.db["places"]))
        self.item = {"name": "Poulet", "place": self.loc, "qty": 2}

    async def asyncTearDown(self):
        self.home.cleanup()

    async def act(self, op, data={}):
        return await self.hub.act(op, data, "u", "Jean", True)

    async def test_setup(self):
        self.assertIn("labelhub", self.hass.data[frontend.DATA_PANELS])
        self.assertTrue(self.hass.services.has_service("clabel_ble", "print_template"))
        self.assertIn("clabel_ble/hub", self.hass.data["websocket_api"])

    async def test_portions(self):
        ids = (await self.act("save", {**self.item, "portions_count": 3}))["ids"]
        self.assertEqual(len(set(ids)), 3)
        await self.act("take", {"id": ids[0], "version": 1, "amount": 0.5})
        with self.assertRaises(ValueError):
            await self.act("take", {"id": ids[0], "version": 1, "amount": 0.5})
        await self.act("consume", {"id": ids[0]})
        await self.act("undo", {"id": ids[0]})
        self.assertEqual((await self.act("view"))["items"][ids[0]]["qty"], 1.5)
        fresh = hub.Hub(self.hass)
        await fresh.load()
        self.assertEqual(fresh.db["items"], self.hub.db["items"])

    async def test_accounts(self):
        with self.assertRaises(ValueError):
            await self.hub.act("view", {}, "2", "Sam", False)
        await self.act("prefs", {"start": "stock"})
        await self.act("settings", {"modules": ["stock"], "admins_only": False})
        self.assertEqual(
            (await self.hub.act("view", {}, "2", "Sam", False))["prefs"], {}
        )
        with self.assertRaises(ValueError):
            await self.act("message", {"text": "Test"})

    async def test_queue(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        self.hub.signal = lambda e: {}
        self.hub.db["printers"] = {"a": {"auto": True}}
        await self.act("enqueue", {"text": "Hello"})
        with patch.object(
            hub, "send_bytes", AsyncMock(side_effect=app.NotSent("offline"))
        ):
            await self.hub.run("a", None)
        self.assertEqual(self.hub.db["jobs"][0]["status"], "waiting")
        with patch.object(hub, "send_bytes", AsyncMock()) as blocked:
            await self.hub.run("a", None)
            blocked.assert_not_awaited()
        await self.act("spool", {"id": "a", "action": "now"})
        with patch.object(
            hub, "send_bytes", AsyncMock(side_effect=app.HomeAssistantError("cut"))
        ):
            await self.hub.run("a", None)
        self.assertEqual(self.hub.db["jobs"][0]["status"], "review")

    async def test_rollback(self):
        with self.assertRaises(ValueError):
            await self.act(
                "save", {**self.item, "print_label": True, "base": "http://demo.local"}
            )
        self.assertFalse(self.hub.db["items"])

    async def test_graphics(self):
        url = "http://homeassistant.local:8123/labelhub?item=0123456789abcdef"
        r = await self.hass.async_add_executor_job(
            render.render, dict(text="Congélation", qr=url)
        )
        self.assertIn(b"BITMAP ", base64.b64decode(r["payload"]))
        img = Image.open(io.BytesIO(base64.b64decode(r["png"])))
        self.assertEqual(img.size, (400, 240))
        import zxingcpp

        self.assertEqual(zxingcpp.read_barcode(img.convert("L")).text, url)

    async def test_service(self):
        await self.hass.services.async_call(
            "clabel_ble",
            "add_product",
            dict(
                name="Poulet", location="Congélateur", freeze="today", portions_count=2
            ),
            blocking=True,
        )
        self.assertEqual(len(self.hub.db["items"]), 2)
        self.assertEqual(
            next(iter(self.hub.db["items"].values()))["freeze"],
            hub.dt.now().date().isoformat(),
        )

    async def test_suggestion(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.signal = lambda e: {}
        await self.act("suggest", {"native": True, "text": "Hello World"})
        j = self.hub.db["jobs"][0]
        self.assertEqual(j["status"], "draft")
        self.assertEqual(len(base64.b64decode(j["payload"])), 52)
        self.assertNotIn("payload", (await self.act("view"))["jobs"][0])

    async def test_batch_and_templates(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        await self.act(
            "template",
            {
                "template": "Composant",
                "variables": {"reference": "ESP32", "tiroir": "A12", "valeur": "3V"},
            },
        )
        await self.act(
            "batch",
            {
                "title": "Test",
                "module": "shopping",
                "specs": [{"text": "Pain"}, {"text": "Lait"}],
            },
        )
        self.assertEqual(len(self.hub.db["jobs"]), 3)
        self.hub.db["jobs"][0]["status"] = "sending"
        await self.hub.storage.async_save(self.hub.db)
        await self.hub.load()
        self.assertEqual(self.hub.db["jobs"][0]["status"], "review")

    async def test_csv_and_pages(self):
        await self.act("import", {"csv": "name;qty;place\nBobine;2;Atelier"})
        self.assertEqual(len(self.hub.db["items"]), 1)
        await self.act(
            "prefs",
            {
                "boards": [
                    {"id": "b1", "name": "Ma cuisine", "modules": ["stock", "shopping"]}
                ]
            },
        )
        self.assertEqual(
            (await self.act("view"))["prefs"]["boards"][0]["name"], "Ma cuisine"
        )

    async def test_daily_schedule(self):
        from datetime import datetime

        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        plan = dict(
            mode="draft",
            days=[2],
            time="07:30",
            kind="s",
            printer="a",
            base="http://homeassistant.local:8123",
        )
        with self.assertRaises(ValueError):
            await self.hub.act("daily_settings", plan, "u", "Jean", False)
        with self.assertRaises(ValueError):
            await self.act("_auto")
        with patch.object(
            hub.dt, "now", return_value=datetime(2026, 12, 23, 7, 0)
        ) as clock:
            await self.act("daily_settings", plan)

            async def tick():
                await self.hub.act("_auto", {}, "ha", "HA", True, internal=True)

            await tick()
            self.assertFalse(self.hub.db["jobs"])
            clock.return_value = datetime(2026, 12, 23, 7, 31)
            await tick()
            await self.hub.load()
            await tick()
            self.assertEqual(len(self.hub.db["jobs"]), 1)
            self.assertEqual(self.hub.db["jobs"][0]["status"], "draft")
            await self.act("daily_settings", dict(plan, mode="waiting"))
            self.assertEqual(self.hub.db["jobs"][0]["status"], "cancelled")
            clock.return_value = datetime(2026, 12, 24, 7, 30)
            await tick()
            self.assertEqual(len(self.hub.db["jobs"]), 1)
            clock.return_value = datetime(2026, 12, 30, 7, 30)
            await tick()
            self.assertEqual(self.hub.db["jobs"][-1]["status"], "waiting")
            await self.act("daily_settings", {"mode": "off"})
            self.assertEqual(self.hub.db["jobs"][-1]["status"], "cancelled")

    async def test_game_tickets(self):
        import zxingcpp
        from custom_components.clabel_ble.challenge import START, sudoku, solutions

        for n in [6, 9]:
            for i in range(31):
                game, full = sudoku(START + hub.timedelta(days=i), n)
                self.assertEqual(solutions(game, n), 1)
                self.assertEqual(solutions(full, n), 1)
                self.assertTrue(all(not x or x == y for x, y in zip(game, full)))
        for i, k in enumerate("q" * 13 + "sgmcw"):
            d = dict(
                day=(START + hub.timedelta(days=i)).isoformat(),
                kind=k,
                base="http://homeassistant.local:8123",
            )
            t = await self.act("challenge", d)
            a = await self.act("challenge", dict(d, answer=True))
            self.assertNotEqual(t["spec"], a["spec"])
            png = render.render(t["spec"])["png"]
            img = Image.open(io.BytesIO(base64.b64decode(png)))
            self.assertEqual(zxingcpp.read_barcode(img.convert("L")).text, a["url"])

    async def test_offline(self):
        import zxingcpp

        for k in "qxfgscwm":
            d = dict(kind=k, day="2026-12-24", qr_mode="text", variant=123)
            t = await self.act("challenge", d)
            a = await self.act("challenge", dict(d, answer=True))
            img = Image.open(
                io.BytesIO(base64.b64decode(render.render(t["spec"])["png"]))
            )
            text = zxingcpp.read_barcode(img.convert("L")).text
            self.assertEqual(text, a["url"])
            self.assertNotIn("http", text)
            if k in "xf":
                for line in text.splitlines():
                    self.assertIn(line.split()[1 if k == "x" else 0], a["answer"])
            if k == "g":
                self.assertEqual(len(text.splitlines()), 9)

    async def test_fresh(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        for k in "xf":
            d = dict(
                kind=k,
                day="2026-12-24",
                printer="a",
                base="http://homeassistant.local:8123",
                qr_mode="link",
                copies=3,
            )
            t = await self.act("challenge", d)
            seen = {t["signature"]}
            for i in range(3):
                r = await self.act("fresh_game", d)
                self.assertEqual(r["queued"], 1)
                a = await self.act("challenge", dict(d, variant=r["variant"]))
                self.assertTrue(a["url"].endswith(k + str(r["variant"])))
                self.assertNotIn(a["signature"], seen)
                seen.add(a["signature"])
                await self.hub.load()
            self.assertEqual(t, await self.act("challenge", d))

    async def test_printer_cooldown_and_single(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        self.hub.signal = lambda e: {"seen": False}
        self.hub.db["alerts"] = False
        self.hub.db["printers"] = {"a": {"auto": True}}
        await self.act("enqueue", dict(text="abc", copies=3))
        with patch.object(hub, "send_bytes", AsyncMock()) as send:
            await self.hub.run("a", None)
            send.assert_not_awaited()
            self.hub.signal = lambda e: {"seen": True}
            send.side_effect = app.NotSent("offline")
            await self.hub.run("a", None)
            await self.hub.run("a", None)
            self.assertEqual(send.await_count, 1)
            self.assertTrue(all(j["status"] == "waiting" for j in self.hub.db["jobs"]))
            await self.act("spool", dict(id="a", action="pause"))
            await self.hub.load()
            send.side_effect = None
            await self.hub.run("a", None)
            self.assertEqual(send.await_count, 1)
            key = self.hub.db["jobs"][1]["id"]
            await self.act("single", dict(id=key, printer="a"))
            await self.hass.async_block_till_done()
            self.assertEqual(
                [j["status"] for j in self.hub.db["jobs"]],
                ["waiting", "sent", "waiting"],
            )
            self.assertTrue(self.hub.db["printers"]["a"]["paused"])
            with self.assertRaises(ValueError):
                await self.act("single", dict(id=key, printer="a"))
            await self.act("spool", dict(id="a", action="resume"))
            send.side_effect = app.HomeAssistantError("interrupted")
            await self.hub.run("a", None)
            self.assertEqual(self.hub.db["jobs"][0]["status"], "review")
            self.assertTrue(self.hub.db["printers"]["a"]["paused"])

    async def test_restart_unknown_delivery(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        await self.act("enqueue", dict(text="abc"))
        self.hub.db["jobs"][0]["status"] = "sending"
        await self.hub.commit(self.hub.db)
        await self.hub.load()
        self.assertEqual(self.hub.db["jobs"][0]["status"], "review")
        self.assertTrue(self.hub.db["printers"]["a"]["paused"])

    async def test_switch_route(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        settings = dict(id="a", remaining=0, total=0, roll="default", route="proxy:abc")
        with patch.object(hub, "options", return_value={"proxy:abc": "Proxy · C3"}):
            await self.act("device_settings", settings)
            self.assertTrue(self.hub.db["printers"]["a"]["paused"])
            with self.assertRaises(ValueError):
                await self.act("device_settings", dict(settings, route="proxy:fake"))
            with self.assertRaises(ValueError):
                await self.hub.act(
                    "spool", dict(id="a", action="resume"), "u", "A", False
                )

    async def test_migration_pauses_old_backlog_once(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        await self.act("enqueue", dict(text="abc"))
        self.hub.db.pop("spool_version")
        await self.hub.commit(self.hub.db)
        await self.hub.load()
        self.assertTrue(self.hub.db["printers"]["a"]["paused"])
        await self.act("spool", dict(id="a", action="resume"))
        await self.hub.load()
        self.assertFalse(self.hub.db["printers"]["a"]["paused"])

    async def test_wake_releases_delay(self):
        self.hub.entries = lambda: {"a": None}
        self.hub.kick = Mock()
        self.hub.db.update(alerts=False, low=False)
        self.hub.db["printers"] = {
            "a": dict(auto=True, failures=3, retry_at=hub.now() + 120)
        }
        self.hub.signal = lambda e: dict(seen=False, age=90)
        await self.hub.tick(None)
        self.assertTrue(self.hub.db["printers"]["a"]["offline"])
        self.hub.signal = lambda e: dict(seen=True, age=1)
        await self.hub.tick(None)
        self.assertEqual(self.hub.db["printers"]["a"]["retry_at"], 0)
