from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import MasjidboxApiError, fetch_timetable
from .const import CONF_MASJID_ID, DOMAIN, PLATFORMS, UPDATE_INTERVAL


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    async def async_update_data() -> dict:
        try:
            timetable = await fetch_timetable(
                entry.data[CONF_API_KEY], entry.data[CONF_MASJID_ID]
            )
            timetable["masjid_name"] = entry.title
            if timetable.get("object") != "prayer_times":
                raise UpdateFailed("Masjidbox returned an unexpected response")
            return {"timetable": timetable}
        except MasjidboxApiError as err:
            raise UpdateFailed(f"Masjidbox request failed: {err}") from err

    coordinator = DataUpdateCoordinator(
        hass,
        logger=logging.getLogger(__name__),
        name=f"Masjidbox {entry.data[CONF_MASJID_ID]}",
        update_method=async_update_data,
        update_interval=UPDATE_INTERVAL,
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
