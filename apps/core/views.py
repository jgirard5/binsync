# Source / AI Citation
# Description: Report System for Content
# AI Use: CHATGPT Code on 11/13/2025
# Prompt Summary: Requested implementation of
# a reporting system to work for listings and messages

# Source / AI Citation
# Description: Message list sorting and preview
# AI Use: Claude Code on 11/17/2025
# Prompt Summary: Asked how to sort conversations by most recent
# message with preview and timestamp

# Source / AI Citation
# Description: Added soft deletion and
# ability for admins to see soft deleted messages
# AI Use: Claude Code on 11/17/2025
# Prompt Summary: Asked how to only allow admins to see messages
# that are soft deleted

# Source / AI Citation
# Description: Unified message list combining DMs and group chats
# AI Use: Claude Code on 12/07/2025
# Prompt Summary: Asked for help combining DMs and group chats
# into a single list

# Source / AI Citation
# Description: Search functionality for messages and group chat validation
# AI Use: Claude Code on 12/09/2024
# Prompt Summary: Asked for how to add message search functionality and how
# to ensure at least two members in a group chat

# Source / AI Citation
# Description: Added moderation option for reported listings
# Adding a moderation banner, moderation mode, reports option
# AI Use: CHAT GPT Code on 12/8/2025
# Prompt Summary: Asked how to make a moderation system for
# Edittng reported content.

# Source / AI Citation
# Description: User dashboard context for active pickups and requests
# AI Use: Claude Code on 12/09/2024
# Prompt Summary: Asked for help adding cards for pickups and requests
# to dashboard to give more info in the dashboard


from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.contrib.contenttypes.models import ContentType
from django.db.models import OuterRef, Q, Subquery
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.generic import TemplateView

from apps.listings.models import Pickup

from .models import DirectMessage, GroupMessage, Message, Report

User = get_user_model()


def home(request):
    if request.user.is_authenticated:
        return render(request, "core/user_dashboard.html")
    return render(request, "core/home.html")


@never_cache
@login_required
def unified_message_list(request):
    search_query = request.GET.get("search", "")

    latest_dm_message_qs = Message.objects.filter(
        direct_message=OuterRef("pk")
    ).order_by("-timestamp")

    dms = DirectMessage.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).annotate(
        last_message=Subquery(latest_dm_message_qs.values("content")[:1]),
        last_message_time=Subquery(
            latest_dm_message_qs.values("timestamp")[:1]
        ),
        last_message_sender_id=Subquery(
            latest_dm_message_qs.values("sender_id")[:1]
        ),
    )

    if search_query:
        dms = dms.filter(
            Q(user1__username__icontains=search_query)
            | Q(user1__first_name__icontains=search_query)
            | Q(user1__last_name__icontains=search_query)
            | Q(user2__username__icontains=search_query)
            | Q(user2__first_name__icontains=search_query)
            | Q(user2__last_name__icontains=search_query)
        )

    latest_group_message_qs = Message.objects.filter(
        group_message=OuterRef("pk")
    ).order_by("-timestamp")

    groups = GroupMessage.objects.filter(participants=request.user).annotate(
        last_message=Subquery(latest_group_message_qs.values("content")[:1]),
        last_message_time=Subquery(
            latest_group_message_qs.values("timestamp")[:1]
        ),
        last_message_sender_id=Subquery(
            latest_group_message_qs.values("sender_id")[:1]
        ),
    )

    if search_query:
        groups = groups.filter(
            Q(name__icontains=search_query)
            | Q(participants__username__icontains=search_query)
            | Q(participants__first_name__icontains=search_query)
            | Q(participants__last_name__icontains=search_query)
        ).distinct()

    conversation_list = []

    for dm in dms:
        conversation_list.append(
            {
                "type": "dm",
                "dm": dm,
                "last_message": dm.last_message,
                "last_message_time": dm.last_message_time,
                "last_message_sender": (
                    User.objects.get(id=dm.last_message_sender_id)
                    if dm.last_message_sender_id
                    else None
                ),
            }
        )

    for group in groups:
        conversation_list.append(
            {
                "type": "group",
                "group": group,
                "last_message": group.last_message,
                "last_message_time": group.last_message_time,
                "last_message_sender": (
                    User.objects.get(id=group.last_message_sender_id)
                    if group.last_message_sender_id
                    else None
                ),
            }
        )

    conversation_list.sort(
        key=lambda x: (
            x["last_message_time"]
            if x["last_message_time"]
            else (x.get("dm") or x.get("group")).created_at
        ),
        reverse=True,
    )

    all_users = User.objects.exclude(id=request.user.id)

    return render(
        request,
        "core/unified_message_list.html",
        {
            "conversations": conversation_list,
            "all_users": all_users,
            "search_query": search_query,
        },
    )


