from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from hotel.models import HotelSetting
from rooms.models import Room, RoomType

from .forms import BookingCreateForm
from .models import Booking


class BookingLogicTests(TestCase):
    def setUp(self):
        HotelSetting.objects.create(tax_percentage=Decimal("10.00"), service_fee_percentage=Decimal("5.00"))
        self.user = User.objects.create_user(username="guest@example.com", email="guest@example.com")
        room_type = RoomType.objects.create(name="Deluxe", description="Room", base_price=Decimal("50.00"))
        self.room = Room.objects.create(
            room_number="101",
            name="Deluxe King",
            room_type=room_type,
            description="Comfortable room",
            price_per_night=Decimal("50.00"),
            max_guests=2,
            bed_type="King",
        )

    def test_booking_totals_are_calculated(self):
        booking = Booking(
            guest=self.user,
            room=self.room,
            check_in=timezone.localdate() + timedelta(days=1),
            check_out=timezone.localdate() + timedelta(days=3),
            number_of_guests=2,
            status=Booking.CONFIRMED,
        )
        booking.full_clean()
        booking.save()
        self.assertEqual(booking.number_of_nights, 2)
        self.assertEqual(booking.subtotal, Decimal("100.00"))
        self.assertEqual(booking.tax_amount, Decimal("10.00"))
        self.assertEqual(booking.service_fee, Decimal("5.00"))
        self.assertEqual(booking.total_amount, Decimal("115.00"))

    def test_double_booking_same_room_is_blocked(self):
        start = timezone.localdate() + timedelta(days=5)
        first = Booking(
            guest=self.user,
            room=self.room,
            check_in=start,
            check_out=start + timedelta(days=2),
            number_of_guests=1,
            status=Booking.CONFIRMED,
        )
        first.full_clean()
        first.save()

        second = Booking(
            guest=self.user,
            room=self.room,
            check_in=start + timedelta(days=1),
            check_out=start + timedelta(days=3),
            number_of_guests=1,
            status=Booking.PENDING,
        )
        with self.assertRaises(ValidationError):
            second.full_clean()

    def test_public_booking_form_rejects_past_check_in(self):
        today = timezone.localdate()
        form = BookingCreateForm(
            data={
                "check_in": today - timedelta(days=1),
                "check_out": today + timedelta(days=1),
                "number_of_guests": 1,
                "special_request": "",
            },
            room=self.room,
        )

        self.assertFalse(form.is_valid())
        self.assertIn("check_in", form.errors)
