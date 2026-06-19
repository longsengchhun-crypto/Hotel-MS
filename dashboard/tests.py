from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from bookings.models import Booking
from bookings.services import apply_booking_action
from hotel.models import HotelSetting
from rooms.models import Room, RoomType


class DashboardBookingActionTests(TestCase):
    def setUp(self):
        HotelSetting.objects.create(tax_percentage=Decimal("10.00"), service_fee_percentage=Decimal("5.00"))
        self.staff = User.objects.create_user(username="manager@example.com", email="manager@example.com")
        self.guest = User.objects.create_user(username="guest@example.com", email="guest@example.com")
        room_type = RoomType.objects.create(name="Deluxe", description="Room", base_price=Decimal("90.00"))
        self.room = Room.objects.create(
            room_number="101",
            name="Deluxe King",
            room_type=room_type,
            description="Comfortable room",
            price_per_night=Decimal("90.00"),
            max_guests=2,
            bed_type="King",
        )

    def test_checked_in_booking_cannot_be_cancelled_by_dashboard_action(self):
        booking = Booking.objects.create(
            guest=self.guest,
            room=self.room,
            check_in=timezone.localdate(),
            check_out=timezone.localdate() + timedelta(days=1),
            number_of_guests=1,
            status=Booking.CHECKED_IN,
        )
        self.room.status = Room.OCCUPIED
        self.room.save(update_fields=["status", "updated_at"])

        success, _ = apply_booking_action(booking, "cancel", self.staff)

        booking.refresh_from_db()
        self.room.refresh_from_db()
        self.assertFalse(success)
        self.assertEqual(booking.status, Booking.CHECKED_IN)
        self.assertEqual(self.room.status, Room.OCCUPIED)

    def test_check_out_moves_room_to_cleaning(self):
        booking = Booking.objects.create(
            guest=self.guest,
            room=self.room,
            check_in=timezone.localdate(),
            check_out=timezone.localdate() + timedelta(days=1),
            number_of_guests=1,
            status=Booking.CHECKED_IN,
        )
        self.room.status = Room.OCCUPIED
        self.room.save(update_fields=["status", "updated_at"])

        success, _ = apply_booking_action(booking, "check_out", self.staff)

        booking.refresh_from_db()
        self.room.refresh_from_db()
        self.assertTrue(success)
        self.assertEqual(booking.status, Booking.CHECKED_OUT)
        self.assertEqual(self.room.status, Room.CLEANING)
