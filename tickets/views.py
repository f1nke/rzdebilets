import time
from datetime import date, datetime, timedelta
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from .forms import (
    RegisterForm,
    BookingForm,
    RouteSearchForm,
    SuburbanSearchForm,
    StationBoardForm,
)
from .models import Train, Booking
from .yandex_rasp import (
    search_routes,
    fetch_station_schedule,
    MOSCOW_REGION_STATIONS,
    MOSCOW_REGION_STATIONS_DATA,
)

_PREVIEW_CACHE = {"ts": 0.0, "date": "", "routes": []}

POPULAR_ROUTES = [
    ("Москва", "Санкт-Петербург"),
    ("Санкт-Петербург", "Москва"),
    ("Москва", "Казань"),
    ("Москва", "Нижний Новгород"),
    ("Москва", "Сочи"),
]

POPULAR_SUBURBAN = [
    ("Москва", "Подольск"),
    ("Москва", "Мытищи"),
    ("Москва", "Химки"),
    ("Москва", "Одинцово"),
    ("Москва", "Люберцы"),
    ("Москва", "Домодедово"),
]

POPULAR_BOARD_STATIONS = [
    "Москва (Курский вокзал)",
    "Москва (Белорусский вокзал)",
    "Москва (Киевский вокзал)",
    "Москва (Казанский вокзал)",
    "Москва (Ярославский вокзал)",
    "Одинцово",
    "Подольск",
]


