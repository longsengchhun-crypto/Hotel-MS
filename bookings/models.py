from decimal import Decimal
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from hotel.models import HotelSetting
from rooms.models import Room


class Booking(models.Model):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    CHECKED_OUT = "checked_out"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"

    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (CONFIRMED, "Confirmed"),
        (CHECKED_IN, "Checked In"),
        (CHECKED_OUT, "Checked Out"),
        (CANCELLED, "Cancelled"),
        (NO_SHOW, "No Show"),
    ]

    UNPAID = "unpaid"
    PAYMENT_SUBMITTED = "payment_submitted"
    PARTIALLY_PAID = "partially_paid"
    PAID = "paid"
    REFUNDED = "refunded"

    PAYMENT_STATUS_CHOICES = [
        (UNPAID, "Unpaid"),
        (PAYMENT_SUBMITTED, "Payment Submitted"),
        (PARTIALLY_PAID, "Partially Paid"),
        (PAID, "Paid"),
        (REFUNDED, "Refunded"),
    ]

    booking_code = models.CharField(max_length=30, unique=True, editable=False)
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings")
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="bookings")
    check_in = models.DateField()
    check_out = models.DateField()
    number_of_guests = models.PositiveSmallIntegerField(default=1)
    number_of_nights = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    service_fee = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=PENDING)
    payment_status = models.CharField(max_length=30, choices=PAYMENT_STATUS_CHOICES, default=UNPAID)
    special_request = models.TextField(blank=True)
    internal_note = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_bookings",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["room", "check_in", "check_out"]),
            models.Index(fields=["booking_code"]),
            models.Index(fields=["status", "payment_status"]),
        ]

    def __str__(self):
        return self.booking_code

    @classmethod
    def blocking_statuses(cls):
        return [cls.PENDING, cls.CONFIRMED, cls.CHECKED_IN]

    def clean(self):
        errors = {}
        if self.check_in and self.check_out and self.check_out <= self.check_in:
            errors["check_out"] = "Check-out date must be after check-in date."

        if self.room_id and self.number_of_guests and self.number_of_guests > self.room.max_guests:
            errors["number_of_guests"] = f"This room allows up to {self.room.max_guests} guests."

        if self.room_id and self.check_in and self.check_out and self.status in self.blocking_statuses():
            conflicts = Booking.objects.filter(
                room=self.room,
                status__in=self.blocking_statuses(),
                check_in__lt=self.check_out,
                check_out__gt=self.check_in,
            ).exclude(pk=self.pk)
            if conflicts.exists():
                errors["room"] = "This room is already booked for the selected date range."

        if errors:
            raise ValidationError(errors)

    def calculate_totals(self):
        if not self.check_in or not self.check_out or not self.room_id:
            return
        nights = max((self.check_out - self.check_in).days, 0)
        self.number_of_nights = nights
        subtotal = self.room.price_per_night * Decimal(nights)
        setting = HotelSetting.current()
        self.subtotal = subtotal.quantize(Decimal("0.01"))
        self.tax_amount = (subtotal * setting.tax_percentage / Decimal("100")).quantize(Decimal("0.01"))
        self.service_fee = (subtotal * setting.service_fee_percentage / Decimal("100")).quantize(Decimal("0.01"))
        self.total_amount = (self.subtotal + self.tax_amount + self.service_fee).quantize(Decimal("0.01"))

    def save(self, *args, **kwargs):
        if not self.booking_code:
            self.booking_code = self._generate_booking_code()
        self.calculate_totals()
        super().save(*args, **kwargs)

    def _generate_booking_code(self):
        while True:
            code = f"DPP-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"
            if not Booking.objects.filter(booking_code=code).exists():
                return code

    def can_cancel(self):
        return self.status in {self.PENDING, self.CONFIRMED} and self.check_in > timezone.localdate()

    def can_staff_cancel(self):
        return self.status in {self.PENDING, self.CONFIRMED}

    def can_check_in(self):
        today = timezone.localdate()
        return self.status == self.CONFIRMED and self.check_in <= today < self.check_out

    def can_check_out(self):
        return self.status == self.CHECKED_IN

    @property
    def paid_total(self):
        from payments.models import Payment

        return (
            self.payments.filter(payment_status=Payment.PAID).aggregate(total=models.Sum("amount")).get("total")
            or Decimal("0.00")
        )

    @property
    def balance_due(self):
        return max(self.total_amount - self.paid_total, Decimal("0.00"))


class Review(models.Model):
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="review")
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.rating}/10 by {self.guest}"
