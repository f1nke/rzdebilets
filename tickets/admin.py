from django.contrib import admin
from .models import Train, Booking

@admin.register(Train)
class TrainAdmin(admin.ModelAdmin):
    list_display = ("number", "departure_city", "arrival_city",
                    "travel_date", "departure_time", "price", "seats")
    list_filter = ("travel_date", "departure_city", "arrival_city")
    search_fields = ("number", "departure_city", "arrival_city")

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "train", "passenger_name", "status", "created_at")
    list_filter = ("status", "created_at")
