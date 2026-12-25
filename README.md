# Prayer Times for Home Assistant, powered by Masjidbox (unofficial)

An unofficial Home Assistant custom integration that reads a masjid's published daily timetable from the Masjidbox Hub API. It is not made, approved, or supported by Masjidbox. Each household configures its own approved developer key and masjid ID. No shared API key is included.

## Install with HACS

Add this repository in **HACS → Integrations → ⋮ → Custom repositories**. Enter the GitHub repository URL and choose **Integration**. Download **Prayer Times for Home Assistant**, restart Home Assistant, then add it from **Settings → Devices & services → Add integration**.

## Get your Masjidbox details

1. Create/sign in to a developer account at [hub.masjidbox.com](https://hub.masjidbox.com/sign-in).
2. Create a project describing your own use. Masjidbox reviews personal projects and may approve a limited list of masjids. Follow the approval terms and quotas shown for your project.
3. After approval, create a **secret key** for server use. The integration runs in Home Assistant, so it should use the secret key. Keep it private; never add it to GitHub, dashboard YAML, or a tablet page.
4. Find the mosque's public ID using the [Masjids API search](https://hub.masjidbox.com/docs/reference/masjids). For example, search by its name with `GET /v1/masjids/search?q=Masjid%20Name`, then confirm the returned name and location. Copy its `msj_…` ID.
5. Add the integration in Home Assistant and enter the approved key and `msj_…` ID.

Masjidbox documents the [API and project approval](https://support.masjidbox.com/does-masjidbox-have-a-public-api-for-prayer-times-sfnfd), [attribution requirements](https://hub.masjidbox.com/docs/attribution), and [limits](https://hub.masjidbox.com/docs/limits). Each user needs their own approved project and key; do not use the author's key.

## Install manually

Copy `custom_components/masjidbox_prayer_times` into `<config>/custom_components/`, then restart Home Assistant. Add **Masjidbox Prayer Times** from **Settings → Devices & services → Add integration**. Enter your own approved Masjidbox developer API key and the masjid ID (`msj_…`).

The integration checks the key, masjid ID, and profile during setup, then fetches today's timetable. It refreshes the timetable every 24 hours. It exposes Athan and iqamah sensors for five prayers, sunrise, Hijri date, the Report an error URL, and a next-iqamah countdown sensor. The countdown updates every minute without another API request. Sensors are grouped under a device named after the masjid.

## Attribution requirement

When showing timetable data, display **“Prayer times provided by Masjidbox”** and the masjid's **Report an error** link beside the times, on the same screen. The integration exposes that URL as the `Report an error` sensor and as the `report_url` attribute on prayer sensors. Keep the link exactly as returned by Masjidbox.

Each user must follow Masjidbox's developer approval, quota, and project terms. A personal project is for the owner's household; do not republish prayer times. Never commit an API key to GitHub or put it in browser-side card code.

## Dashboard example

Add an Entities card with the prayer entities, then put a Markdown card directly below it:

```yaml
type: markdown
title: Masjidbox Noorul Islam
content: |
  {% set report = state_attr('sensor.masjidbox_noorul_islam_prayer_times_data', 'links') %}
  {% set report_url = report.report if report and report.report is defined else 'https://masjidbox.com/prayer-times/masjide-noorul-islam' %}

  **Next iqamah:** {{ states('sensor.masjidbox_noorul_islam_time_until_next_prayer') }}

  | Prayer | Athan | Iqamah |
  |:--|:--:|:--:|
  | Fajr | {{ states('sensor.masjidbox_noorul_islam_fajr_athan') }} | {{ states('sensor.masjidbox_noorul_islam_fajr_iqamah') }} |
  | Dhuhr | {{ states('sensor.masjidbox_noorul_islam_dhuhr_athan') }} | {{ states('sensor.masjidbox_noorul_islam_dhuhr_iqamah') }} |
  | Asr | {{ states('sensor.masjidbox_noorul_islam_asr_athan') }} | {{ states('sensor.masjidbox_noorul_islam_asr_iqamah') }} |
  | Maghrib | {{ states('sensor.masjidbox_noorul_islam_maghrib_athan') }} | {{ states('sensor.masjidbox_noorul_islam_maghrib_iqamah') }} |
  | Isha | {{ states('sensor.masjidbox_noorul_islam_isha_athan') }} | {{ states('sensor.masjidbox_noorul_islam_isha_iqamah') }} |

  **Sunrise:** {{ state_attr('sensor.masjidbox_noorul_islam_prayer_times_data', 'sunrise') }}

  [Report an error to Masjidbox]({{ report_url }}) · Prayer times provided by Masjidbox
```

Entity IDs use the masjid's name as Home Assistant's entity naming basis; confirm the generated IDs in **Developer Tools → States**.

## API behavior

The integration calls `GET /v1/masjids/{id}` and `GET /v1/masjids/{id}/prayer-times` during initial setup, then calls the daily prayer-times endpoint once per 24-hour coordinator interval. It does not search for masjids or poll every minute. The local countdown uses the masjid timetable and Home Assistant's configured timezone.
