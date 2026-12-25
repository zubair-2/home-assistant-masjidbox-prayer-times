from __future__ import annotations

from datetime import datetime, time, timedelta

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback
from homeassistant.util import dt as dt_util
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN, PRAYERS, PRAYER_NAMES


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [MasjidboxPrayerSensor(coordinator, entry, prayer, kind) for prayer in PRAYERS for kind in ("athan", "iqamah")]
    entities.extend(
        [
            MasjidboxPrayerSensor(coordinator, entry, "sunrise", "time"),
            MasjidboxPrayerSensor(coordinator, entry, "hijri", "date"),
            MasjidboxPrayerSensor(coordinator, entry, "report", "url"),
            MasjidboxNextPrayerSensor(coordinator, entry),
        ]
    )
    async_add_entities(entities)


class MasjidboxPrayerSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(self, coordinator, entry, item: str, kind: str) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._item = item
        self._kind = kind
        suffix = f"{item}_{kind}" if item in PRAYERS else item
        self._attr_unique_id = f"{entry.data['masjid_id']}_{suffix}"
        self._attr_name = (
            f"{PRAYER_NAMES[item]} {kind.title()}"
            if item in PRAYERS
            else {"sunrise": "Sunrise", "hijri": "Hijri date", "report": "Report an error"}[item]
        )
        self._attr_icon = (
            {
                "fajr": "mdi:weather-sunset-up",
                "dhuhr": "mdi:white-balance-sunny",
                "asr": "mdi:weather-sunny",
                "maghrib": "mdi:weather-sunset-down",
                "isha": "mdi:weather-night",
            }.get(item, "mdi:mosque")
            if item in PRAYERS
            else {"sunrise": "mdi:weather-sunset-up", "hijri": "mdi:calendar-star", "report": "mdi:message-alert-outline"}[item]
        )

    @property
    def device_info(self):
        timetable = self.coordinator.data.get("timetable", {})
        return {
            "identifiers": {(DOMAIN, self._entry.data["masjid_id"])},
            "name": timetable.get("masjid_name", self._entry.title),
            "manufacturer": "Masjidbox",
            "model": "Prayer times",
        }

    @property
    def native_value(self):
        timetable = self.coordinator.data["timetable"]
        if self._item in PRAYERS:
            return timetable.get("prayers", {}).get(self._item, {}).get(self._kind)
        if self._item == "sunrise":
            return timetable.get("sunrise")
        if self._item == "hijri":
            hijri = timetable.get("hijri") or {}
            if not hijri:
                return None
            return f"{hijri.get('day')} / {hijri.get('month')} / {hijri.get('year')} AH"
        return (timetable.get("links") or {}).get("report")

    @property
    def extra_state_attributes(self):
        timetable = self.coordinator.data.get("timetable", {})
        if self._item == "report":
            return {"attribution": ATTRIBUTION}
        return {
            "masjid": timetable.get("masjid"),
            "masjid_id": self._entry.data["masjid_id"],
            "date": timetable.get("date"),
            "timezone": timetable.get("timezone"),
            "report_url": (timetable.get("links") or {}).get("report"),
            "attribution": ATTRIBUTION,
        }


class MasjidboxNextPrayerSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Time until next prayer"
    _attr_icon = "mdi:timer-sand"
    _attr_attribution = ATTRIBUTION

    def __init__(self, coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.data['masjid_id']}_next_prayer"

    @property
    def device_info(self):
        timetable = self.coordinator.data.get("timetable", {})
        return {
            "identifiers": {(DOMAIN, self._entry.data["masjid_id"])},
            "name": timetable.get("masjid_name", self._entry.title),
            "manufacturer": "Masjidbox",
            "model": "Prayer times",
        }
        self._remove_minute_listener = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self._remove_minute_listener = async_track_time_change(
            self.hass, self._refresh, second=0
        )

    async def async_will_remove_from_hass(self) -> None:
        if self._remove_minute_listener:
            self._remove_minute_listener()

    @callback
    def _refresh(self, now: datetime) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self) -> str:
        timetable = self.coordinator.data["timetable"]
        prayers = timetable.get("prayers", {})
        now = dt_util.now()
        candidates = []
        for prayer in PRAYERS:
            raw = (prayers.get(prayer) or {}).get("iqamah")
            if not raw:
                continue
            try:
                hour, minute = map(int, raw.split(":")[:2])
                target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            except (ValueError, TypeError):
                continue
            if target > now:
                candidates.append((target, PRAYER_NAMES[prayer]))
        if candidates:
            target, name = min(candidates)
        else:
            raw = (prayers.get("fajr") or {}).get("iqamah")
            if not raw:
                return "Prayer times unavailable"
            try:
                hour, minute = map(int, raw.split(":")[:2])
                target = (now + timedelta(days=1)).replace(
                    hour=hour, minute=minute, second=0, microsecond=0
                )
            except (ValueError, TypeError):
                return "Prayer times unavailable"
            name = "Fajr"
        remaining = max(0, int((target - now).total_seconds() // 60))
        return f"{name} in {remaining // 60}h {remaining % 60}m"
