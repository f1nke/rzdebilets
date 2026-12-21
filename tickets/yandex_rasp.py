import re
from datetime import datetime
from urllib.parse import urlencode
import requests
from django.conf import settings

RASP_SEARCH_URL = "https://api.rasp.yandex.net/v3.0/search/"
RASP_SUGGEST_URL = "https://suggests.rasp.yandex.net/all_suggests"

YANDEX_CODE_RE = re.compile(r"^[cs]\d+$", re.IGNORECASE)

# Популярные города для мгновенного сопоставления без лишнего запроса
CITY_CODES = {
    "москва": "c213",
    "санкт-петербург": "c2",
    "санкт петербург": "c2",
    "питер": "c2",
    "спб": "c2",
    "казань": "c43",
    "нижний новгород": "c47",
    "екатеринбург": "c54",
    "новосибирск": "c65",
    "сочи": "c239",
    "адлер": "c239",
    "краснодар": "c35",
    "самара": "c51",
    "ростов-на-дону": "c39",
    "ростов на дону": "c39",
    "ростов": "c39",
    "воронеж": "c193",
    "волгоград": "c38",
    "уфа": "c172",
    "пермь": "c50",
    "красноярск": "c62",
    "челябинск": "c56",
    "тюмень": "c55",
    "омск": "c66",
    "калининград": "c22",
    "ярославль": "c16",
    "тула": "c15",
    "тверь": "c14",
    "рязань": "c11",
    "владимир": "c192",
    "смоленск": "c12",
    "курск": "c8",
    "белгород": "c4",
    "мурманск": "c23",
    "архангельск": "c20",
    "петрозаводск": "c18",
    "псков": "c25",
    "великий новгород": "c24",
    "саратов": "c194",
    "пенза": "c49",
    "ульяновск": "c195",
    "ижевск": "c44",
    "киров": "c46",
    "чебоксары": "c45",
    "оренбург": "c48",
    "владивосток": "c75",
    "хабаровск": "c76",
    "иркутск": "c63",
    "томск": "c67",
    "барнаул": "c197",
    "кемерово": "c64",
    "симферополь": "c146",
    "севастополь": "c959",
    "минск": "c157",
}

# Станции МЦД (D1–D4) и основные станции Москвы и Московской области
MCD_STATIONS = {
    "D1": [
        "Одинцово", "Баковка", "Сколково", "Немчиновка", "Сетунь",
        "Рабочий Посёлок", "Кунцевская", "Славянский бульвар", "Фили",
        "Москва-Сити", "Беговая", "Белорусская", "Савёловская",
        "Тимирязевская", "Петровско-Разумовская", "Окружная", "Дегунино",
        "Бескудниково", "Лианозово", "Марк", "Новодачная", "Долгопрудная",
        "Водники", "Хлебниково", "Шереметьевская", "Лобня",
    ],
    "D2": [
        "Нахабино", "Аникеевка", "Опалиха", "Красногорская", "Павшино",
        "Пенягино", "Волоколамская", "Трикотажная", "Тушинская", "Щукинская",
        "Стрешнево", "Красный Балтиец", "Гражданская", "Дмитровская",
        "Марьина Роща", "Рижская", "Площадь Трёх Вокзалов", "Курская",
        "Москва-Товарная", "Калитники", "Новохохловская", "Текстильщики",
        "Печатники", "Люблино", "Депо", "Перерва", "Курьяново",
        "Москворечье", "Царицыно", "Покровское", "Красный Строитель",
        "Битца", "Бутово", "Щербинка", "Остафьево", "Силикатная", "Подольск",
    ],
    "D3": [
        "Зеленоград-Крюково", "Малино", "Фирсановская", "Сходня", "Подрезково",
        "Новоподрезково", "Молжаниново", "Химки", "Левобережная", "Ховрино",
        "Останкино", "Петровско-Разумовская", "Рижская", "Митьково",
        "Электрозаводская", "Перово", "Выхино", "Люберцы-1", "Ипподром",
    ],
    "D4": [
        "Апрелевка", "Победа", "Крёкшино", "Санино", "Кокошкино",
        "Толстопальцево", "Лесной Городок", "Внуково", "Мичуринец",
        "Переделкино", "Солнечная", "Мещёрская", "Очаково", "Аминьевская",
        "Матвеевское", "Минская", "Поклонная", "Кутузовская", "Москва-Сити",
        "Белорусская", "Савёловская", "Марьина Роща", "Площадь Трёх Вокзалов",
        "Курская", "Серп и Молот", "Нижегородская", "Чухлинка", "Кусково",
        "Новогиреево", "Реутов", "Никольское", "Салтыковская", "Кучино",
        "Ольгино", "Железнодорожная",
    ],
}

