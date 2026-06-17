from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.forms import StaffUserForm
from accounts.models import Profile
from accounts.permissions import STAFF_ROLES, dashboard_required, role_required
from bookings.forms import DashboardBookingForm
from bookings.models import Booking
from hotel.forms import HotelSettingForm
from hotel.models import HotelSetting
from payments.forms import PaymentForm
from payments.models import Payment
from rooms.forms import MaintenanceLogForm, RoomForm, RoomImageFormSet
from rooms.models import MaintenanceLog, Room


@dashboard_required
def overview(request):
    today = timezone.localdate()
    month_start = today.replace(day=1)
    paid_revenue = (
        Payment.objects.filter(payment_status=Payment.PAID, paid_at__date__gte=month_start)
        .aggregate(total=Sum("amount"))
        .get("total")
        or Decimal("0.00")
    )
    stats = {
        "total_bookings": Booking.objects.count(),
        "today_checkins": Booking.objects.filter(check_in=today, status__in=[Booking.CONFIRMED, Booking.CHECKED_IN]).count(),
        "today_checkouts": Booking.objects.filter(check_out=today, status=Booking.CHECKED_IN).count(),
        "available_rooms": Room.objects.filter(status=Room.AVAILABLE, is_active=True).count(),
        "occupied_rooms": Room.objects.filter(status=Room.OCCUPIED, is_active=True).count(),
        "monthly_revenue": paid_revenue,
        "pending_payments": Booking.objects.filter(
            payment_status__in=[Booking.UNPAID, Booking.PAYMENT_SUBMITTED, Booking.PARTIALLY_PAID]
        ).count(),
        "cancelled_bookings": Booking.objects.filter(status=Booking.CANCELLED).count(),
    }
    recent_bookings = Booking.objects.select_related("guest", "guest__profile", "room").order_by("-created_at")[:8]
    return render(request, "dashboard/overview.html", {"stats": stats, "recent_bookings": recent_bookings})


@dashboard_required
def bookings(request):
    booking_list = Booking.objects.select_related("guest", "guest__profile", "room", "room__room_type")
    q = request.GET.get("q", "")
    status = request.GET.get("status", "")
    payment_status = request.GET.get("payment_status", "")
    date_from = request.GET.get("date_from", "")
    date_to = request.GET.get("date_to", "")
    if q:
        booking_list = booking_list.filter(
            Q(booking_code__icontains=q)
            | Q(guest__email__icontains=q)
            | Q(guest__profile__full_name__icontains=q)
            | Q(room__room_number__icontains=q)
        )
    if status:
        booking_list = booking_list.filter(status=status)
    if payment_status:
        booking_list = booking_list.filter(payment_status=payment_status)
    if date_from:
        booking_list = booking_list.filter(check_in__gte=date_from)
    if date_to:
        booking_list = booking_list.filter(check_out__lte=date_to)
    return render(
        request,
        "dashboard/bookings.html",
        {
            "bookings": booking_list,
            "status_choices": Booking.STATUS_CHOICES,
            "payment_status_choices": Booking.PAYMENT_STATUS_CHOICES,
            "filters": request.GET,
        },
    )


@dashboard_required
def booking_detail(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_related("guest", "guest__profile", "room", "room__room_type").prefetch_related("payments"),
        pk=pk,
    )
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save":
            form = DashboardBookingForm(request.POST, instance=booking)
            if form.is_valid():
                updated = form.save(commit=False)
                updated.full_clean()
                updated.save()
                messages.success(request, "Booking updated.")
                return redirect("dashboard_booking_detail", pk=booking.pk)
        else:
            _apply_booking_action(booking, action, request.user)
            return redirect("dashboard_booking_detail", pk=booking.pk)
    else:
        form = DashboardBookingForm(instance=booking)
    return render(request, "dashboard/booking_detail.html", {"booking": booking, "form": form})


