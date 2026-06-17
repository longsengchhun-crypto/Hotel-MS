from django.urls import path

from . import views

urlpatterns = [
    path("create/<int:room_id>/", views.create_booking, name="booking_create"),
    path("confirmation/<str:booking_code>/", views.confirmation, name="booking_confirmation"),
]
