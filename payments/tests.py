from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from bookings.models import Booking
from hotel.models import HotelSetting
from rooms.models import Room, RoomType

from .models import Payment


class PaymentSyncTests(TestCase):
    def setUp(self):
        HotelSetting.objects.create(tax_percentage=Decimal("10.00"), service_fee_percentage=Decimal("5.00"))
        self.user = User.objects.create_user(username="guest@example.com", email="guest@example.com")
        room_type = RoomType.objects.create(name="Deluxe", description="Room", base_price=Decimal("100.00"))
        room = Room.objects.create(
            room_number="101",
            name="Deluxe King",
            room_type=room_type,
            description="Comfortable room",
            price_per_night=Decimal("100.00"),
            max_guests=2,
            bed_type="King",
        )
        self.booking = Booking.objects.create(
            guest=self.user,
            room=room,
            check_in=timezone.localdate() + timedelta(days=1),
            check_out=timezone.localdate() + timedelta(days=2),
            number_of_guests=1,
            status=Booking.CONFIRMED,
        )

    def test_submitted_payment_marks_booking_payment_submitted(self):
        Payment.objects.create(
            booking=self.booking,
            amount=self.booking.total_amount,
            payment_method=Payment.ABA_PAY,
            payment_status=Payment.SUBMITTED,
            reference_number="ABA-TEST",
        )

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.payment_status, Booking.PAYMENT_SUBMITTED)

    def test_paid_payment_marks_booking_paid(self):
        Payment.objects.create(
            booking=self.booking,
            amount=self.booking.total_amount,
            payment_method=Payment.CASH,
            payment_status=Payment.PAID,
        )

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.payment_status, Booking.PAID)
