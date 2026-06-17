from django import forms
from django.forms import inlineformset_factory
from django.utils import timezone

from .models import MaintenanceLog, Room, RoomImage


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = (
            "room_number",
            "name",
            "room_type",
            "description",
            "price_per_night",
            "max_guests",
            "bed_type",
            "room_size",
            "amenities",
            "status",
            "is_active",
        )
        widgets = {
            "room_number": forms.TextInput(attrs={"class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "room_type": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "price_per_night": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "max_guests": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "bed_type": forms.TextInput(attrs={"class": "form-control"}),
            "room_size": forms.TextInput(attrs={"class": "form-control"}),
            "amenities": forms.CheckboxSelectMultiple(attrs={"class": "check-list"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


RoomImageFormSet = inlineformset_factory(
    Room,
    RoomImage,
    fields=("image", "external_url", "caption", "is_primary"),
    extra=2,
    can_delete=True,
    widgets={
        "image": forms.FileInput(attrs={"class": "form-control"}),
        "external_url": forms.URLInput(attrs={"class": "form-control"}),
        "caption": forms.TextInput(attrs={"class": "form-control"}),
        "is_primary": forms.CheckboxInput(attrs={"class": "form-check-input"}),
    },
)


class MaintenanceLogForm(forms.ModelForm):
    class Meta:
        model = MaintenanceLog
        fields = ("room", "issue_title", "description", "status")
        widgets = {
            "room": forms.Select(attrs={"class": "form-select"}),
            "issue_title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def save(self, commit=True, reported_by=None):
        instance = super().save(commit=False)
        if reported_by and not instance.reported_by_id:
            instance.reported_by = reported_by
        if instance.status == MaintenanceLog.RESOLVED and not instance.resolved_at:
            instance.resolved_at = timezone.now()
            instance.resolved_by = reported_by
        if commit:
            instance.save()
        return instance
