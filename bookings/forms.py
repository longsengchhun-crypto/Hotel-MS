from django import forms
from django.contrib.auth.models import User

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
        if room:
            self.fields["number_of_guests"].widget.attrs["max"] = room.max_guests

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get("check_in")
        check_out = cleaned.get("check_out")
        guests = cleaned.get("number_of_guests")
        valid_range = check_in and check_out and check_out > check_in
        if check_in and check_out and check_out <= check_in:
            self.add_error("check_out", "Check-out date must be after check-in date.")
        if self.room and guests and guests > self.room.max_guests:
            self.add_error("number_of_guests", f"This room allows up to {self.room.max_guests} guests.")
        if self.room and valid_range and not self.room.is_available_for_dates(check_in, check_out):
            self.add_error("check_in", "This room is not available for the selected dates.")
        return cleaned


class DashboardBookingForm(forms.ModelForm):
    guest = forms.ModelChoiceField(
        queryset=User.objects.select_related("profile").all(),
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
