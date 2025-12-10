# Source / AI Citation
# Description: Added moderation option for reported listings
# Adding a moderation banner, moderation mode, reports option
# AI Use: CHAT GPT Code on 12/8/2025
# Prompt Summary: Asked how to make a moderation system for
# Edittng reported content.

from django.urls import path

from . import views

urlpatterns = [
    path("", views.PickupListView.as_view(), name="pickup_list"),
    path("<int:pk>/", views.PickupDetailView.as_view(), name="pickup_detail"),
    path("create/", views.PickupCreateView.as_view(), name="pickup_create"),
    path(
        "<int:pk>/edit/",
        views.PickupUpdateView.as_view(),
        name="pickup_update",
    ),
    path(
        "<int:pk>/delete/",
        views.PickupDeleteView.as_view(),
        name="pickup_delete",
    ),
    path(
        "<int:pk>/assign/",
        views.AssignPickupView.as_view(),
        name="pickup_assign",
    ),
    path(
        "<int:pk>/complete/",
        views.CompletePickupView.as_view(),
        name="pickup_complete",
    ),
    path("my-pickups/", views.MyPickupsView.as_view(), name="my_pickups"),
    path(
        "pickups/<int:pk>/request/",
        views.RequestPickupView.as_view(),
        name="pickup_request_create",
    ),
    path(
        "pickup-requests/<int:pk>/approve/",
        views.PickupRequestApproveView.as_view(),
        name="pickup_request_approve",
    ),
    path(
        "pickup-requests/<int:pk>/decline/",
        views.PickupRequestDeclineView.as_view(),
        name="pickup_request_decline",
    ),
    path(
        "pickup/<int:pk>/moderate/",
        views.PickupModerateView.as_view(),
        name="pickup_moderate",
    ),
]
