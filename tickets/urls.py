from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("routes/", views.route_search_view, name="routes"),
    path("suburban/", views.suburban_search_view, name="suburban"),
    path("board/", views.station_board_view, name="board"),
    path("trains/", views.train_list, name="train_list"),
    path("book/<int:train_id>/", views.book_train, name="book_train"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="tickets/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("account/", views.account, name="account"),
    path("booking/<int:booking_id>/cancel/", views.cancel_booking, name="cancel_booking"),
]
