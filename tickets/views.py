from datetime import date
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from .models import Train, Booking
from .forms import RegisterForm, BookingForm, RouteSearchForm
from .yandex_rasp import search_routes
from django.conf import settings
from django.shortcuts import render


def routes_view(request):
    context = {
        "yandex_maps_api_key": settings.YANDEX_MAPS_API_KEY,
    }
    return render(request, "tickets/routes.html", context)

def route_search_view(request):
    routes = []
    api_error = None
    form = RouteSearchForm(initial={"departure_date": "12.12.2026"})

    if request.method == "GET" and any(k in request.GET for k in ("origin", "destination", "departure_date")):
        form = RouteSearchForm(request.GET)
        if form.is_valid():
            date_str = form.cleaned_data["departure_date"].strftime("%d.%m.%Y")
            try:
                routes = search_routes(
                    form.cleaned_data["origin"],
                    form.cleaned_data["destination"],
                    date_str,
                )
            except Exception as e:
                print("RASP ERROR:", repr(e))
                api_error = f"Не удалось получить маршруты от API Яндекса: {e}"#времяное решение

    return render(
        request,
        "tickets/routes.html",
        {
            "form": form,
            "routes": routes,
            "api_error": api_error,
            "yandex_maps_api_key": settings.YANDEX_MAPS_API_KEY,
        },
    )

def home(request):
    return render(request, "tickets/home.html")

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
        parsed = parse_date(travel_date)
        if parsed:
            trains = trains.filter(travel_date=parsed)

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
            if train.seats < 1:
                messages.error(request, "Свободных мест больше нет.")
                return redirect("train_list")
            booking = form.save(commit=False)
            booking.user = request.user
            booking.train = train
            booking.save()
            train.seats -= 1
            train.save(update_fields=["seats"])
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
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    if request.method == "POST":
        train = booking.train
        train.seats += 1
        train.save(update_fields=["seats"])
        booking.delete()
        messages.success(request, "Бронирование отменено.")
    return redirect("account")
