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
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views import View

User = get_user_model()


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
