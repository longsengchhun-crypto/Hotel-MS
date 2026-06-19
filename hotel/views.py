from django.shortcuts import render

from bookings.models import Review
from rooms.models import Amenity, Room, RoomType


def home(request):
    featured_rooms = (
        Room.objects.filter(is_active=True, status=Room.AVAILABLE)
        .select_related("room_type")
        .prefetch_related("images", "amenities")[:6]
    )
    amenities = Amenity.objects.all()[:8]
    reviews = Review.objects.filter(is_visible=True).select_related("guest", "booking")[:3]
    room_types = RoomType.objects.all()
    return render(
        request,
        "hotel/home.html",
        {
            "featured_rooms": featured_rooms,
            "amenities": amenities,
            "reviews": reviews,
            "room_types": room_types,
        },
    )
