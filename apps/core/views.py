from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.db import models
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import TemplateView

from .models import DirectMessage, GroupMessage

User = get_user_model()


def home(request):
    if request.user.is_authenticated:
        return render(request, "core/user_dashboard.html")
    return render(request, "core/home.html")


@login_required
def direct_message_list(request):
    direct_messages = DirectMessage.objects.filter(
        models.Q(user1=request.user) | models.Q(user2=request.user)
    ).order_by("-created_at")
    all_users = User.objects.exclude(id=request.user.id)
    return render(
        request,
        "core/direct_message_list.html",
        {"direct_messages": direct_messages, "all_users": all_users},
    )


@login_required
def direct_message_detail(request, dm_id):
    dm = get_object_or_404(DirectMessage, id=dm_id)
    # Prevents a user from accessing a message they aren't a part of
    if request.user not in [dm.user1, dm.user2]:
        return HttpResponseForbidden(
            "You are forbidden from accessing this direct message"
        )
    messages = dm.messages.all().order_by("timestamp")
    return render(
        request,
        "core/direct_message_detail.html",
        {
            "dm": dm,
            "messages": messages,
            "room_name": f"dm_{dm_id}",
        },
    )


@login_required
def group_message_list(request):
    group_messages = request.user.group_messages.all().order_by("-created_at")
    return render(
        request,
        "core/group_message_list.html",
        {"group_messages": group_messages},
    )


@login_required
def group_message_detail(request, group_id):
    group = get_object_or_404(GroupMessage, id=group_id)
    # Check for participants status
    if request.user not in group.participants.all():
        return HttpResponseForbidden(
            "You are forbidden from accessing this group message"
        )
    messages = group.messages.all().order_by("timestamp")
    return render(
        request,
        "core/group_message_detail.html",
        {
            "group": group,
            "messages": messages,
            "room_name": f"group_{group_id}",
        },
    )


@login_required
def create_direct_message(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    # Check if user attempts to message themself
    if other_user == request.user:
        return redirect("direct_message_list")
    """
    Classify a message as already existing between
    two users or not
    """
    existing_dm = DirectMessage.objects.filter(
        models.Q(user1=request.user, user2=other_user)
        | models.Q(user1=other_user, user2=request.user)
    ).first()
    if existing_dm:
        return redirect("direct_message_detail", dm_id=existing_dm.id)
    # Create new direct message
    dm = DirectMessage.objects.create(user1=request.user, user2=other_user)
    return redirect("direct_message_detail", dm_id=dm.id)


@login_required
def create_group_message(request):
    if request.method == "POST":
        name = request.POST.get("name")
        participant_ids = request.POST.getlist("participants")
        group = GroupMessage.objects.create(name=name, created_by=request.user)
        group.participants.add(request.user)
        for user_id in participant_ids:
            user = User.objects.get(id=user_id)
            group.participants.add(user)

        return redirect("group_message_detail", group_id=group.id)
    # GET request
    users = User.objects.exclude(id=request.user.id)
    return render(request, "core/create_group_message.html", {"users": users})


class UserDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/user_dashboard.html"


class AdminDashboardView(PermissionRequiredMixin, TemplateView):
    permission_required = "core.view_admin_dashboard"
    raise_exception = True
    template_name = "core/admin_dashboard.html"
