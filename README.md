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

Copy `custom_components/masjidbox_prayer_times` into `<config>/custom_components/`, then restart Home Assistant. Add **Prayer Times for Home Assistant** from **Settings → Devices & services → Add integration**. Enter your own approved Masjidbox developer API key and the masjid ID (`msj_…`).

The integration checks the key, masjid ID, and profile during setup, then fetches today's timetable. It refreshes the timetable every 24 hours. It exposes Athan and iqamah sensors for five prayers, sunrise, Hijri date, the Report an error URL, and a next-iqamah countdown sensor. The countdown updates every minute without another API request. Sensors are grouped under a device named after the masjid.

## Attribution requirement

When showing timetable data, display **“Prayer times provided by Masjidbox”** and the masjid's **Report an error** link beside the times, on the same screen. The integration exposes that URL as the `Report an error` sensor and as the `report_url` attribute on prayer sensors. Keep the link exactly as returned by Masjidbox.

Each user must follow Masjidbox's developer approval, quota, and project terms. A personal project is for the owner's household; do not republish prayer times. Never commit an API key to GitHub or put it in browser-side card code.

## Dashboard example

This example uses [Button Card](https://github.com/custom-cards/button-card) from HACS. Add a **Manual** card and replace the entity IDs/prefix marked `REPLACE_ME` with the generated entities shown in **Developer Tools → States**. The report link is read from the timetable response and shown in the footer beside the displayed times.

```yaml
type: custom:button-card
entity: sensor.REPLACE_ME_next_prayer
show_icon: false
show_state: false
show_name: false
styles:
  card:
    - padding: 22px
    - border-radius: 24px
    - color: "#f7f4ea"
    - background: "linear-gradient(145deg, #102b2a 0%, #173c37 55%, #1d5145 100%)"
    - box-shadow: "0 10px 30px rgba(0,0,0,0.24)"
    - font-family: "Arial, sans-serif"
  grid:
    - grid-template-areas: '"header" "countdown" "table" "footer"'
    - grid-template-columns: 1fr
    - row-gap: 14px
  custom_fields:
    header:
      - text-align: left
    countdown:
      - text-align: left
    table:
      - text-align: left
    footer:
      - text-align: left
custom_fields:
  header: |
    [[[ return `<div style="font-size:12px;letter-spacing:1.5px;text-transform:uppercase;color:#b8d6c7">Prayer timetable</div><div style="font-size:22px;font-weight:700;margin-top:4px">${entity.attributes.friendly_name || "Masjid prayer times"}</div>`; ]]]
  countdown: |
    [[[ return `<div style="background:rgba(255,255,255,0.09);border:1px solid rgba(255,255,255,0.12);border-radius:18px;padding:15px 18px"><div style="font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#b8d6c7">Next iqamah</div><div style="font-size:26px;font-weight:700;margin-top:5px">${entity.state}</div></div>`; ]]]
  table: |
    [[[ 
      const prefix = "sensor.REPLACE_ME_"; // Set this to the shared prefix of the prayer sensor entity IDs.
      const rows = [["Fajr","fajr"],["Dhuhr","dhuhr"],["Asr","asr"],["Maghrib","maghrib"],["Isha","isha"]];
      const get = (key) => states[prefix + key]?.state ?? "—";
      return `<div><div style="display:grid;grid-template-columns:1.2fr 1fr 1fr;padding:0 10px 8px;color:#b8d6c7;font-size:11px;letter-spacing:1px;text-transform:uppercase"><span>Salah</span><span style="text-align:center">Athan</span><span style="text-align:right">Iqamah</span></div>${rows.map(([label,key]) => `<div style="display:grid;grid-template-columns:1.2fr 1fr 1fr;align-items:center;padding:12px 10px;margin-top:5px;border-radius:13px;background:rgba(255,255,255,0.075)"><span style="font-weight:600">${label}</span><span style="text-align:center;font-variant-numeric:tabular-nums">${get(`${key}_athan`)}</span><span style="text-align:right;font-weight:700;color:#f4d58d;font-variant-numeric:tabular-nums">${get(`${key}_iqamah`)}</span></div>`).join("")}</div>`;
    ]]]
  footer: |
    [[[ 
      const data = states["sensor.REPLACE_ME_prayer_times_data"];
      const sunrise = data?.attributes?.sunrise ?? "—";
      const reportUrl = data?.attributes?.links?.report;
      return `<div style="display:flex;flex-direction:column;gap:8px;padding:4px 2px 0;color:#c8ddd2;font-size:12px"><div style="display:flex;justify-content:space-between;align-items:center"><span>Sunrise&nbsp; <b style="color:#fff">${sunrise}</b></span><span>Prayer times provided by Masjidbox</span></div>${reportUrl ? `<a href="${reportUrl}" target="_blank" rel="noopener" onclick="event.stopPropagation()" style="color:#f4d58d;text-decoration:underline">Report an error</a>` : ""}</div>`;
    ]]]
```

Replace `sensor.REPLACE_ME_next_prayer`, the `prefix` in the table, and `sensor.REPLACE_ME_prayer_times_data` with your actual entity IDs. Keep the Report an error URL exactly as returned by Masjidbox. The link must remain visible on the same card as the timetable.

## API behavior

The integration calls `GET /v1/masjids/{id}` and `GET /v1/masjids/{id}/prayer-times` during initial setup, then calls the daily prayer-times endpoint once per 24-hour coordinator interval. It does not search for masjids or poll every minute. The local countdown uses the masjid timetable and Home Assistant's configured timezone.
