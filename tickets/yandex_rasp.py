from datetime import datetime
import requests
from django.conf import settings

RASP_SEARCH_URL = "https://api.rasp.yandex.net/v3.0/search/"


def search_routes(origin_code: str, destination_code: str, date_ddmmyyyy: str) -> list[dict]:
    dt = datetime.strptime(date_ddmmyyyy, "%d.%m.%Y")
    date_iso = dt.strftime("%Y-%m-%d")

    if not settings.YANDEX_RASP_API_KEY:
        return []

    params = {
        "apikey": settings.YANDEX_RASP_API_KEY,
        "from": origin_code,
        "to": destination_code,
        "date": date_iso,
        "transport_types": "train",
        "format": "json",
    }
    resp = requests.get(RASP_SEARCH_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    routes = []
    for seg in data.get("segments", []):
        thread = seg.get("thread", {})
        routes.append({
            "number": thread.get("number", ""),
            "title": thread.get("title", ""),
            "departure": seg.get("departure", ""),
            "arrival": seg.get("arrival", ""),
            "duration": seg.get("duration", 0),
        })
    return routes