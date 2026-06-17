from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.permissions import is_dashboard_user
from hotel.notifications import notify_booking_created
from rooms.models import Room

from .forms import BookingCreateForm
from .models import Booking


@login_required
def create_booking(request, room_id):
    room = get_object_or_404(Room.objects.select_related("room_type").prefetch_related("images"), pk=room_id, is_active=True)
    initial = {
        "check_in": request.GET.get("check_in"),
        "check_out": request.GET.get("check_out"),
        "number_of_guests": request.GET.get("guests") or 1,
    }
    form = BookingCreateForm(request.POST or None, room=room, initial=initial)
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.room = room
        booking.guest = request.user
        booking.created_by = request.user
        booking.status = Booking.PENDING
        booking.payment_status = Booking.UNPAID
        try:
            booking.full_clean()
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            booking.save()
            dashboard_url = request.build_absolute_uri(reverse("dashboard_booking_detail", args=[booking.pk]))
            transaction.on_commit(lambda: notify_booking_created(booking, dashboard_url))
            messages.success(request, "Reservation request created. You can pay by QR now or wait for hotel confirmation.")
            return redirect("booking_confirmation", booking_code=booking.booking_code)
    return render(request, "bookings/booking_form.html", {"form": form, "room": room})


@login_required
def confirmation(request, booking_code):
    booking = get_object_or_404(
        Booking.objects.select_related("room", "guest", "room__room_type").prefetch_related("room__images"),
        booking_code=booking_code,
    )
    if booking.guest != request.user and not is_dashboard_user(request.user):
        raise PermissionDenied
    return render(request, "bookings/confirmation.html", {"booking": booking})


@login_required
def my_bookings(request):
    if request.method == "POST":
        booking = get_object_or_404(Booking, booking_code=request.POST.get("booking_code"), guest=request.user)
        if booking.can_cancel():
            booking.status = Booking.CANCELLED
            booking.save(update_fields=["status", "updated_at"])
            messages.success(request, "Booking cancelled.")
        else:
            messages.error(request, "This booking can no longer be cancelled online.")
        return redirect("my_bookings")

    bookings = (
        Booking.objects.filter(guest=request.user)
        .select_related("room", "room__room_type")
        .prefetch_related("room__images")
    )
    return render(request, "bookings/my_bookings.html", {"bookings": bookings})
