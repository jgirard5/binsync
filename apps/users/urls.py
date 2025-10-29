# Source / AI Citation
# Description:  New User Onboarding
# AI Use: ChatGPT on 10/26/2025
# Prompt Summary: Asked how to create a welcome explainer of app
# for first time users

from django.contrib.auth.decorators import login_required
from django.urls import path

from .views import (
    DeleteAccountView,
    ProfileView,
    UpdateNameView,
    UpdateProfileImageView,
    welcome_seen_api,
)

urlpatterns = [
    path("profile/", login_required(ProfileView.as_view()), name="profile"),
    path(
        "name/",
        login_required(UpdateNameView.as_view()),
        name="users_update_name",
    ),
    path("api/welcome-seen/", welcome_seen_api, name="welcome_seen_api"),
    path(
        "profile-image/",
        login_required(UpdateProfileImageView.as_view()),
        name="users_update_profile_image",
    ),
    path(
        "delete-account/",
        login_required(DeleteAccountView.as_view()),
        name="users_delete_account",
    ),
]
