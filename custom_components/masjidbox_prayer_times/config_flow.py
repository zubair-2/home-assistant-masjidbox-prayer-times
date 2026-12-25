from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant

from .api import MasjidboxApiError, fetch_masjid
from .const import CONF_MASJID_ID, DOMAIN


async def _validate(hass: HomeAssistant, api_key: str, masjid_id: str) -> dict:
    result = await fetch_masjid(api_key, masjid_id)
    return {"title": result["timetable"].get("masjid_name", masjid_id)}


class MasjidboxConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            masjid_id = user_input[CONF_MASJID_ID].strip()
            api_key = user_input[CONF_API_KEY].strip()
            await self.async_set_unique_id(masjid_id)
            self._abort_if_unique_id_configured()
            try:
                info = await _validate(self.hass, api_key, masjid_id)
            except MasjidboxApiError as err:
                errors["base"] = str(err)
            else:
                return self.async_create_entry(
                    title=info["title"],
                    data={CONF_MASJID_ID: masjid_id, CONF_API_KEY: api_key},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_API_KEY): str,
                vol.Required(CONF_MASJID_ID): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