_EXTRA_MOSCOW_REGION_STATIONS = [
    # Вокзалы Москвы
    "Москва",
    "Москва (Ленинградский вокзал)",
    "Москва (Казанский вокзал)",
    "Москва (Ярославский вокзал)",
    "Москва (Курский вокзал)",
    "Москва (Белорусский вокзал)",
    "Москва (Киевский вокзал)",
    "Москва (Павелецкий вокзал)",
    "Москва (Савёловский вокзал)",
    "Москва (Рижский вокзал)",
    # Крупные станции Московской области
    "Балашиха",
    "Видное (Расторгуево)",
    "Воскресенск",
    "Голицыно",
    "Дмитров",
    "Домодедово",
    "Дубна",
    "Жуковский (Отдых)",
    "Ивантеевка",
    "Истра",
    "Кашира",
    "Клин",
    "Коломна",
    "Королёв (Подлипки-Дачные)",
    "Люберцы",
    "Можайск",
    "Мытищи",
    "Наро-Фоминск",
    "Ногинск",
    "Орехово-Зуево",
    "Пушкино",
    "Раменское",
    "Сергиев Посад",
    "Серпухов",
    "Солнечногорск (Подсолнечная)",
    "Ступино",
    "Фрязино",
    "Чехов",
    "Щёлково",
    "Электросталь",
]


def _build_moscow_stations_data() -> list[dict]:
    station_map: dict[str, dict] = {}
    for line_code, names in MCD_STATIONS.items():
        for name in names:
            entry = station_map.setdefault(name, {"name": name, "lines": []})
            if line_code not in entry["lines"]:
                entry["lines"].append(line_code)
    for name in _EXTRA_MOSCOW_REGION_STATIONS:
        station_map.setdefault(name, {"name": name, "lines": []})
    return list(station_map.values())


MOSCOW_REGION_STATIONS_DATA = _build_moscow_stations_data()
MOSCOW_REGION_STATIONS = [item["name"] for item in MOSCOW_REGION_STATIONS_DATA]

CURRENCY_SYMBOLS = {
    "RUB": "₽",
    "RUR": "₽",
    "USD": "$",
    "EUR": "€",
    "BYN": "Br",
    "KZT": "₸",
}


RAIL_PREFIXES = ("вкз.", "вкз ", "пл.", "пл ", "о.п.", "о.п ")
NON_RAIL_MARKERS = ("а/п", "аэропорт", "авт.ост.", "авт. ост.", "а/в", "автовокзал", "автостанц", "airport", "bus")


def _score_suggest_item(item: list, query_norm: str, prefer_rail: bool) -> tuple[int, str] | None:
    if not (isinstance(item, list) and item and isinstance(item[0], str)):
        return None
    code = item[0].strip().lower()
    if not YANDEX_CODE_RE.match(code):
        return None

    title = str(item[1] if len(item) > 1 else "").strip().lower().replace("ё", "е")
    desc = str(item[2] if len(item) > 2 else "").replace("\xa0", " ").strip().lower().replace("ё", "е")
    slug = str(item[3] if len(item) > 3 else "").strip().lower()

    if not prefer_rail:
        return (100 if title == query_norm else 50), code

    is_non_rail = any(m in desc or m in slug for m in NON_RAIL_MARKERS)
    is_rail = (
        desc.startswith(RAIL_PREFIXES)
        or "вкз." in desc
        or "пл." in desc
        or "о.п." in desc
        or "вокзал" in desc
        or "train-station" in slug
    )
    is_station_code = code.startswith("s")
    is_moscow = "москва" in desc or "московск" in desc
    is_exact = title == query_norm

    score = 0
    if is_non_rail:
        score -= 100
    if is_rail:
        score += 60
    if is_station_code and not is_non_rail:
        score += 20
    if is_moscow:
        score += 15
    if is_exact:
        score += 25
    elif title.startswith(query_norm):
        score += 10

    return score, code


def resolve_place_code(place: str, prefer_rail: bool = False) -> str:
    """Преобразует название города/станции в код Яндекс.Расписаний (например, c213 или s9602271)."""
    cleaned = place.strip()
    if YANDEX_CODE_RE.match(cleaned):
        return cleaned.lower()

    key = re.sub(r"\s+", " ", cleaned.lower())
    if key in CITY_CODES:
        return CITY_CODES[key]

    query_norm = key.replace("ё", "е")
    try:
        resp = requests.get(
            RASP_SUGGEST_URL,
            params={"format": "old", "part": cleaned},
            timeout=6,
        )
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and len(data) > 1 and isinstance(data[1], list):
            best_code = None
            best_score = None
            for item in data[1]:
                scored = _score_suggest_item(item, query_norm, prefer_rail=prefer_rail)
                if scored is None:
                    continue
                score, code = scored
                if best_score is None or score > best_score:
                    best_score = score
                    best_code = code
            if best_code:
                return best_code
    except requests.RequestException:
        pass

    raise ValueError(
        f"Не удалось найти станцию «{cleaned}». "
        "Выберите её из подсказок или введите более точное название."
    )


