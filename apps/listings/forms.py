# Source / AI Citation
# Description: Forms for creating and filtering pickup listings
# AI Use: Claude Code on 11/03/2025
# Prompt Summary: Requested implementation of a comprehensive pickup listings
# feature to replace the unused PickupRequest model from core app
# Source / AI Citation
# Description: Adding privacy settings for listing images
# AI Use: Claude Code on 12/03/2025
# Prompt Summary: Requested help implementing privacy settings for images
# Source / AI Citation
# Description: Adding privacy settings for listing images
# AI Use: Chat GPT Code on 12/04/2025
# Prompt Summary: Asked how to make user able to add more than 1 more image
# at a time
from django import forms
from django.forms import inlineformset_factory
from django.utils import timezone

from .models import Pickup, PickupImage


class PickupForm(forms.ModelForm):
    class Meta:
        model = Pickup
        fields = [
            "title",
            "description",
            "address",
            "size",
            "price",
            "requested_date",
            "images_private",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Pickup Title"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Describe what needs to be picked up...",
                }
            ),
            "address": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Street Address",
                }
            ),
            "size": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                    "placeholder": "Number of bags/bins",
                }
            ),
            "price": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01",
                    "min": "0",
                    "placeholder": "Price ($)",
                }
            ),
            "requested_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),
            "images_private": forms.CheckboxInput(
                attrs={"class": "form-check-input"}
            ),
        }

    def clean_size(self):
        size = self.cleaned_data.get("size")
        if size and size < 1:
            raise forms.ValidationError("Size must be at least 1")
        return size

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price and price < 0:
            raise forms.ValidationError("Price cannot be negative")
        return price

    def clean_requested_date(self):
        requested_date = self.cleaned_data.get("requested_date")
        if requested_date and requested_date < timezone.now().date():
            raise forms.ValidationError(
                "Invalid pickup date. Please select today or a future date."
            )
        return requested_date


class PickupImageForm(forms.ModelForm):
    class Meta:
        model = PickupImage
        fields = ["image"]
        widgets = {
            "image": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/*",
                }
            ),
        }


PickupImageFormSet = inlineformset_factory(
    Pickup,
    PickupImage,
    form=PickupImageForm,
    extra=3,
    max_num=3,  # Maximum 3 images per pickup
    can_delete=True,
)


class PickupFilterForm(forms.Form):
    STATUS_CHOICES = [
        ("", "All Statuses"),
        ("available", "Available"),
        ("assigned", "Assigned"),
        ("completed", "Completed"),
    ]

    SORT_CHOICES = [
        ("-created_at", "Newest First"),
        ("created_at", "Oldest First"),
        ("price", "Price: Low to High"),
        ("-price", "Price: High to Low"),
        ("size", "Size: Small to Large"),
        ("-size", "Size: Large to Small"),
        ("requested_date", "Date: Earliest First"),
        ("-requested_date", "Date: Latest First"),
    ]

    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    min_price = forms.DecimalField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "placeholder": "Min Price",
                "step": "0.01",
            }
        ),
    )
    max_price = forms.DecimalField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "placeholder": "Max Price",
                "step": "0.01",
            }
        ),
    )
    sort_by = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial="-created_at",
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    show_past = forms.BooleanField(
        required=False,
        initial=False,
        label="Show past pickup dates",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
