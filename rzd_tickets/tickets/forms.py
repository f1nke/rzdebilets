from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Booking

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