def _format_iso_datetime(value: str) -> tuple[str, str]:
    if not value:
        return "—", ""
    try:
        dt = datetime.fromisoformat(value)
        return dt.strftime("%H:%M"), dt.strftime("%d.%m.%Y")
    except ValueError:
        return value, ""


def _format_duration(seconds: int | float | None) -> str:
    if not seconds:
        return "—"
    total_minutes = int(seconds // 60)
    hours, minutes = divmod(total_minutes, 60)
    if hours and minutes:
        return f"{hours} ч {minutes} мин"
    if hours:
        return f"{hours} ч"
    return f"{minutes} мин"


def _extract_prices(tickets_info: dict | None) -> tuple[int | None, str, list[dict]]:
    if not isinstance(tickets_info, dict):
        return None, "₽", []

    places_out = []
    min_price = None
    min_symbol = "₽"

    for place in tickets_info.get("places") or []:
        if not isinstance(place, dict):
            continue
        price_obj = place.get("price") or {}
        whole = price_obj.get("whole")
        if whole is None:
            continue
        currency_code = (place.get("currency") or "RUB").upper()
        symbol = CURRENCY_SYMBOLS.get(currency_code, currency_code)
        whole_int = int(whole)
        if min_price is None or whole_int < min_price:
            min_price = whole_int
            min_symbol = symbol
        places_out.append({
            "name": place.get("name") or "Билет",
            "price": whole_int,
            "symbol": symbol,
        })

    places_out.sort(key=lambda item: item["price"])
    return min_price, min_symbol, places_out


def search_routes(
    origin: str,
    destination: str,
    date_ddmmyyyy: str,
    transport_type: str = "train",
) -> list[dict]:
    if not settings.YANDEX_RASP_API_KEY:
        raise ValueError(
            "Ключ YANDEX_RASP_API_KEY не задан в файле .env."
        )

    try:
        dt = datetime.strptime(date_ddmmyyyy, "%d.%m.%Y")
    except ValueError as exc:
        raise ValueError("Введите дату в формате ДД.ММ.ГГГГ, например 25.12.2026.") from exc

    prefer_rail = transport_type == "suburban"
    origin_code = resolve_place_code(origin, prefer_rail=prefer_rail)
    destination_code = resolve_place_code(destination, prefer_rail=prefer_rail)
    date_iso = dt.strftime("%Y-%m-%d")

    params = {
        "apikey": settings.YANDEX_RASP_API_KEY,
        "from": origin_code,
        "to": destination_code,
        "date": date_iso,
        "transport_types": transport_type,
        "format": "json",
        "lang": "ru_RU",
        "limit": 50,
    }

    try:
        resp = requests.get(RASP_SEARCH_URL, params=params, timeout=10)
    except requests.Timeout as exc:
        raise RuntimeError("Превышено время ожидания ответа от сервера расписаний.") from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Ошибка соединения с сервером расписаний: {exc}") from exc

    if resp.status_code in (401, 403):
        raise RuntimeError(
            "Сервис расписаний отклонил ключ (ошибка 401/403). Проверьте YANDEX_RASP_API_KEY в .env."
        )
    if resp.status_code >= 400:
        detail = ""
        try:
            err_json = resp.json()
            detail = err_json.get("error", {}).get("text", "")
        except ValueError:
            detail = ""
        msg = f"Ошибка получения расписания (HTTP {resp.status_code})"
        if detail:
            msg += f": {detail}"
        raise RuntimeError(msg)

    data = resp.json()
    buy_url = ""
    if transport_type == "train":
        buy_url = "https://rasp.yandex.ru/search/train/?" + urlencode({
            "fromId": origin_code,
            "fromName": origin.strip(),
            "toId": destination_code,
            "toName": destination.strip(),
            "when": date_iso,
        })

    routes = []
    for seg in data.get("segments", []):
        thread = seg.get("thread", {}) or {}
        dep_time, dep_date = _format_iso_datetime(seg.get("departure", ""))
        arr_time, arr_date = _format_iso_datetime(seg.get("arrival", ""))
        from_info = seg.get("from", {}) or {}
        to_info = seg.get("to", {}) or {}
        carrier = thread.get("carrier", {}) or {}
        min_price, price_symbol, places = _extract_prices(seg.get("tickets_info"))

        routes.append({
            "number": thread.get("number") or "—",
            "title": thread.get("title") or ("Электричка" if transport_type == "suburban" else "Поезд"),
            "carrier": carrier.get("title") or "",
            "departure_time": dep_time,
            "departure_date": dep_date,
            "arrival_time": arr_time,
            "arrival_date": arr_date,
            "from_title": from_info.get("title") or origin,
            "to_title": to_info.get("title") or destination,
            "duration": _format_duration(seg.get("duration")),
            "stops": seg.get("stops") or "",
            "min_price": min_price,
            "price_symbol": price_symbol,
            "places": places,
            "buy_url": buy_url,
        })
    return routes
