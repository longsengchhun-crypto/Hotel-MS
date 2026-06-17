from django import forms

from .models import HotelSetting


class HotelSettingForm(forms.ModelForm):
    class Meta:
        model = HotelSetting
        fields = (
            "hotel_name",
            "address",
            "phone",
            "email",
            "logo",
            "description",
            "hero_image_url",
            "guest_rating",
            "location_rating",
            "check_in_time",
            "check_out_time",
            "tax_percentage",
            "service_fee_percentage",
            "payment_account_name",
            "payment_account_number",
            "payment_qr_image",
            "payment_qr_image_url",
            "payment_instructions",
            "cancellation_policy",
            "terms_and_conditions",
            "facebook_url",
            "instagram_url",
        )
        widgets = {
            "hotel_name": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "logo": forms.FileInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "hero_image_url": forms.URLInput(attrs={"class": "form-control"}),
            "guest_rating": forms.NumberInput(attrs={"class": "form-control", "step": "0.1"}),
            "location_rating": forms.NumberInput(attrs={"class": "form-control", "step": "0.1"}),
            "check_in_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "check_out_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "tax_percentage": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "service_fee_percentage": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "payment_account_name": forms.TextInput(attrs={"class": "form-control"}),
            "payment_account_number": forms.TextInput(attrs={"class": "form-control"}),
            "payment_qr_image": forms.FileInput(attrs={"class": "form-control"}),
            "payment_qr_image_url": forms.URLInput(attrs={"class": "form-control"}),
            "payment_instructions": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "cancellation_policy": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "terms_and_conditions": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "facebook_url": forms.URLInput(attrs={"class": "form-control"}),
            "instagram_url": forms.URLInput(attrs={"class": "form-control"}),
        }
