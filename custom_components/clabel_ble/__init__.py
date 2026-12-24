"""Local CLABEL printing."""

import asyncio
import logging
from time import monotonic

import voluptuous as vol
from bleak import BleakClient
from bleak_retry_connector import establish_connection
from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv

from .bearer import prefer_le
from .protocol import encode, transmit
from .routes import find_path, pinned_client

DOMAIN = "clabel_ble"
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.BUTTON, Platform.SENSOR, Platform.BINARY_SENSOR]
_LOGGER = logging.getLogger(__name__)


class NotSent(HomeAssistantError):
    """The printer has not received any bytes."""


async def async_setup(hass, config):
    from .hub import install

    if DOMAIN not in hass.data:
        await install(hass)

    async def print_label(call):
        entries = [
            e
            for e in hass.config_entries.async_entries(DOMAIN)
            if e.state is ConfigEntryState.LOADED
            and ("printer" not in call.data or call.data["printer"] == e.entry_id)
        ]
        if len(entries) != 1:
            raise ServiceValidationError(
                "Sélectionnez une imprimante CLABEL configurée et chargée."
            )
        await async_print(
            hass, entries[0], call.data["text"], call.data.get("prefer_ble")
        )

    hass.services.async_register(
        DOMAIN,
        "print_label",
        print_label,
        schema=vol.Schema(
            {
                vol.Optional("prefer_ble"): cv.boolean,
                vol.Required("text"): cv.string,
                vol.Optional("printer"): cv.string,
            }
        ),
    )
    return True


async def async_setup_entry(hass, entry: ConfigEntry):
    entry.runtime_data = asyncio.Lock()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    if entry.runtime_data.locked():
        return False
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_print(hass, entry, text, prefer_ble=None):
    try:
        job = encode(text)
    except ValueError as exc:
        raise ServiceValidationError(str(exc)) from exc
    return await send_bytes(hass, entry, job, prefer_ble)


async def send_bytes(hass, entry, job, prefer_ble):
    if entry.runtime_data.locked():
        raise NotSent("Impression déjà en cours.")
    async with entry.runtime_data:
        address = entry.unique_id
        hub = hass.data.get(DOMAIN)
        cfg = hub.db["printers"].get(entry.entry_id, {}) if hub else {}
        route = cfg.get("route", "auto")
        if prefer_ble is None:
            prefer_ble = cfg.get("prefer", False)
        device = None
        for i in range(9):
            if route == "auto":
                device = bluetooth.async_ble_device_from_address(
                    hass, address, connectable=True
                )
            else:
                path = find_path(hass, address, route)
                device = path.ble_device if path else None
            if device is not None:
                break
            if i < 8:
                await asyncio.sleep(1)
        if device is None:
            raise NotSent(
                "CT221B non détectée sur la connexion choisie après 8 s. Vérifiez la portée et la veille."
            )
        details = getattr(device, "details", None)
        remote = route.startswith("proxy:") or (
            isinstance(details, dict) and bool(details.get("source"))
        )
        entered = False
        try:
            async with prefer_le(device, address, prefer_ble and not remote):
                entered = True
                await _send(hass, entry, address, device, job, route)
        except HomeAssistantError as exc:
            if not entered:
                raise NotSent(str(exc)) from exc
            raise


async def _send(hass, entry, address, device, job, route="auto"):
    try:
        async with asyncio.timeout(50):
            client = await establish_connection(
                BleakClient if route == "auto" else pinned_client(route, address),
                device,
                entry.title,
                max_attempts=3,
                use_services_cache=False,
            )
    except Exception as exc:
        detail = type(exc).__name__
        if str(exc):
            detail += f" — {exc}"
        info = bluetooth.async_last_service_info(hass, address, connectable=True)
        signal = "Aucune annonce connectable en mémoire."
        if route != "auto":
            signal = "Connexion sélectionnée : " + route
        elif info is not None:
            age = max(0, int(monotonic() - info.time))
            signal = f"Dernière annonce reçue il y a {age} s, {info.rssi} dBm."
        _LOGGER.warning(
            "CLABEL 0.7.0 • connexion • %s • %s", detail, signal, exc_info=True
        )
        raise NotSent(
            f"CLABEL 0.7.0 • Connexion impossible ({detail}). {signal} Aucun envoi."
        ) from exc
    try:
        async with asyncio.timeout(max(15, len(job) / 120 + 10)):
            await transmit(client, job)
    except Exception as exc:
        _LOGGER.warning("CLABEL 0.7.0 • transfert interrompu", exc_info=True)
        raise HomeAssistantError(
            f"CLABEL 0.7.0 • Transfert interrompu ({type(exc).__name__} {exc}). "
            "Vérifiez le papier avant de réessayer."
        ) from exc
    finally:
        try:
            async with asyncio.timeout(5):
                await client.disconnect()
        except Exception:
            _LOGGER.debug("Déconnexion BLE incomplète", exc_info=True)
