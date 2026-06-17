from django.contrib import admin

from .models import Amenity, MaintenanceLog, Room, RoomImage, RoomType


class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 1


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("room_number", "name", "room_type", "price_per_night", "max_guests", "status", "is_active")
    list_filter = ("status", "room_type", "is_active", "amenities")
    search_fields = ("room_number", "name", "description")
    inlines = [RoomImageInline]


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "base_price")
    search_fields = ("name",)


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(MaintenanceLog)
class MaintenanceLogAdmin(admin.ModelAdmin):
    list_display = ("room", "issue_title", "status", "reported_by", "resolved_at", "created_at")
    list_filter = ("status", "room")
    search_fields = ("issue_title", "description", "room__room_number")
