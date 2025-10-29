# Source / AI Citation
# Description: Django views for displaying and updating
# user profile information
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Discussed Django best practices for handling
# profile updates and simplified the view logic for username changes.

# Source / AI Citation
# Description:  New User Onboarding
# AI Use: ChatGPT on 10/26/2025
# Prompt Summary: Asked how to create a welcome explainer of app
# for first time users

import logging

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views import View

from .forms import ProfileImageForm
from .models import Profile

User = get_user_model()
logger = logging.getLogger(__name__)


@login_required
def welcome_seen_api(request):
    if request.method != "POST":
        return JsonResponse(
            {"ok": False, "error": "POST required"}, status=405
        )

    # assumes you created apps.users.models.Profile with welcome_seen fields
    if hasattr(request.user, "profile"):
        profile = request.user.profile
    else:
        # this shouldn't happen since profiles should be made on user creation
        # this will catch the edge case
        return JsonResponse(
            {"ok": False, "error": "Profile not associated with user."},
            status=404,
        )

    if not profile.welcome_seen:
        profile.welcome_seen = True
        profile.welcome_seen_at = timezone.now()
        profile.save(update_fields=["welcome_seen", "welcome_seen_at"])

    # stop rendering the modal again in this session
    request.session.pop("show_welcome", None)
    return JsonResponse({"ok": True})


class ProfileView(LoginRequiredMixin, View):
    template_name = "users/profile.html"

    def get(self, request):
        user = request.user
        groups = list(user.groups.values_list("name", flat=True))
        if "admin" in groups:
            role = "Admin"
        else:
            role = "Regular"

        context = {
            "user_obj": user,
            "role": role,
            "groups": groups,
        }
        return render(request, self.template_name, context)


class UpdateNameView(LoginRequiredMixin, View):

    # noinspection PyMethodMayBeStatic
    def post(self, request):
        first = request.POST.get("first_name", "").strip()
        last = request.POST.get("last_name", "").strip()
        request.user.first_name = first
        request.user.last_name = last
        request.user.save()
        messages.success(request, "Name updated.")
        return redirect("profile")


"""
Source / AI Citation
Description: Upload and display profile pic
AI Use: Claude on 10/28/2025
Prompt Summary: Asked for assistance in creating a way to display
user profile pic and allows the user to select a picture
Also provided guidance for modifying aws configuration, models and views,
had help debugging which resulted in the use of logger
"""


class UpdateProfileImageView(LoginRequiredMixin, View):
    """Handle profile image uploads to S3"""

    def post(self, request):
        # Debug logging
        logger.info(f"POST keys: {list(request.POST.keys())}")
        logger.info(f"FILES keys: {list(request.FILES.keys())}")
        logger.info(f"Content type: {request.content_type}")

        # Check if file was uploaded
        if "image" not in request.FILES:
            messages.error(
                request,
                f"No image file found. FILES contains: "
                f"{list(request.FILES.keys())}",
            )
            return redirect("profile")

        uploaded_file = request.FILES["image"]
        logger.info(
            f"File name: {uploaded_file.name}, size: {uploaded_file.size}"
        )

        # Get or create profile for user
        profile, created = Profile.objects.get_or_create(user=request.user)
        logger.info(
            f"Profile found/created for user {request.user.username}, "
            f"current image: {profile.image}"
        )

        form = ProfileImageForm(request.POST, request.FILES, instance=profile)

        logger.info(f"Form is bound: {form.is_bound}")
        logger.info(f"Form has files: {bool(form.files)}")

        if form.is_valid():
            logger.info("Form is valid, attempting to save...")

            # Don't delete old image yet - let Django handle it
            # Save new image (will upload to S3)
            try:
                saved_profile = form.save()
                logger.info(
                    f"Image saved successfully: "
                    f"{
                        saved_profile.image.name
                        if saved_profile.image else 'NO IMAGE'
                    }"
                )
                logger.info(
                    f"Image URL: "
                    f"{
                        saved_profile.image.url
                        if saved_profile.image else 'NO URL'
                    }"
                )
                messages.success(
                    request, "Profile image updated successfully."
                )
            except Exception as e:
                logger.error(f"Error saving image: {e}", exc_info=True)
                messages.error(request, f"Error uploading image: {str(e)}")
        else:
            # Display form errors
            logger.error("Form is INVALID!")
            logger.error(f"Form errors: {form.errors}")
            logger.error(f"Form non-field errors: {form.non_field_errors()}")
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")

        return redirect("profile")


"""        <!--
Source / AI Citation
Description: Delete functionality
AI Use: Claude Sonnet on 10/21/2025
Prompt Summary: Asked for assistance in creating delete fucntionality
-->"""


class DeleteAccountView(LoginRequiredMixin, View):
    """Handle account deletion"""

    def post(self, request):
        user = request.user

        # Delete profile image from S3 if it exists
        try:
            if hasattr(user, "profile") and user.profile.image:
                user.profile.image.delete(save=False)
        except Exception:
            pass
        user.delete()

        messages.success(request, "Your account has been deleted.")
        return redirect("account_login")
