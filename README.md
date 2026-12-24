# home-assistant-masjidbox-prayer-times
Home Assistant Integration for MasjidBox Islamic Prayer Times


# Masjidbox Prayer Times for Home Assistant

A Home Assistant custom integration that reads a masjid's published daily timetable from the Masjidbox Hub API. Each household configures its own approved developer key and masjid ID. No shared API key is included.

## Install manually

Copy `custom_components/masjidbox_prayer_times` into `<config>/custom_components/`, then restart Home Assistant. Add **Masjidbox Prayer Times** from **Settings → Devices & services → Add integration**. Enter your own approved Masjidbox developer API key and the masjid ID (`msj_…`).

The integration fetches the profile and today's timetable when set up, then refreshes the timetable every 24 hours. It exposes Athan and iqamah sensors for five prayers, sunrise, Hijri date, the Report an error URL, and a next-iqamah countdown sensor. The countdown updates every minute without another API request.

## Attribution requirement

When showing timetable data, display **“Prayer times provided by Masjidbox”** and the masjid's **Report an error** link beside the times, on the same screen. The integration exposes that URL as the `Report an error` sensor and as the `report_url` attribute on prayer sensors. Keep the link exactly as returned by Masjidbox.

Each user must follow Masjidbox's developer approval, quota, and project terms. A personal project is for the owner's household; publishing or sharing the timetable requires the appropriate public project approval. Never commit an API key to GitHub or put it in browser-side card code.

## Dashboard example

Add an Entities card with the prayer entities, then put a Markdown card directly below it:

```yaml
type: markdown
content: >-
  Prayer times provided by [Masjidbox](https://masjidbox.com) ·
  [Report an error]({{ states('sensor.masjidbox_prayer_times_report_an_error') }})
```

Entity IDs use the masjid's name as Home Assistant's entity naming basis; confirm the generated IDs in **Developer Tools → States**.

## API behavior

The integration calls `GET /v1/masjids/{id}` and `GET /v1/masjids/{id}/prayer-times` during initial setup, then calls the daily prayer-times endpoint once per 24-hour coordinator interval. It does not search for masjids or poll every minute. The local countdown uses the masjid timetable and Home Assistant's configured timezone.
