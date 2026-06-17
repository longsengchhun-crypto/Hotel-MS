from .models import HotelSetting


def hotel_settings(request):
    return {"hotel_config": HotelSetting.current()}
