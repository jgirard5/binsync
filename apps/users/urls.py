# Source / AI Citation
# Description:  New User Onboarding
# AI Use: ChatGPT on 10/26/2025
# Prompt Summary: Asked how to create a welcome explainer of app
# for first time users

from django.contrib.auth.decorators import login_required
from django.urls import path

from .views import (
    ProfileView,
    PublicProfileView,
    UpdateNameView,
    UpdateNicknameView,
    UpdateProfileImageView,
    UpdateProfileView,
    delete_account,
    welcome_seen_api,
)

urlpatterns = [
    path("profile/", login_required(ProfileView.as_view()), name="profile"),
    path(
        "profile/update/",
        login_required(UpdateProfileView.as_view()),
        name="users_update_profile",
    ),
    path(
        "profile/<str:username>/",
        login_required(PublicProfileView.as_view()),
        name="public_profile",
    ),
    path(
        "name/",
        login_required(UpdateNameView.as_view()),
        name="users_update_name",
    ),
    path(
        "nickname/",
        login_required(UpdateNicknameView.as_view()),
        name="users_update_nickname",
    ),
    path("api/welcome-seen/", welcome_seen_api, name="welcome_seen_api"),
    path(
        "profile-image/",
        login_required(UpdateProfileImageView.as_view()),
        name="users_update_profile_image",
    ),
    path(
        "delete-account/",
        delete_account,
        name="users_delete_account",
    ),
]
