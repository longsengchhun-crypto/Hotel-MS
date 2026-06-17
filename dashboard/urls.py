from django.urls import path

from . import views

urlpatterns = [
    path("", views.overview, name="dashboard"),
    path("bookings/", views.bookings, name="dashboard_bookings"),
    path("bookings/create/", views.booking_create, name="dashboard_booking_create"),
    path("bookings/<int:pk>/", views.booking_detail, name="dashboard_booking_detail"),
    path("rooms/", views.rooms, name="dashboard_rooms"),
    path("rooms/create/", views.room_create, name="dashboard_room_create"),
    path("rooms/<int:pk>/edit/", views.room_edit, name="dashboard_room_edit"),
    path("guests/", views.guests, name="dashboard_guests"),
    path("payments/", views.payments, name="dashboard_payments"),
    path("housekeeping/", views.housekeeping, name="dashboard_housekeeping"),
    path("maintenance/", views.maintenance, name="dashboard_maintenance"),
    path("reports/", views.reports, name="dashboard_reports"),
    path("staff/", views.staff, name="dashboard_staff"),
    path("settings/", views.settings, name="dashboard_settings"),
]
