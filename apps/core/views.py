from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.shortcuts import render
from django.views.generic import TemplateView


def home(request):
    return render(request, "core/home.html")


class UserDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/user_dashboard.html"


class AdminDashboardView(PermissionRequiredMixin, TemplateView):
    permission_required = "core.view_admin_dashboard"
    raise_exception = True
    template_name = "core/admin_dashboard.html"