def _apply_booking_action(booking, action, user):
    if action == "confirm" and booking.status == Booking.PENDING:
        booking.status = Booking.CONFIRMED
        booking.save(update_fields=["status", "updated_at"])
    elif action == "cancel" and booking.status not in {Booking.CHECKED_OUT, Booking.CANCELLED}:
        booking.status = Booking.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
    elif action == "check_in" and booking.can_check_in():
        booking.status = Booking.CHECKED_IN
        booking.room.status = Room.OCCUPIED
        booking.room.save(update_fields=["status", "updated_at"])
        booking.save(update_fields=["status", "updated_at"])
    elif action == "check_out" and booking.can_check_out():
        booking.status = Booking.CHECKED_OUT
        booking.room.status = Room.CLEANING
        booking.room.save(update_fields=["status", "updated_at"])
        booking.save(update_fields=["status", "updated_at"])
    elif action == "mark_paid":
        submitted_payments = booking.payments.filter(payment_status=Payment.SUBMITTED)
        if submitted_payments.exists():
            for payment in submitted_payments:
                payment.payment_status = Payment.PAID
                payment.note = f"{payment.note}\nVerified by {user.get_username()} from dashboard.".strip()
                payment.save()
        else:
            Payment.objects.create(
                booking=booking,
                amount=booking.balance_due or booking.total_amount,
                payment_method=Payment.CASH,
                payment_status=Payment.PAID,
                note=f"Marked paid by {user.get_username()} from dashboard.",
            )


@dashboard_required
def booking_create(request):
    form = DashboardBookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.created_by = request.user
        booking.full_clean()
        booking.save()
        messages.success(request, "Manual booking created.")
        return redirect("dashboard_booking_detail", pk=booking.pk)
    return render(request, "dashboard/booking_form.html", {"form": form})


@dashboard_required
def rooms(request):
    room_list = Room.objects.select_related("room_type").prefetch_related("images", "amenities")
    q = request.GET.get("q", "")
    status = request.GET.get("status", "")
    if q:
        room_list = room_list.filter(Q(room_number__icontains=q) | Q(name__icontains=q))
    if status:
        room_list = room_list.filter(status=status)
    return render(request, "dashboard/rooms.html", {"rooms": room_list, "status_choices": Room.STATUS_CHOICES, "filters": request.GET})


@dashboard_required
def room_create(request):
    return _room_form(request)


@dashboard_required
def room_edit(request, pk):
    room = get_object_or_404(Room, pk=pk)
    return _room_form(request, room)


def _room_form(request, room=None):
    room = room or Room()
    form = RoomForm(request.POST or None, request.FILES or None, instance=room)
    formset = RoomImageFormSet(request.POST or None, request.FILES or None, instance=room)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        saved_room = form.save()
        formset.instance = saved_room
        formset.save()
        messages.success(request, "Room saved.")
        return redirect("dashboard_rooms")
    return render(request, "dashboard/room_form.html", {"form": form, "formset": formset, "room": room})


@dashboard_required
def guests(request):
    guest_profiles = Profile.objects.filter(role=Profile.GUEST).select_related("user")
    q = request.GET.get("q", "")
    if q:
        guest_profiles = guest_profiles.filter(
            Q(full_name__icontains=q) | Q(user__email__icontains=q) | Q(phone__icontains=q)
        )
    return render(request, "dashboard/guests.html", {"guests": guest_profiles, "filters": request.GET})


@role_required(Profile.SUPER_ADMIN, Profile.OWNER, Profile.MANAGER, Profile.ACCOUNTANT, Profile.RECEPTIONIST)
def payments(request):
    form = PaymentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Payment recorded.")
        return redirect("dashboard_payments")
    payment_list = Payment.objects.select_related("booking", "booking__guest", "booking__guest__profile", "booking__room")
    return render(request, "dashboard/payments.html", {"payments": payment_list, "form": form})


@dashboard_required
def housekeeping(request):
    if request.method == "POST":
        room = get_object_or_404(Room, pk=request.POST.get("room_id"))
        status = request.POST.get("status")
        valid_statuses = {choice[0] for choice in Room.STATUS_CHOICES}
        if status in valid_statuses:
            room.status = status
            room.save(update_fields=["status", "updated_at"])
            messages.success(request, "Room status updated.")
        return redirect("dashboard_housekeeping")
    room_list = Room.objects.select_related("room_type").all()
    return render(request, "dashboard/housekeeping.html", {"rooms": room_list, "status_choices": Room.STATUS_CHOICES})


