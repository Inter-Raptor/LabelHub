"""Optional per-device BlueZ preference while connected locally."""

import asyncio
from contextlib import asynccontextmanager
import logging
import re

from dbus_fast import BusType, Message, MessageType, Variant
from dbus_fast.aio import MessageBus
from homeassistant.exceptions import HomeAssistantError

_LOG = logging.getLogger(__name__)


async def _property(bus, path, value=None):
    args = ["org.bluez.Device1", "PreferredBearer"]
    if value is not None:
        args.append(Variant("s", value))
    msg = Message(
        destination="org.bluez",
        path=path,
        interface="org.freedesktop.DBus.Properties",
        member="Get" if value is None else "Set",
        signature="ss" if value is None else "ssv",
        body=args,
    )
    async with asyncio.timeout(4):
        reply = await bus.call(msg)
    if reply.message_type == MessageType.ERROR:
        raise RuntimeError(f"{reply.error_name} {reply.body}")
    if value is None:
        return reply.body[0].value


@asynccontextmanager
async def prefer_le(device, address, enabled):
    if not enabled:
        yield
        return
    details = getattr(device, "details", None)
    path = details.get("path") if isinstance(details, dict) else None
    if not path or not re.fullmatch(
        r"/org/bluez/hci[0-9]+/dev_" + re.escape(address.replace(":", "_")), path, re.I
    ):
        raise HomeAssistantError(
            "Test BLE 0.1.2 : adaptateur BlueZ local non identifié."
        )
    bus = None
    previous = None
    try:
        try:
            bus = MessageBus(bus_type=BusType.SYSTEM)
            async with asyncio.timeout(4):
                await bus.connect()
            mode = await _property(bus, path)
            if mode not in ("last-seen", "last-used", "le"):
                raise RuntimeError(f"Préférence existante conservée : {mode}")
            if mode != "le":
                previous = mode
                await _property(bus, path, "le")
                if await _property(bus, path) != "le":
                    raise RuntimeError("Préférence LE non confirmée")
        except Exception as exc:
            raise HomeAssistantError(
                f"Test BLE 0.1.2 • PreferredBearer indisponible ({type(exc).__name__} {exc}). "
                "Aucun envoi."
            ) from exc
        yield
    finally:
        if bus is not None:
            try:
                if previous is not None and await _property(bus, path) == "le":
                    await _property(bus, path, previous)
            except Exception:
                _LOG.warning(
                    "Restauration PreferredBearer vers %s à vérifier",
                    previous,
                    exc_info=True,
                )
            finally:
                bus.disconnect()
