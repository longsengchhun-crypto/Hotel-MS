from django.contrib.auth import views as auth_views
from django.urls import path

from bookings import views as booking_views

from .forms import EmailAuthenticationForm
from . import views

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="accounts/login.html",
            authentication_form=EmailAuthenticationForm,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("my-bookings/", booking_views.my_bookings, name="my_bookings"),
]
