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
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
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


class UpdateNicknameView(LoginRequiredMixin, View):

    def post(self, request):
        profile = request.user.profile
        nickname = request.POST.get("nickname", "").strip()
        profile.nickname = nickname
        profile.save()
        messages.success(request, "Nickname updated.")
        return redirect("profile")


class UpdateNameView(LoginRequiredMixin, View):

    def post(self, request):
        profile = request.user.profile

        if profile.name_locked:
            messages.error(
                request, "Your real name is locked and cannot be changed."
            )
            return redirect("profile")

        first = request.POST.get("first_name", "").strip()
        last = request.POST.get("last_name", "").strip()

        if first or last:
            request.user.first_name = first
            request.user.last_name = last
            request.user.save()

            profile.name_locked = True
            profile.name_locked_at = timezone.now()
            profile.save()

            messages.warning(
                request,
                "Your real name has been saved and is "
                "now locked for security purposes. "
                "You can still update your nickname anytime.",
            )
        else:
            messages.info(request, "No changes made to your real name.")

        return redirect("profile")


class UpdateProfileImageView(LoginRequiredMixin, View):
    """Handle profile image uploads to S3"""

    """
    Source / AI Citation
    Description: Upload and display profile pic
    AI Use: Claude on 10/28/2025
    Prompt Summary: Asked for assistance in creating a way to display
    user profile pic and allows the user to select a picture
    Also provided guidance for modifying aws configuration, models and views,
    had help debugging which resulted in the use of logger
    """

    # noinspection PyMethodMayBeStatic
    def post(self, request):
        logger.info(
            f"Profile image upload. FILES: {list(request.FILES.keys())}"
        )

        if "image" not in request.FILES:
            messages.error(
                request,
                f"No image file found. FILES contains: "
                f"{list(request.FILES.keys())}",
            )
            return redirect("profile")

        if not hasattr(request, "user") or not request.user.is_authenticated:
            messages.error(request, "User is not authenticated.")
            return redirect("login")

        profile, created = Profile.objects.get_or_create(user=request.user)
        form = ProfileImageForm(request.POST, request.FILES, instance=profile)

        if not form.is_valid():
            logger.error("ProfileImageForm invalid: %s", form.errors)
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            return redirect("profile")

        # Django cleanup auto deletes old image when new one is saved
        # No need to manually delete old image here
        try:
            saved_profile = form.save()
            new_image_name = saved_profile.image.name
            logger.info(f"Saved new profile image: {new_image_name}")
            messages.success(request, "Profile image updated successfully.")

        except Exception as e:
            logger.error(f"Error saving image: {e}", exc_info=True)
            messages.error(request, f"Error uploading image: {str(e)}")

        return redirect("profile")


@login_required
def delete_account(request):
    if request.method == "POST":
        user = request.user
        logout(request)
        if hasattr(user, "profile") and user.profile.image:
            user.profile.image.delete(save=False)
        user.delete()
        messages.success(
            request, "Your account has been successfully deleted."
        )
        return redirect("home")

    return redirect("users_profile")


class UpdateProfileView(LoginRequiredMixin, View):
    """Handle profile bio and sustainability interests updates"""

    def post(self, request):
        bio = request.POST.get("bio", "").strip()
        sustainability_interests = request.POST.get(
            "sustainability_interests", ""
        ).strip()

        # Validate length
        if len(bio) > 500:
            messages.error(request, "Bio must be 500 characters or less.")
            return redirect("profile")

        if len(sustainability_interests) > 300:
            messages.error(
                request,
                "Sustainability interests must be 300 characters or less.",
            )
            return redirect("profile")

        # Get or create profile
        profile, created = Profile.objects.get_or_create(user=request.user)
        profile.bio = bio
        profile.sustainability_interests = sustainability_interests
        profile.save(update_fields=["bio", "sustainability_interests"])

        messages.success(request, "Profile updated successfully.")
        return redirect("profile")


class PublicProfileView(LoginRequiredMixin, View):
    template_name = "users/public_profile.html"

    def get(self, request, username):
        profile_user = get_object_or_404(User, username=username)
        profile, created = Profile.objects.get_or_create(user=profile_user)

        # Check if viewing own profile, if so, send to own profile page
        if profile_user == request.user:
            return redirect("profile")

        context = {
            "profile_user": profile_user,
            "profile": profile,
        }
        return render(request, self.template_name, context)
