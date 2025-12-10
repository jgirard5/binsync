# Source / AI Citation
# Description: Views for pickup listings
# AI Use: Claude Code on 11/03/2025
# Prompt Summary: Requested implementation of a comprehensive pickup listings
# feature to replace the unused PickupRequest model from core app

# Source / AI Citation
# Description: Added soft deletion and
# ability for admins to see soft deleted pickup requests
# AI Use: Claude Code on 11/17/2025
# Prompt Summary: Asked how to only allow admins to see pickup requests
# that are soft deleted


# Source / AI Citation
# Description: Added moderation option for reported listings
# Adding a moderation banner, moderation mode, reports option
# AI Use: CHAT GPT Code on 12/8/2025
# Prompt Summary: Asked how to make a moderation system for
# Edittng reported content.

# Source / AI Citation
# Description: Added incoming requests to My Pickups
# AI Use: Claude Code on 12/09/2024
# Prompt Summary: Asked for help adding a tab for incoming requests to the
# My Pickups page


from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import PickupFilterForm, PickupForm, PickupImageFormSet
from .models import Pickup, PickupRequest, PickupRequestStatus, PickupStatus


class PickupListView(LoginRequiredMixin, ListView):
    model = Pickup
    template_name = "listings/pickup_list.html"
    context_object_name = "pickups"
    paginate_by = 12

    def get_queryset(self):
        queryset = (
            Pickup.objects.filter(is_deleted=False)
            .select_related("posted_by", "assigned_to")
            .prefetch_related("images")
        )

        status = self.request.GET.get("status")
        min_price = self.request.GET.get("min_price")
        max_price = self.request.GET.get("max_price")
        search = self.request.GET.get("search")
        sort_by = self.request.GET.get("sort_by", "-created_at")
        show_past = self.request.GET.get("show_past")

        if status:
            queryset = queryset.filter(status=status)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(address__icontains=search)
            )

        if not show_past:
            from django.utils import timezone

            queryset = queryset.filter(
                requested_date__gte=timezone.now().date()
            )

        if sort_by:
            queryset = queryset.order_by(sort_by)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = PickupFilterForm(self.request.GET or None)
        context["search_query"] = self.request.GET.get("search", "")
        return context


class PickupDetailView(LoginRequiredMixin, DetailView):
    model = Pickup
    template_name = "listings/pickup_detail.html"
    context_object_name = "pickup"

    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.has_perm(
            "core.view_admin_dashboard"
        ):
            queryset = Pickup.objects.all()
        else:
            queryset = Pickup.objects.filter(is_deleted=False)

        return queryset.select_related(
            "posted_by", "assigned_to"
        ).prefetch_related("images")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pickup = self.object
        user = self.request.user
        context["show_images"] = pickup.user_can_see_images(user)
        if user.is_authenticated:
            context["user_request"] = (
                PickupRequest.objects.filter(pickup=pickup, requester=user)
                .exclude(status=PickupRequestStatus.DECLINED)
                .order_by("-created_at")
                .first()
            )
        return context


class PickupCreateView(LoginRequiredMixin, CreateView):
    model = Pickup
    form_class = PickupForm
    template_name = "listings/pickup_form.html"
    success_url = reverse_lazy("pickup_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["image_formset"] = PickupImageFormSet(
                self.request.POST, self.request.FILES
            )
        else:
            context["image_formset"] = PickupImageFormSet()
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        image_formset = context["image_formset"]

        form.instance.posted_by = self.request.user

        if form.is_valid() and image_formset.is_valid():
            self.object = form.save()
            image_formset.instance = self.object
            image_formset.save()
            messages.success(
                self.request, "Pickup listing created successfully!"
            )
            return redirect(self.success_url)
        else:
            return self.form_invalid(form)


class PickupUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Pickup
    form_class = PickupForm
    template_name = "listings/pickup_form.html"

    def get_queryset(self):
        return Pickup.objects.filter(is_deleted=False)

    def test_func(self):
        pickup = self.get_object()
        return pickup.can_be_edited_by(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["image_formset"] = PickupImageFormSet(
                self.request.POST, self.request.FILES, instance=self.object
            )
        else:
            context["image_formset"] = PickupImageFormSet(instance=self.object)
        context["is_update"] = True
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        image_formset = context["image_formset"]

        if form.is_valid() and image_formset.is_valid():
            self.object = form.save()
            image_formset.save()
            messages.success(self.request, "Pickup listing updated!")
            return redirect("pickup_detail", pk=self.object.pk)
        else:
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy("pickup_detail", kwargs={"pk": self.object.pk})


class PickupModerateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Pickup
    form_class = PickupForm
    template_name = "listings/pickup_form.html"

    def test_func(self):
        return self.request.user.has_perm("core.view_admin_dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_moderation"] = True
        context["report_id"] = self.request.GET.get("report")
        return context

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.moderated = True
        self.object.save()

        messages.success(self.request, "Moderated content")
        return redirect("pickup_detail", pk=self.object.pk)


class PickupDeleteView(LoginRequiredMixin, UserPassesTestMixin, View):

    def test_func(self):
        """Used to check whether a user can delete a given pickup"""
        pickup = get_object_or_404(Pickup, pk=self.kwargs["pk"])
        return pickup.can_be_edited_by(self.request.user)

    def get(self, request, pk):
        """Display confirmation page"""
        pickup = get_object_or_404(Pickup, pk=pk)

        # Check permission
        if not pickup.can_be_edited_by(request.user):
            messages.error(
                request, "You don't have permission to delete this pickup."
            )
            return redirect("pickup_detail", pk=pk)

        return render(
            request, "listings/pickup_confirm_delete.html", {"pickup": pickup}
        )

    def post(self, request, pk):
        """Perform soft delete"""
        pickup = get_object_or_404(Pickup, pk=pk)

        # Check permission
        if not pickup.can_be_edited_by(request.user):
            messages.error(
                request, "You don't have permission to delete this pickup."
            )
            return redirect("pickup_detail", pk=pk)

        # Soft delete
        pickup.is_deleted = True
        pickup.save()

        messages.success(request, "Pickup listing deleted successfully!")
        return redirect("pickup_list")


class AssignPickupView(LoginRequiredMixin, View):
    def post(self, request, pk):
        pickup = get_object_or_404(Pickup, pk=pk, is_deleted=False)

        if pickup.assign_to_user(request.user):
            messages.success(
                request,
                f"You've been assigned to pickup: {pickup.title}",
            )
        else:
            messages.error(
                request,
                "Unable to assign this pickup. It may no longer be available.",
            )

        return redirect("pickup_detail", pk=pk)


class CompletePickupView(LoginRequiredMixin, View):

    # noinspection PyMethodMayBeStatic
    def post(self, request, pk):
        pickup = get_object_or_404(Pickup, pk=pk, is_deleted=False)

        if pickup.mark_completed(request.user):
            messages.success(
                request, f"Pickup '{pickup.title}' marked as completed!"
            )
        else:
            messages.error(
                request,
                "Unable to complete this pickup. You must be assigned to it.",
            )

        return redirect("pickup_detail", pk=pk)


class MyPickupsView(LoginRequiredMixin, ListView):
    model = Pickup
    template_name = "listings/my_pickups.html"
    context_object_name = "pickups"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["posted_pickups"] = (
            Pickup.objects.filter(
                posted_by=self.request.user, is_deleted=False
            )
            .select_related("assigned_to")
            .prefetch_related("images")
            .order_by("-created_at")
        )

        context["assigned_pickups"] = (
            Pickup.objects.filter(
                assigned_to=self.request.user, is_deleted=False
            )
            .select_related("posted_by")
            .prefetch_related("images")
            .order_by("-created_at")
        )

        context["incoming_requests"] = (
            PickupRequest.objects.filter(
                pickup__posted_by=self.request.user,
                status=PickupRequestStatus.PENDING,
            )
            .select_related("pickup", "requester")
            .order_by("-created_at")
        )

        context["outgoing_requests"] = (
            PickupRequest.objects.filter(
                requester=self.request.user,
                status=PickupRequestStatus.PENDING,
            )
            .select_related("pickup", "pickup__posted_by")
            .order_by("-created_at")
        )

        return context

    def get_queryset(self):
        # Return empty queryset as we're using context data
        return Pickup.objects.none()


class RequestPickupView(LoginRequiredMixin, View):
    def post(self, request, pk):
        pickup = get_object_or_404(Pickup, pk=pk, is_deleted=False)

        if pickup.posted_by == request.user:
            messages.error(request, "You cannot request your own pickup.")
            return redirect("pickup_detail", pk=pk)

        if pickup.status != PickupStatus.AVAILABLE:
            messages.error(
                request, "This pickup is no longer available for requests."
            )
            return redirect("pickup_detail", pk=pk)

        existing = PickupRequest.objects.filter(
            pickup=pickup,
            requester=request.user,
            status__in=[
                PickupRequestStatus.PENDING,
                PickupRequestStatus.APPROVED,
            ],
        ).exists()

        if existing:
            messages.info(
                request, "You already have a request for this pickup."
            )
            return redirect("pickup_detail", pk=pk)

        PickupRequest.objects.create(
            pickup=pickup,
            requester=request.user,
        )

        messages.success(
            request, "Your pickup request has been sent to the poster."
        )
        return redirect("pickup_detail", pk=pk)


class PickupRequestApproveView(LoginRequiredMixin, View):
    def post(self, request, pk):
        pickup_request = get_object_or_404(
            PickupRequest,
            pk=pk,
            pickup__posted_by=request.user,
            pickup__is_deleted=False,
            status=PickupRequestStatus.PENDING,
        )
        pickup = pickup_request.pickup

        pickup_request.status = PickupRequestStatus.APPROVED
        pickup_request.approved_at = timezone.now()
        pickup.assigned_to = pickup_request.requester
        pickup.status = PickupStatus.ASSIGNED
        pickup.approved_user = pickup_request.requester
        pickup.save()
        pickup_request.save()

        PickupRequest.objects.filter(
            pickup=pickup, status=PickupRequestStatus.PENDING
        ).exclude(pk=pickup_request.pk).update(
            status=PickupRequestStatus.DECLINED
        )

        messages.success(request, "Pickup request approved.")
        return redirect("my_pickups")


class PickupRequestDeclineView(LoginRequiredMixin, View):
    def post(self, request, pk):
        pickup_request = get_object_or_404(
            PickupRequest,
            pk=pk,
            pickup__posted_by=request.user,
            pickup__is_deleted=False,
            status=PickupRequestStatus.PENDING,
        )
        pickup_request.status = PickupRequestStatus.DECLINED
        pickup_request.save()
        messages.success(request, "Pickup request declined.")
        return redirect("my_pickups")
