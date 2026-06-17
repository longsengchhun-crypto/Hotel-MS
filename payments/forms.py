from django import forms

from .models import Payment


class PaymentSubmissionForm(forms.Form):
    payment_method = forms.ChoiceField(
        choices=((Payment.ABA_PAY, "ABA Pay / KHQR"), (Payment.BANK_TRANSFER, "Bank transfer")),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    reference_number = forms.CharField(
        max_length=120,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Transaction ID or bank reference"}),
    )
    note = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Optional message for the hotel"}),
    )


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ("booking", "amount", "payment_method", "payment_status", "reference_number", "note")
        widgets = {
            "booking": forms.Select(attrs={"class": "form-select"}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "payment_method": forms.Select(attrs={"class": "form-select"}),
            "payment_status": forms.Select(attrs={"class": "form-select"}),
            "reference_number": forms.TextInput(attrs={"class": "form-control"}),
            "note": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