@never_cache
@login_required
def direct_message_list(request):
    latest_message_qs = Message.objects.filter(
        direct_message=OuterRef("pk")
    ).order_by("-timestamp")

    dms = (
        DirectMessage.objects.filter(
            Q(user1=request.user) | Q(user2=request.user)
        )
        .annotate(
            last_message=Subquery(latest_message_qs.values("content")[:1]),
            last_message_time=Subquery(
                latest_message_qs.values("timestamp")[:1]
            ),
            last_message_sender_id=Subquery(
                latest_message_qs.values("sender_id")[:1]
            ),
        )
        .order_by("-last_message_time")
    )

    dm_list = []
    for dm in dms:
        dm_list.append(
            {
                "dm": dm,
                "last_message": dm.last_message,
                "last_message_time": dm.last_message_time,
                "last_message_sender": (
                    User.objects.get(id=dm.last_message_sender_id)
                    if dm.last_message_sender_id
                    else None
                ),
            }
        )

    all_users = User.objects.exclude(id=request.user.id)

    return render(
        request,
        "core/direct_message_list.html",
        {"direct_messages": dm_list, "all_users": all_users},
    )


@login_required
def direct_message_detail(request, dm_id):
    dm = get_object_or_404(DirectMessage, id=dm_id)

    if request.user.has_perm("core.view_admin_dashboard"):
        chat_messages = dm.messages.all().order_by("timestamp")
    elif request.user not in [dm.user1, dm.user2]:
        return HttpResponseForbidden(
            "You are forbidden from accessing this direct message"
        )
    else:
        chat_messages = dm.messages.filter(is_deleted=False).order_by(
            "timestamp"
        )

    return render(
        request,
        "core/direct_message_detail.html",
        {
            "dm": dm,
            "chat_messages": chat_messages,
            "room_name": f"dm_{dm_id}",
        },
    )


@never_cache
@login_required
def group_message_list(request):
    latest_message_qs = Message.objects.filter(
        group_message=OuterRef("pk")
    ).order_by("-timestamp")

    groups = (
        GroupMessage.objects.filter(participants=request.user)
        .annotate(
            last_message=Subquery(latest_message_qs.values("content")[:1]),
            last_message_time=Subquery(
                latest_message_qs.values("timestamp")[:1]
            ),
            last_message_sender_id=Subquery(
                latest_message_qs.values("sender_id")[:1]
            ),
        )
        .order_by("-last_message_time")
    )

    group_list = []
    for group in groups:
        group_list.append(
            {
                "group": group,
                "last_message": group.last_message,
                "last_message_time": group.last_message_time,
                "last_message_sender": (
                    User.objects.get(id=group.last_message_sender_id)
                    if group.last_message_sender_id
                    else None
                ),
            }
        )

    return render(
        request,
        "core/group_message_list.html",
        {"group_messages": group_list},
    )


