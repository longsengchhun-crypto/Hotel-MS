from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.utils import timezone

from bookings.models import Booking


class Payment(models.Model):
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"
    ABA_PAY = "aba_pay"
    CREDIT_CARD = "credit_card"
    OTHER = "other"

    METHOD_CHOICES = [
        (CASH, "Cash"),
        (BANK_TRANSFER, "Bank Transfer"),
        (ABA_PAY, "ABA Pay"),
        (CREDIT_CARD, "Credit Card"),
        (OTHER, "Other"),
    ]

    UNPAID = "unpaid"
    SUBMITTED = "submitted"
    PARTIALLY_PAID = "partially_paid"
    PAID = "paid"
    REFUNDED = "refunded"

    STATUS_CHOICES = [
        (UNPAID, "Unpaid"),
        (SUBMITTED, "Submitted"),
        (PARTIALLY_PAID, "Partially Paid"),
        (PAID, "Paid"),
        (REFUNDED, "Refunded"),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=30, choices=METHOD_CHOICES)
    payment_status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=PAID)
    reference_number = models.CharField(max_length=120, blank=True)
    note = models.TextField(blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.booking.booking_code} - {self.amount}"

    def save(self, *args, **kwargs):
        if self.payment_status == self.PAID and not self.paid_at:
            self.paid_at = timezone.now()
        super().save(*args, **kwargs)
        self.sync_booking_payment_status()

    def sync_booking_payment_status(self):
        payments = Payment.objects.filter(booking=self.booking)
        paid_total = payments.filter(payment_status=self.PAID).aggregate(total=Sum("amount")).get("total") or Decimal("0.00")
        submitted_total = (
            payments.filter(payment_status=self.SUBMITTED).aggregate(total=Sum("amount")).get("total") or Decimal("0.00")
        )
        if paid_total >= self.booking.total_amount:
            status = Booking.PAID
        elif paid_total > 0:
            status = Booking.PARTIALLY_PAID
        elif submitted_total > 0:
            status = Booking.PAYMENT_SUBMITTED
        else:
            status = Booking.UNPAID
        Booking.objects.filter(pk=self.booking_id).update(payment_status=status)
