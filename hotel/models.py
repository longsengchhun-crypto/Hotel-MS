from datetime import time
from decimal import Decimal

from django.db import models


class HotelSetting(models.Model):
    hotel_name = models.CharField(max_length=180, default="Daun Penh Palace Boutique")
    address = models.CharField(
        max_length=255,
        default="Street 19z, Daun Penh, Phnom Penh, Cambodia",
    )
    phone = models.CharField(max_length=40, default="+855 12 345 678")
    email = models.EmailField(default="reservations@daunpenhpalace.com")
    logo = models.ImageField(upload_to="hotel/", blank=True, null=True)
    description = models.TextField(
        default=(
            "A calm boutique stay in the heart of Daun Penh, close to Phnom Penh's "
            "historic riverside, cafes, and cultural landmarks."
        )
    )
    hero_image_url = models.URLField(
        blank=True,
        default="https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1800&q=80",
    )
    location_rating = models.DecimalField(max_digits=3, decimal_places=1, default=Decimal("9.1"))
    guest_rating = models.DecimalField(max_digits=3, decimal_places=1, default=Decimal("8.5"))
    check_in_time = models.TimeField(default=time(14, 0))
    check_out_time = models.TimeField(default=time(12, 0))
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("10.00"))
    service_fee_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("5.00"))
    payment_account_name = models.CharField(max_length=160, blank=True, default="Daun Penh Palace Boutique")
    payment_account_number = models.CharField(max_length=80, blank=True, default="")
    payment_qr_image = models.ImageField(upload_to="payments/", blank=True, null=True)
    payment_qr_image_url = models.URLField(blank=True, default="")
    payment_instructions = models.TextField(
        blank=True,
        default="Scan the QR code, pay the exact booking total, then submit the bank reference number.",
    )
    cancellation_policy = models.TextField(
        blank=True,
        default="Free cancellation up to 48 hours before check-in. Late cancellations may be charged one night.",
    )
    terms_and_conditions = models.TextField(
        blank=True,
        default="Guests must present a valid ID or passport at check-in. Quiet hours begin at 10:00 PM.",
    )
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Hotel setting"
        verbose_name_plural = "Hotel settings"

    def __str__(self):
        return self.hotel_name

    @classmethod
    def current(cls):
        setting, _ = cls.objects.get_or_create(pk=1)
        return setting