@login_required
def group_message_detail(request, group_id):
    group = get_object_or_404(GroupMessage, id=group_id)

    if request.user.has_perm("core.view_admin_dashboard"):
        chat_messages = group.messages.all().order_by("timestamp")
    elif request.user not in group.participants.all():
        return HttpResponseForbidden(
            "You are forbidden from accessing this group message"
        )
    else:
        chat_messages = group.messages.filter(is_deleted=False).order_by(
            "timestamp"
        )

    return render(
        request,
        "core/group_message_detail.html",
        {
            "group": group,
            "chat_messages": chat_messages,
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
        Q(user1=request.user, user2=other_user)
        | Q(user1=other_user, user2=request.user)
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

        if len(participant_ids) < 2:
            messages.error(
                request,
                "Please select at least two participants for the group chat.",
            )
            users = User.objects.exclude(id=request.user.id)
            return render(
                request,
                "core/create_group_message.html",
                {
                    "users": users,
                    "name": name,
                    "selected_ids": participant_ids,
                },
            )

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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        from apps.listings.models import (
            Pickup,
            PickupRequest,
            PickupRequestStatus,
        )

        active_pickups = (
            Pickup.objects.filter(
                Q(assigned_to=user) | Q(posted_by=user),
                is_deleted=False,
                requested_date__gte=timezone.now().date(),
            )
            .exclude(status__in=["completed", "cancelled"])
            .select_related("posted_by", "assigned_to")
            .order_by("requested_date")[:5]
        )

        outgoing_requests = (
            PickupRequest.objects.filter(
                requester=user,
                status=PickupRequestStatus.PENDING,
                pickup__is_deleted=False,
            )
            .select_related("pickup", "pickup__posted_by")
            .order_by("-created_at")[:5]
        )

        incoming_requests = (
            PickupRequest.objects.filter(
                pickup__posted_by=user,
                status=PickupRequestStatus.PENDING,
                pickup__is_deleted=False,
            )
            .select_related("pickup", "requester")
            .order_by("-created_at")[:5]
        )

        context["active_pickups"] = active_pickups
        context["outgoing_requests"] = outgoing_requests
        context["incoming_requests"] = incoming_requests

        return context


class AdminDashboardView(PermissionRequiredMixin, TemplateView):
    permission_required = "core.view_admin_dashboard"
    raise_exception = True
    template_name = "core/admin_dashboard.html"


@login_required
def submit_report(request):
    if request.method == "POST":
        obj_id = request.POST.get("object_id")
        obj_type = request.POST.get("object_type")
        details = request.POST.get("details") or ""  # prevent NULL issues

        model_map = {
            "message": Message,
            "pickup": Pickup,
        }

        model = model_map.get(obj_type)
        content_obj = get_object_or_404(model, id=obj_id)

        content_owner = get_user_from_object(content_obj)
        if content_owner == request.user:
            return redirect(request.META.get("HTTP_REFERER", "messages"))

        Report.objects.create(
            content_type=ContentType.objects.get_for_model(model),
            object_id=obj_id,
            reporter=request.user,
            details=details,
        )

    return redirect(request.META.get("HTTP_REFERER", "messages"))


def get_user_from_object(obj):
    """Extract the owner of a message or listing."""
    if not obj:
        return None

    for field in ["user", "sender", "owner", "author", "posted_by"]:
        if hasattr(obj, field):
            return getattr(obj, field)

    return None


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def admin_reports(request):
    reports = Report.objects.select_related(
        "reporter", "content_type"
    ).order_by("-created_at")

    # Attach reported user to each report
    for report in reports:
        if report.content_object:
            report.reported_user = get_user_from_object(report.content_object)
        else:
            report.reported_user = None

    return render(request, "core/admin_reports.html", {"reports": reports})


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def resolve_report(request, pk):
    report = get_object_or_404(Report, pk=pk)
    report.resolved = True
    report.action_taken = "Marked resolved"
    report.save()
    return redirect("admin_reports")


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def unresolve_report(request, pk):
    report = get_object_or_404(Report, pk=pk)
    report.resolved = False
    report.save()
    return redirect("admin_reports")


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def delete_reported_content(request, pk):
    report = get_object_or_404(Report, pk=pk)
    obj = report.content_object

    if obj and hasattr(obj, "is_deleted"):
        obj.is_deleted = True
        obj.save()

        report.action_taken = "Content deleted"
        report.save()

    return redirect("admin_reports")


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def restore_reported_content(request, pk):
    report = get_object_or_404(Report, pk=pk)
    obj = report.content_object

    if obj and hasattr(obj, "is_deleted"):
        obj.is_deleted = False
        obj.save()

        report.action_taken = "Content restored"
        report.save()

    return redirect("admin_reports")


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def edit_reported_content(request, pk):
    report = get_object_or_404(Report, pk=pk)
    obj = report.content_object

    if isinstance(obj, Pickup):
        try:
            return redirect(obj.get_edit_url())
        except Exception:
            pass

    return redirect("admin_reports")


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def suspend_user_from_report(request, pk):
    report = get_object_or_404(Report, pk=pk)
    obj = report.content_object

    # auto-detect the user
    user = None
    for field in ["user", "sender", "owner", "author", "posted_by"]:
        if hasattr(obj, field):
            user = getattr(obj, field)
            break

    if user:
        user.is_active = False
        user.save()

    # do NOT resolve
    report.action_taken = (
        f"Suspended user {user.get_display_name()}"
        if user
        else "Suspended user"
    )
    report.save()

    return redirect("admin_reports")


@login_required
@permission_required("core.view_admin_dashboard", raise_exception=True)
def reinstate_user_from_report(request, pk):
    report = get_object_or_404(Report, pk=pk)
    obj = report.content_object

    user = None
    for field in ["user", "sender", "owner", "author", "posted_by"]:
        if hasattr(obj, field):
            user = getattr(obj, field)
            break

    if user:
        user.is_active = True
        user.save()

    # do NOT resolve
    report.action_taken = (
        f"Reinstated user {user.get_display_name()}"
        if user
        else "Reinstated user"
    )
    report.save()

    return redirect("admin_reports")
