from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("booking", "amount", "payment_method", "payment_status", "reference_number", "paid_at")
    list_filter = ("payment_method", "payment_status", "paid_at")
    search_fields = ("booking__booking_code", "reference_number", "note")
