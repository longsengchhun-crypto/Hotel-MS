from django.conf import settings

from .models import HotelSetting


def hotel_settings(request):
    return {
        "hotel_config": HotelSetting.current(),
        "static_version": settings.STATIC_VERSION,
    }
