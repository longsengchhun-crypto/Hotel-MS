from django.contrib import admin

from .models import Booking, Review


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "booking_code",
        "guest",
        "room",
        "check_in",
        "check_out",
        "status",
        "payment_status",
        "total_amount",
    )
    list_filter = ("status", "payment_status", "check_in", "room__room_type")
    search_fields = ("booking_code", "guest__email", "guest__profile__full_name", "room__room_number")
    readonly_fields = ("booking_code", "number_of_nights", "subtotal", "tax_amount", "service_fee", "total_amount")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("booking", "guest", "rating", "is_visible", "created_at")
    list_filter = ("rating", "is_visible")
    search_fields = ("comment", "guest__email")
