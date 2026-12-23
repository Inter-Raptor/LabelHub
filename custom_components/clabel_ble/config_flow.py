import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import bluetooth
from . import DOMAIN


class ClabelFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_bluetooth(self, discovery_info):
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self._name = discovery_info.name
        self.context["title_placeholders"] = {"name": self._name}
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        if user_input is not None:
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=self._name, data={})
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"name": self._name},
        )

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            addr = user_input["address"]
            await self.async_set_unique_id(addr)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=self._choices[addr], data={})
        self._choices = {
            info.address: info.name
            for info in bluetooth.async_discovered_service_info(
                self.hass, connectable=True
            )
            if (info.name or "").startswith("CT221B")
            and info.address not in self._async_current_ids()
        }
        if "offline" not in self._async_current_ids():
            self._choices["offline"] = "LabelHub · Sans imprimante"
        if not self._choices:
            return self.async_abort(reason="no_devices_found")
        options = {a: f"{n} ({a})" for a, n in self._choices.items()}
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required("address"): vol.In(options)}),
        )
