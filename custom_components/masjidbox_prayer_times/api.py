from __future__ import annotations

import asyncio
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .const import API_BASE


class MasjidboxApiError(Exception):
    """Masjidbox API request or response error."""


def _get_json(url: str, api_key: str) -> dict:
    request = Request(
        url,
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read())
    except HTTPError as err:
        if err.code in (401, 403):
            raise MasjidboxApiError("invalid_auth") from err
        if err.code == 404:
            raise MasjidboxApiError("masjid_not_found") from err
        if err.code == 429:
            raise MasjidboxApiError("quota_or_rate_limit") from err
        raise MasjidboxApiError("cannot_connect") from err
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as err:
        raise MasjidboxApiError("cannot_connect") from err
    if not isinstance(payload, dict):
        raise MasjidboxApiError("invalid_response")
    return payload


async def fetch_masjid(api_key: str, masjid_id: str) -> dict:
    """Fetch today's published prayer times (which include the report link)."""
    if not masjid_id.startswith("msj_"):
        raise MasjidboxApiError("invalid_masjid_id")
    timetable, profile = await asyncio.gather(
        asyncio.to_thread(
            _get_json,
            f"{API_BASE}/masjids/{masjid_id}/prayer-times",
            api_key,
        ),
        asyncio.to_thread(_get_json, f"{API_BASE}/masjids/{masjid_id}", api_key),
    )
    if timetable.get("object") != "prayer_times" or not isinstance(
        timetable.get("prayers"), dict
    ):
        raise MasjidboxApiError("invalid_response")
    timetable["masjid_name"] = profile.get("name")
    return {"timetable": timetable}


async def fetch_timetable(api_key: str, masjid_id: str) -> dict:
    """Fetch only today's timetable for normal scheduled coordinator updates."""
    return await asyncio.to_thread(
        _get_json,
        f"{API_BASE}/masjids/{masjid_id}/prayer-times",
        api_key,
    )
