from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking
from hotel.models import HotelSetting

from .models import Room, RoomType


class RoomAvailabilityTests(TestCase):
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

    def test_room_availability_rejects_invalid_ranges(self):
        today = timezone.localdate()

        self.assertFalse(self.room.is_available_for_dates(today, today))
        self.assertFalse(self.room.is_available_for_dates(today + timedelta(days=1), today))

    def test_room_availability_rejects_conflicting_booking(self):
        start = timezone.localdate() + timedelta(days=3)
        Booking.objects.create(
            guest=self.user,
            room=self.room,
            check_in=start,
            check_out=start + timedelta(days=2),
            number_of_guests=1,
            status=Booking.CONFIRMED,
        )

        self.assertFalse(self.room.is_available_for_dates(start + timedelta(days=1), start + timedelta(days=3)))

    def test_room_search_reports_invalid_dates(self):
        today = timezone.localdate()
        response = self.client.get(
            reverse("room_list"),
            {"check_in": today + timedelta(days=2), "check_out": today + timedelta(days=1)},
        )

        self.assertContains(response, "Departure date must be after arrival.")