@dashboard_required
def maintenance(request):
    if request.method == "POST" and request.POST.get("resolve_id"):
        log = get_object_or_404(MaintenanceLog, pk=request.POST.get("resolve_id"))
        log.status = MaintenanceLog.RESOLVED
        log.resolved_at = timezone.now()
        log.resolved_by = request.user
        log.save(update_fields=["status", "resolved_at", "resolved_by"])
        messages.success(request, "Maintenance item resolved.")
        return redirect("dashboard_maintenance")

    form = MaintenanceLogForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save(reported_by=request.user)
        messages.success(request, "Maintenance item logged.")
        return redirect("dashboard_maintenance")
    logs = MaintenanceLog.objects.select_related("room", "reported_by", "resolved_by")
    return render(request, "dashboard/maintenance.html", {"logs": logs, "form": form})


@role_required(Profile.SUPER_ADMIN, Profile.OWNER, Profile.MANAGER, Profile.ACCOUNTANT)
def reports(request):
    today = timezone.localdate()
    month_start = today.replace(day=1)
    total_rooms = Room.objects.filter(is_active=True).count()
    occupied_rooms = Room.objects.filter(status=Room.OCCUPIED, is_active=True).count()
    occupancy_rate = round((occupied_rooms / total_rooms) * 100, 1) if total_rooms else 0
    monthly_revenue = (
        Payment.objects.filter(payment_status=Payment.PAID, paid_at__date__gte=month_start)
        .aggregate(total=Sum("amount"))
        .get("total")
        or Decimal("0.00")
    )
    room_performance = list(
        Booking.objects.values("room__name")
        .annotate(total=Count("id"), revenue=Sum("total_amount"))
        .order_by("-total")[:6]
    )
    max_room_total = max([item["total"] for item in room_performance] or [1])
    for item in room_performance:
        item["percent"] = round((item["total"] / max_room_total) * 100)

    nationality_summary = list(
        Profile.objects.filter(role=Profile.GUEST)
        .values("nationality")
        .annotate(total=Count("id"))
        .order_by("-total")[:6]
    )
    max_nationality_total = max([item["total"] for item in nationality_summary] or [1])
    for item in nationality_summary:
        item["label"] = item["nationality"] or "Not specified"
        item["percent"] = round((item["total"] / max_nationality_total) * 100)

    context = {
        "daily_bookings": Booking.objects.filter(created_at__date=today).count(),
        "monthly_revenue": monthly_revenue,
        "occupancy_rate": occupancy_rate,
        "cancelled_bookings": Booking.objects.filter(status=Booking.CANCELLED, created_at__date__gte=month_start).count(),
        "pending_payments": Booking.objects.filter(
            payment_status__in=[Booking.UNPAID, Booking.PAYMENT_SUBMITTED, Booking.PARTIALLY_PAID]
        ).count(),
        "checkins_today": Booking.objects.filter(check_in=today).count(),
        "checkouts_today": Booking.objects.filter(check_out=today).count(),
        "room_performance": room_performance,
        "nationality_summary": nationality_summary,
    }
    return render(request, "dashboard/reports.html", context)


@role_required(Profile.SUPER_ADMIN, Profile.OWNER, Profile.MANAGER)
def staff(request):
    form = StaffUserForm(request.POST or None)
    if request.method == "POST" and request.POST.get("update_role"):
        profile = get_object_or_404(Profile, pk=request.POST.get("profile_id"))
        role = request.POST.get("role")
        if role in STAFF_ROLES:
            profile.role = role
            profile.save(update_fields=["role", "updated_at"])
            profile.user.is_staff = True
            profile.user.is_superuser = role == Profile.SUPER_ADMIN
            profile.user.save(update_fields=["is_staff", "is_superuser"])
            messages.success(request, "Staff role updated.")
        return redirect("dashboard_staff")
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Staff account created.")
        return redirect("dashboard_staff")
    staff_profiles = Profile.objects.filter(role__in=STAFF_ROLES).select_related("user")
    return render(
        request,
        "dashboard/staff.html",
        {"staff_profiles": staff_profiles, "form": form, "role_choices": [c for c in Profile.ROLE_CHOICES if c[0] != Profile.GUEST]},
    )


@role_required(Profile.SUPER_ADMIN, Profile.OWNER, Profile.MANAGER)
def settings(request):
    hotel_setting = HotelSetting.current()
    form = HotelSettingForm(request.POST or None, request.FILES or None, instance=hotel_setting)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Hotel settings updated.")
        return redirect("dashboard_settings")
    return render(request, "dashboard/settings.html", {"form": form})
