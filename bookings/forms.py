from django import forms
from django.contrib.auth.models import User
from django.utils import timezone

from accounts.models import Profile
from rooms.models import Room

from .models import Booking


class BookingCreateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("check_in", "check_out", "number_of_guests", "special_request")
        widgets = {
            "check_in": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "check_out": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "number_of_guests": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "special_request": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, room=None, **kwargs):
        self.room = room
        super().__init__(*args, **kwargs)
        today = timezone.localdate().isoformat()
        self.fields["check_in"].widget.attrs["min"] = today
        self.fields["check_out"].widget.attrs["min"] = today
        if room:
            self.fields["number_of_guests"].widget.attrs["max"] = room.max_guests

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get("check_in")
        check_out = cleaned.get("check_out")
        guests = cleaned.get("number_of_guests")
        valid_range = check_in and check_out and check_out > check_in
        today = timezone.localdate()
        if check_in and check_in < today:
            self.add_error("check_in", "Check-in date cannot be in the past.")
        if check_in and check_out and check_out <= check_in:
            self.add_error("check_out", "Check-out date must be after check-in date.")
        if self.room and guests and guests > self.room.max_guests:
            self.add_error("number_of_guests", f"This room allows up to {self.room.max_guests} guests.")
        if self.room and valid_range and not self.room.is_available_for_dates(check_in, check_out):
            self.add_error("check_in", "This room is not available for the selected dates.")
        return cleaned


class DashboardBookingForm(forms.ModelForm):
    guest = forms.ModelChoiceField(
        queryset=User.objects.select_related("profile").filter(profile__role=Profile.GUEST).order_by("profile__full_name", "email"),
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Booking
        fields = (
            "guest",
            "room",
            "check_in",
            "check_out",
            "number_of_guests",
            "status",
            "payment_status",
            "special_request",
            "internal_note",
        )
        widgets = {
            "room": forms.Select(attrs={"class": "form-select"}),
            "check_in": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "check_out": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "number_of_guests": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "payment_status": forms.Select(attrs={"class": "form-select"}),
            "special_request": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "internal_note": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        room_queryset = Room.objects.filter(is_active=True)
        if self.instance and self.instance.room_id:
            room_queryset = room_queryset | Room.objects.filter(pk=self.instance.room_id)
        self.fields["room"].queryset = room_queryset.select_related("room_type").order_by("room_number")
        if self.instance and self.instance.guest_id:
            guest_queryset = self.fields["guest"].queryset | User.objects.filter(pk=self.instance.guest_id)
            self.fields["guest"].queryset = guest_queryset.select_related("profile").order_by("profile__full_name", "email")
