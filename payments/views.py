from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.permissions import is_dashboard_user
from bookings.models import Booking
from hotel.models import HotelSetting
from hotel.notifications import notify_payment_submitted

from .forms import PaymentSubmissionForm
from .models import Payment


@login_required
def submit_payment(request, booking_code):
    booking = get_object_or_404(
        Booking.objects.select_related("guest", "guest__profile", "room", "room__room_type").prefetch_related("payments"),
        booking_code=booking_code,
    )
    if booking.guest != request.user and not is_dashboard_user(request.user):
        raise PermissionDenied
    if booking.status == Booking.CANCELLED:
        messages.error(request, "Cancelled bookings cannot receive online payment.")
        return redirect("booking_confirmation", booking_code=booking.booking_code)

    existing_submission = booking.payments.filter(payment_status=Payment.SUBMITTED).first()
    balance_due = booking.balance_due
    form = PaymentSubmissionForm(request.POST or None)
    if request.method == "POST":
        if existing_submission:
            messages.info(request, "A payment reference has already been submitted for this booking.")
            return redirect("booking_confirmation", booking_code=booking.booking_code)
        if balance_due <= 0:
            messages.success(request, "This booking is already fully paid.")
            return redirect("booking_confirmation", booking_code=booking.booking_code)
        if form.is_valid():
            payment = Payment.objects.create(
                booking=booking,
                amount=balance_due,
                payment_method=form.cleaned_data["payment_method"],
                payment_status=Payment.SUBMITTED,
                reference_number=form.cleaned_data["reference_number"],
                note=form.cleaned_data["note"],
            )
            dashboard_url = request.build_absolute_uri(reverse("dashboard_booking_detail", args=[booking.pk]))
            transaction.on_commit(lambda: notify_payment_submitted(payment, dashboard_url))
            messages.success(request, "Payment reference submitted. The hotel team has been notified.")
            return redirect("booking_confirmation", booking_code=booking.booking_code)

    setting = HotelSetting.current()
    qr_source = setting.payment_qr_image.url if setting.payment_qr_image else setting.payment_qr_image_url
    return render(
        request,
        "payments/submit_payment.html",
        {
            "booking": booking,
            "balance_due": balance_due,
            "existing_submission": existing_submission,
            "form": form,
            "qr_source": qr_source,
            "setting": setting,
        },
    )
