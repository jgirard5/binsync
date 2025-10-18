# Source / AI Citation
# Description: Django views for displaying and updating
# user profile information
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Discussed Django best practices for handling
# profile updates and simplified the view logic for username changes.

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views import View

User = get_user_model()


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
