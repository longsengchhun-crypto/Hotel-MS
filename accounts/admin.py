from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("display_name", "user", "role", "phone", "nationality", "updated_at")
    list_filter = ("role", "nationality")
    search_fields = ("full_name", "user__email", "phone", "passport_or_id")
