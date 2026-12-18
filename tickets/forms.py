from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Booking
import re

STATION_RE = re.compile(r"^[А-Яа-яЁёA-Za-z0-9\s\-]{2,80}$")


class RouteSearchForm(forms.Form):
    origin = forms.CharField(
        label="Откуда",
        max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Москва или s2000002"}),
    )
    destination = forms.CharField(
        label="Куда",
        max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Санкт-Петербург или s2004000"}),
    )
    departure_date = forms.DateField(
        label="Дата отправки",
        input_formats=["%d.%m.%Y"],
        widget=forms.TextInput(attrs={"placeholder": "12.12.2026"}),
    )

    def _clean_station(self, value: str, field_name: str) -> str:
        value = value.strip()
        if not STATION_RE.match(value):
            raise forms.ValidationError(
                f"Поле «{field_name}» содержит недопустимые спецсимволы."
            )
        return value

    def clean_origin(self):
        return self._clean_station(self.cleaned_data["origin"], "Откуда")

    def clean_destination(self):
        return self._clean_station(self.cleaned_data["destination"], "Куда")


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Электронная почта")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Логин"}

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("passenger_name",)
        widgets = {
            "passenger_name": forms.TextInput(attrs={
                "placeholder": "Например, Иванов Иван Иванович"
            })
        }