def _parse_user_date(raw_date: str):
    """Парсит дату в формате ДД.ММ.ГГГГ (приоритет) или YYYY-MM-DD."""
    cleaned = raw_date.strip()
    if not cleaned:
        return None
    for fmt in ("%d.%m.%Y", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    return parse_date(cleaned)


def route_search_view(request):
    routes = []
    api_error = None
    searched = False
    map_origin = ""
    map_destination = ""
    today = date.today()
    today_str = today.strftime("%d.%m.%Y")
    tomorrow_str = (today + timedelta(days=1)).strftime("%d.%m.%Y")
    after_3_str = (today + timedelta(days=3)).strftime("%d.%m.%Y")
    form = RouteSearchForm(initial={"departure_date": today_str})

    if request.method == "GET" and any(
        k in request.GET for k in ("origin", "destination", "departure_date")
    ):
        searched = True
        form = RouteSearchForm(request.GET)
        if form.is_valid():
            map_origin = form.cleaned_data["origin"]
            map_destination = form.cleaned_data["destination"]
            date_str = form.cleaned_data["departure_date"].strftime("%d.%m.%Y")
            try:
                routes = search_routes(
                    map_origin,
                    map_destination,
                    date_str,
                    transport_type="train",
                )
            except (ValueError, RuntimeError) as exc:
                api_error = str(exc)

    return render(
        request,
        "tickets/routes.html",
        {
            "form": form,
            "routes": routes,
            "searched": searched,
            "api_error": api_error,
            "popular_routes": POPULAR_ROUTES,
            "today_str": today_str,
            "tomorrow_str": tomorrow_str,
            "after_3_str": after_3_str,
            "map_origin": map_origin,
            "map_destination": map_destination,
            "rasp_api_configured": bool(settings.YANDEX_RASP_API_KEY),
            "yandex_maps_api_key": settings.YANDEX_MAPS_API_KEY,
        },
    )


def suburban_search_view(request):
    routes = []
    api_error = None
    searched = False
    today = date.today()
    today_str = today.strftime("%d.%m.%Y")
    tomorrow_str = (today + timedelta(days=1)).strftime("%d.%m.%Y")
    after_3_str = (today + timedelta(days=3)).strftime("%d.%m.%Y")
    form = SuburbanSearchForm(initial={"departure_date": today_str})

    if request.method == "GET" and any(
        k in request.GET for k in ("origin", "destination", "departure_date")
    ):
        searched = True
        form = SuburbanSearchForm(request.GET)
        if form.is_valid():
            date_str = form.cleaned_data["departure_date"].strftime("%d.%m.%Y")
            try:
                routes = search_routes(
                    form.cleaned_data["origin"],
                    form.cleaned_data["destination"],
                    date_str,
                    transport_type="suburban",
                )
            except (ValueError, RuntimeError) as exc:
                api_error = str(exc)

    return render(
        request,
        "tickets/suburban.html",
        {
            "form": form,
            "routes": routes,
            "searched": searched,
            "api_error": api_error,
            "stations": MOSCOW_REGION_STATIONS,
            "stations_data": MOSCOW_REGION_STATIONS_DATA,
            "popular_suburban": POPULAR_SUBURBAN,
            "today_str": today_str,
            "tomorrow_str": tomorrow_str,
            "after_3_str": after_3_str,
            "rasp_api_configured": bool(settings.YANDEX_RASP_API_KEY),
        },
    )


def station_board_view(request):
    schedule = []
    station_info = None
    api_error = None
    searched = False
    today = date.today()
    today_str = today.strftime("%d.%m.%Y")
    tomorrow_str = (today + timedelta(days=1)).strftime("%d.%m.%Y")
    after_3_str = (today + timedelta(days=3)).strftime("%d.%m.%Y")
    form = StationBoardForm(
        initial={
            "departure_date": today_str,
            "event": "departure",
            "transport_type": "",
        }
    )

    if request.method == "GET" and any(
        k in request.GET for k in ("station", "departure_date", "event", "transport_type")
    ):
        searched = True
        form = StationBoardForm(request.GET)
        if form.is_valid():
            date_str = form.cleaned_data["departure_date"].strftime("%d.%m.%Y")
            event = form.cleaned_data.get("event") or "departure"
            transport_type = form.cleaned_data.get("transport_type") or ""
            try:
                station_info, schedule = fetch_station_schedule(
                    form.cleaned_data["station"],
                    date_str,
                    event=event,
                    transport_type=transport_type,
                )
            except (ValueError, RuntimeError) as exc:
                api_error = str(exc)

    return render(
        request,
        "tickets/board.html",
        {
            "form": form,
            "station_info": station_info,
            "schedule": schedule,
            "searched": searched,
            "api_error": api_error,
            "stations_data": MOSCOW_REGION_STATIONS_DATA,
            "popular_stations": POPULAR_BOARD_STATIONS,
            "today_str": today_str,
            "tomorrow_str": tomorrow_str,
            "after_3_str": after_3_str,
            "event": request.GET.get("event", "departure"),
            "rasp_api_configured": bool(settings.YANDEX_RASP_API_KEY),
        },
    )


def home(request):
    today = date.today()
    today_str = today.strftime("%d.%m.%Y")
    tomorrow_str = (today + timedelta(days=1)).strftime("%d.%m.%Y")
    after_3_str = (today + timedelta(days=3)).strftime("%d.%m.%Y")
    preview_routes = []
    preview_error = None
    rasp_configured = bool(settings.YANDEX_RASP_API_KEY)

    if rasp_configured:
        now = time.time()
        if _PREVIEW_CACHE["date"] == today_str and now - _PREVIEW_CACHE["ts"] < 600:
            preview_routes = _PREVIEW_CACHE["routes"]
        else:
            try:
                all_routes = search_routes(
                    "Москва", "Санкт-Петербург", today_str, transport_type="train"
                )
                preview_routes = all_routes[:6]
                _PREVIEW_CACHE.update(ts=now, date=today_str, routes=preview_routes)
            except (ValueError, RuntimeError) as exc:
                preview_error = str(exc)

    return render(
        request,
        "tickets/home.html",
        {
            "default_date": today_str,
            "today_str": today_str,
            "tomorrow_str": tomorrow_str,
            "after_3_str": after_3_str,
            "popular_routes": POPULAR_ROUTES,
            "preview_routes": preview_routes,
            "preview_error": preview_error,
            "rasp_api_configured": rasp_configured,
        },
    )


def train_list(request):
    trains = Train.objects.all()
    departure = request.GET.get("from", "").strip()
    arrival = request.GET.get("to", "").strip()
    travel_date = request.GET.get("date", "").strip()

    if departure:
        trains = trains.filter(departure_city__icontains=departure)
    if arrival:
        trains = trains.filter(arrival_city__icontains=arrival)
    if travel_date:
        parsed = _parse_user_date(travel_date)
        if parsed:
            trains = trains.filter(travel_date=parsed)
            travel_date = parsed.strftime("%d.%m.%Y")

    return render(request, "tickets/train_list.html", {
        "trains": trains,
        "departure": departure,
        "arrival": arrival,
        "travel_date": travel_date,
    })


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Аккаунт успешно создан!")
            return redirect("account")
    else:
        form = RegisterForm()
    return render(request, "tickets/register.html", {"form": form})


@login_required
def book_train(request, train_id):
    train = get_object_or_404(Train, pk=train_id)
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                updated = Train.objects.filter(pk=train.pk, seats__gt=0).update(
                    seats=F("seats") - 1
                )
                if not updated:
                    messages.error(request, "Свободных мест больше нет.")
                    return redirect("train_list")
                booking = form.save(commit=False)
                booking.user = request.user
                booking.train = train
                booking.save()
            messages.success(request, "Демонстрационная бронь создана.")
            return redirect("account")
    else:
        form = BookingForm()
    return render(request, "tickets/book.html", {"train": train, "form": form})


@login_required
def account(request):
    bookings = Booking.objects.filter(user=request.user).select_related("train")
    return render(request, "tickets/account.html", {"bookings": bookings})


@login_required
def cancel_booking(request, booking_id):
    if request.method == "POST":
        with transaction.atomic():
            booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
            Train.objects.filter(pk=booking.train_id).update(seats=F("seats") + 1)
            booking.delete()
        messages.success(request, "Бронирование отменено.")
    return redirect("account")
