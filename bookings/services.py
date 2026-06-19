from payments.models import Payment
from rooms.models import Room

from .models import Booking


def apply_booking_action(booking, action, user):
    actor = user.get_username() if getattr(user, "is_authenticated", False) else "staff"

    if action == "confirm" and booking.status == Booking.PENDING:
        booking.status = Booking.CONFIRMED
        booking.full_clean()
        booking.save(update_fields=["status", "updated_at"])
        return True, "Booking confirmed."

    if action == "cancel" and booking.can_staff_cancel():
        booking.status = Booking.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
        return True, "Booking cancelled."

    if action == "check_in" and booking.can_check_in():
        if booking.room.status == Room.OCCUPIED:
            return False, "Room is already occupied."
        if not booking.room.accepts_reservations:
            return False, "Room is not ready for check-in."
        booking.status = Booking.CHECKED_IN
        booking.room.status = Room.OCCUPIED
        booking.room.save(update_fields=["status", "updated_at"])
        booking.save(update_fields=["status", "updated_at"])
        return True, "Guest checked in."

    if action == "check_out" and booking.can_check_out():
        booking.status = Booking.CHECKED_OUT
        booking.room.status = Room.CLEANING
        booking.room.save(update_fields=["status", "updated_at"])
        booking.save(update_fields=["status", "updated_at"])
        return True, "Guest checked out and room moved to cleaning."

    if action == "mark_paid":
        verified = _verify_submitted_payments(booking, actor)
        if verified:
            return True, "Submitted payment verified."
        if booking.balance_due <= 0:
            return False, "Booking is already fully paid."
        Payment.objects.create(
            booking=booking,
            amount=booking.balance_due,
            payment_method=Payment.CASH,
            payment_status=Payment.PAID,
            note=f"Marked paid by {actor} from dashboard.",
        )
        return True, "Payment marked as paid."

    return False, "This action is not available for the booking's current state."


def _verify_submitted_payments(booking, actor):
    submitted_payments = booking.payments.filter(payment_status=Payment.SUBMITTED)
    if not submitted_payments.exists():
        return False

    for payment in submitted_payments:
        payment.payment_status = Payment.PAID
        payment.note = f"{payment.note}\nVerified by {actor} from dashboard.".strip()
        payment.save()
    return True
