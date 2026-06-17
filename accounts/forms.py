from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.validators import UnicodeUsernameValidator

from .models import Profile


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email"}),
    )


class GuestRegistrationForm(UserCreationForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "form-control"}))
    full_name = forms.CharField(max_length=160, widget=forms.TextInput(attrs={"class": "form-control"}))
    phone = forms.CharField(max_length=40, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
    nationality = forms.CharField(
        max_length=80,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))

    class Meta:
        model = User
        fields = ("email", "full_name", "phone", "nationality", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already exists with this email.")
        return email

    def save(self, commit=True):
        email = self.cleaned_data["email"].lower()
        user = User(username=email, email=email)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
            profile = user.profile
            profile.full_name = self.cleaned_data["full_name"]
            profile.phone = self.cleaned_data.get("phone", "")
            profile.nationality = self.cleaned_data.get("nationality", "")
            profile.role = Profile.GUEST
            profile.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("full_name", "phone", "nationality", "passport_or_id", "address")
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "nationality": forms.TextInput(attrs={"class": "form-control"}),
            "passport_or_id": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class StaffUserForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "form-control"}))
    full_name = forms.CharField(max_length=160, widget=forms.TextInput(attrs={"class": "form-control"}))
    role = forms.ChoiceField(
        choices=[choice for choice in Profile.ROLE_CHOICES if choice[0] != Profile.GUEST],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    phone = forms.CharField(max_length=40, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
    password = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        help_text="Minimum 8 characters.",
    )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        validator = UnicodeUsernameValidator()
        validator(email)
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user already exists with this email.")
        return email

    def save(self):
        email = self.cleaned_data["email"].lower()
        user = User.objects.create_user(username=email, email=email, password=self.cleaned_data["password"])
        user.is_staff = True
        if self.cleaned_data["role"] == Profile.SUPER_ADMIN:
            user.is_superuser = True
        user.save()
        profile = user.profile
        profile.full_name = self.cleaned_data["full_name"]
        profile.role = self.cleaned_data["role"]
        profile.phone = self.cleaned_data.get("phone", "")
        profile.save()
        return user
