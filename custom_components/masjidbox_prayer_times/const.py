from datetime import timedelta

DOMAIN = "masjidbox_prayer_times"
CONF_MASJID_ID = "masjid_id"
CONF_API_KEY = "api_key"
PLATFORMS = ["sensor"]
API_BASE = "https://hub.masjidbox.com/v1"
UPDATE_INTERVAL = timedelta(hours=24)
ATTRIBUTION = "Prayer times provided by Masjidbox"
PRAYERS = ("fajr", "dhuhr", "asr", "maghrib", "isha")
PRAYER_NAMES = {
    "fajr": "Fajr",
    "dhuhr": "Dhuhr",
    "asr": "Asr",
    "maghrib": "Maghrib",
    "isha": "Isha",
}
