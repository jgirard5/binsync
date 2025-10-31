from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import TemplateView

from apps.core import models

from .models import DirectMessage, GroupMessage, Message

User = get_user_model()


def home(request):
    if request.user.is_authenticated:
        return render(request, "core/user_dashboard.html")
    return render(request, "core/home.html")


@LoginRequiredMixin
def direct_message_list(request):
    direct_messages = request.user.conversations.all().order_by("-created_at")
    return render(
        request,
        "core/direct_message_list.html",
        {"direct_messages": direct_messages},
    )


@LoginRequiredMixin
def direct_message_detail(request, dm_id):
    dm = get_object_or_404(Message, id=dm_id)
    # Prevents a user from accessing a message they aren't a part of
    if request.user not in dm.participants.all():
        return HttpResponseForbidden(
            "You are forbidden from accessing this direct message"
        )
    direct_messages = dm.messages.all().order_by("timestamp")
    return render(
        request,
        "core/message_detail.html",
        {
            "message": dm,
            "direct_messages": direct_messages,
            "room_name": dm_id,
        },
    )


@LoginRequiredMixin
def group_message_list(request):
    group_messages = request.user.group_messages.all().order_by("-created_at")
    return render(
        request,
        "core/group_message_list.html",
        {"group_messages": group_messages},
    )


@LoginRequiredMixin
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


# Create a message with another user
@LoginRequiredMixin
def direct_create_message(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    """
    Prevents a user from making a message with themselves
    """
    if target_user == request.user:
        return redirect("message_list")

    preexisting_message = (
        Message.objects.filter(participants=request.user)
        .filter(participants=target_user)
        .first()
    )

    if preexisting_message:
        return redirect("message_detail", dm_id=preexisting_message.id)

    """
    If the user isn't messaging themselves or an old chat,
    then they create a new one
    """
    dm = DirectMessage.objects.create()
    dm.participants.add(request.user, target_user)

    return redirect("message_detail", dm_id=dm.id)


@LoginRequiredMixin
def start_direct_message(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    # Check if user attempts to message themself
    if other_user == request.user:
        return redirect("dm_list")
    """
    Classify a message as already existing between
    two users or not
    """
    existing_dm = DirectMessage.objects.filter(
        models.Q(participant1=request.user, participant2=other_user)
        | models.Q(participant1=other_user, participant2=request.user)
    ).first()
    if existing_dm:
        return redirect("dm_detail", dm_id=existing_dm.id)
    # Create new direct message
    dm = DirectMessage.objects.create(
        participant1=request.user, participant2=other_user
    )
    return redirect("dm_detail", dm_id=dm.id)


@LoginRequiredMixin
def create_group_message(request):
    if request.method == "POST":
        name = request.POST.get("name")
        participant_ids = request.POST.getlist("participants")
        group = GroupMessage.objects.create(name=name, created_by=request.user)
        group.participants.add(request.user)
        for user_id in participant_ids:
            user = User.objects.get(id=user_id)
            group.participants.add(user)

        return redirect("group_chat_detail", group_id=group.id)
    # GET request
    users = User.objects.exclude(id=request.user.id)
    return render(request, "core/create_group_chat.html", {"users": users})


class UserDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/user_dashboard.html"


class AdminDashboardView(PermissionRequiredMixin, TemplateView):
    permission_required = "core.view_admin_dashboard"
    raise_exception = True
    template_name = "core/admin_dashboard.html"
