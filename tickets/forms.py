import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Booking

STATION_RE = re.compile(r"^[А-Яа-яЁёA-Za-z0-9\s\-()]{2,80}$")


class RouteSearchForm(forms.Form):
    origin = forms.CharField(
        label="Откуда",
        max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Например, Москва"}),
    )
    destination = forms.CharField(
        label="Куда",
        max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Например, Санкт-Петербург"}),
    )
    departure_date = forms.DateField(
        label="Дата отправления",
        input_formats=["%d.%m.%Y", "%d-%m-%Y", "%d/%m/%Y"],
        error_messages={
            "invalid": "Введите дату в формате ДД.ММ.ГГГГ, например 25.12.2026.",
            "required": "Укажите дату отправления.",
        },
        widget=forms.TextInput(
            attrs={
                "placeholder": "ДД.ММ.ГГГГ",
                "class": "date-input",
                "inputmode": "numeric",
                "maxlength": "10",
                "autocomplete": "off",
            }
        ),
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


class SuburbanSearchForm(RouteSearchForm):
    origin = forms.CharField(
        label="Станция отправления",
        max_length=80,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Начните вводить станцию...",
                "autocomplete": "off",
                "class": "station-autocomplete-input",
            }
        ),
    )
    destination = forms.CharField(
        label="Станция прибытия",
        max_length=80,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Начните вводить станцию...",
                "autocomplete": "off",
                "class": "station-autocomplete-input",
            }
        ),
    )


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Электронная почта")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Логин"}


class StationBoardForm(forms.Form):
    EVENT_CHOICES = (
        ("departure", "Отправление"),
        ("arrival", "Прибытие"),
    )
    TRANSPORT_CHOICES = (
        ("", "Все"),
        ("train", "Поезда"),
        ("suburban", "Электрички"),
    )

    station = forms.CharField(
        label="Станция или вокзал",
        max_length=80,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Начните вводить станцию...",
                "autocomplete": "off",
                "class": "station-autocomplete-input",
            }
        ),
    )
    departure_date = forms.DateField(
        label="Дата",
        input_formats=["%d.%m.%Y", "%d-%m-%Y", "%d/%m/%Y"],
        error_messages={
            "invalid": "Введите дату в формате ДД.ММ.ГГГГ, например 25.12.2026.",
            "required": "Укажите дату.",
        },
        widget=forms.TextInput(
            attrs={
                "placeholder": "ДД.ММ.ГГГГ",
                "class": "date-input",
                "inputmode": "numeric",
                "maxlength": "10",
                "autocomplete": "off",
            }
        ),
    )
    event = forms.ChoiceField(
        label="Событие",
        choices=EVENT_CHOICES,
        required=False,
        initial="departure",
    )
    transport_type = forms.ChoiceField(
        label="Транспорт",
        choices=TRANSPORT_CHOICES,
        required=False,
        initial="",
    )

    def clean_station(self):
        value = self.cleaned_data["station"].strip()
        if not STATION_RE.match(value):
            raise forms.ValidationError(
                "Поле «Станция или вокзал» содержит недопустимые спецсимволы."
            )
        return value


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("passenger_name",)
        widgets = {
            "passenger_name": forms.TextInput(attrs={
                "placeholder": "Например, Иванов Иван Иванович"
            })
        }
