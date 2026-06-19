from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.utils.dateparse import parse_date

from bookings.models import Booking

from .models import Amenity, Room, RoomType


def room_list(request):
    rooms = Room.objects.filter(is_active=True).select_related("room_type").prefetch_related("images", "amenities")
    room_types = RoomType.objects.all()
    amenities = Amenity.objects.all()

    room_type = request.GET.get("room_type")
    guests = request.GET.get("guests")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    amenity = request.GET.get("amenity")
    available = request.GET.get("available")
    check_in_value = request.GET.get("check_in") or ""
    check_out_value = request.GET.get("check_out") or ""
    check_in = parse_date(check_in_value)
    check_out = parse_date(check_out_value)
    has_dates = bool(check_in_value or check_out_value)
    date_error = _date_search_error(check_in, check_out) if has_dates else ""
    has_date_search = check_in and check_out and not date_error

    if room_type:
        rooms = rooms.filter(room_type_id=room_type)
    guests_value = _safe_int(guests)
    min_price_value = _safe_decimal(min_price)
    max_price_value = _safe_decimal(max_price)

    if guests_value:
        rooms = rooms.filter(max_guests__gte=guests_value)
    if min_price_value is not None:
        rooms = rooms.filter(price_per_night__gte=min_price_value)
    if max_price_value is not None:
        rooms = rooms.filter(price_per_night__lte=max_price_value)
    if amenity:
        rooms = rooms.filter(amenities__id=amenity)
    if available or not has_date_search:
        rooms = rooms.filter(status=Room.AVAILABLE)
    if has_date_search:
        conflicts = Booking.objects.filter(
            status__in=Booking.blocking_statuses(),
            check_in__lt=check_out,
            check_out__gt=check_in,
        ).values("room_id")
        rooms = rooms.exclude(id__in=conflicts).filter(
            Q(status=Room.AVAILABLE) | Q(status=Room.CLEANING)
        )

    return render(
        request,
        "rooms/room_list.html",
        {
            "rooms": rooms.distinct(),
            "available_room_count": Room.objects.filter(is_active=True, status=Room.AVAILABLE).count(),
            "room_types": room_types,
            "amenities": amenities,
            "filters": request.GET,
            "has_date_search": has_date_search,
            "date_error": date_error,
        },
    )


def room_detail(request, pk):
    room = get_object_or_404(
        Room.objects.select_related("room_type").prefetch_related("images", "amenities"),
        pk=pk,
        is_active=True,
    )
    similar_rooms = (
        Room.objects.filter(is_active=True, room_type=room.room_type)
        .exclude(pk=room.pk)
        .select_related("room_type")
        .prefetch_related("images")[:3]
    )
    return render(request, "rooms/room_detail.html", {"room": room, "similar_rooms": similar_rooms})


def _safe_int(value):
    try:
        return int(value) if value else None
    except (TypeError, ValueError):
        return None


def _safe_decimal(value):
    try:
        return Decimal(value) if value not in {"", None} else None
    except (InvalidOperation, TypeError, ValueError):
        return None


def _date_search_error(check_in, check_out):
    if not check_in or not check_out:
        return "Please choose both arrival and departure dates."
    if check_in < timezone.localdate():
        return "Arrival date cannot be in the past."
    if check_out <= check_in:
        return "Departure date must be after arrival."
    return ""
