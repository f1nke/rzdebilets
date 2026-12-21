from django.conf import settings
from django.db import models

class Train(models.Model):
    number = models.CharField("Номер поезда", max_length=20)
    name = models.CharField("Название", max_length=100)
    departure_city = models.CharField("Откуда", max_length=100)
    arrival_city = models.CharField("Куда", max_length=100)
    departure_time = models.TimeField("Отправление")
    arrival_time = models.TimeField("Прибытие")
    travel_date = models.DateField("Дата отправления")
    duration = models.CharField("Время в пути", max_length=30)
    price = models.PositiveIntegerField("Цена от, ₽")
    seats = models.PositiveIntegerField("Свободные места", default=20)

    class Meta:
        ordering = ["departure_time"]
        verbose_name = "Поезд"
        verbose_name_plural = "Поезда"

    def __str__(self):
        return f"{self.number} — {self.departure_city} → {self.arrival_city}"


class Booking(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="bookings")
    train = models.ForeignKey(Train, on_delete=models.CASCADE, related_name="bookings")
    passenger_name = models.CharField("ФИО пассажира", max_length=150)
    created_at = models.DateTimeField("Дата бронирования", auto_now_add=True)
    status = models.CharField("Статус", max_length=30, default="Забронирован")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def __str__(self):
        return f"Бронь #{self.pk} — {self.passenger_name}"
