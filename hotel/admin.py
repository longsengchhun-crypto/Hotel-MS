from django.contrib import admin

from .models import HotelSetting


@admin.register(HotelSetting)
class HotelSettingAdmin(admin.ModelAdmin):
    list_display = ("hotel_name", "phone", "email", "tax_percentage", "service_fee_percentage", "updated_at")
