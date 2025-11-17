# Source / AI Citation
# Description: Allauth signup form override with role
# selection and admin code gate.
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Asked for help creating custom forms to support different
# user roles during signup with Allauth.
"""<!--
Source / AI Citation
Description: Upload and display profile pic
AI Use: Claude on 10/28/2025
Prompt Summary: Asked for assistance in creating a way to display user
profile pic and allows the user to select a picyure
Also provided guiance for modifiying aws configuration,
modles nd views, had help debugging which
resulted in the use of logger-->
"""
import os

from django import forms
from django.contrib.auth.models import Group
from django.utils import timezone

from .models import Profile

ADMIN_SIGNUP_CODE = os.getenv("ADMIN_SIGNUP_CODE", "")


class UserSignupForm(forms.Form):
    ACCOUNT_CHOICES = (("regular", "Regular"), ("admin", "Admin"))

    first_name = forms.CharField(
        max_length=30,
        required=False,
        label="First name",
        widget=forms.TextInput(attrs={"placeholder": "First name"}),
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        label="Last name",
        widget=forms.TextInput(attrs={"placeholder": "Last name"}),
    )
    account_type = forms.ChoiceField(
        choices=ACCOUNT_CHOICES, initial="regular", label="Account type"
    )
    admin_code = forms.CharField(
        max_length=64,
        required=False,
        label="Admin invite code",
        help_text="Required only if choosing Admin.",
        widget=forms.TextInput(attrs={"placeholder": "Invite code"}),
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("account_type") == "admin":
            code = (cleaned.get("admin_code") or "").strip()
            if not ADMIN_SIGNUP_CODE:
                self.add_error(
                    "admin_code",
                    "Admin signups are disabled (no invite code configured).",
                )
            elif code != ADMIN_SIGNUP_CODE:
                self.add_error("admin_code", "Invalid admin invite code.")
        return cleaned

    def signup(self, request, user):
        user.first_name = self.cleaned_data.get("first_name", "")
        user.last_name = self.cleaned_data.get("last_name", "")
        user.save()

        profile = user.profile
        if user.first_name or user.last_name:
            profile.name_locked = True
            profile.name_locked_at = timezone.now()
            profile.save()

        group_name = self.cleaned_data.get("account_type") or "regular"
        group, _ = Group.objects.get_or_create(name=group_name)
        user.groups.add(group)
        return user


class ProfileImageForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["image"]
        widgets = {
            "image": forms.FileInput(
                attrs={"accept": "image/*", "class": "form-control"}
            )
        }

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if not image:
            raise forms.ValidationError("No image uploaded.")

        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Image file too large ( > 5MB )")

        valid_extensions = [".jpg", ".jpeg", ".png", ".gif", ".webp"]
        ext = os.path.splitext(image.name)[1].lower()
        if ext not in valid_extensions:
            raise forms.ValidationError(
                f"Invalid file type. Allowed types: "
                f"{', '.join(valid_extensions)}"
            )
        return image
