
from django.contrib.auth.decorators import login_required
from django.urls import path

from .views import (
    ProfileView,
    UpdateNameView,
    UpdateProfileImageView,
    DeleteAccountView,
)

urlpatterns = [
    path("profile/", login_required(ProfileView.as_view()), name="profile"),
    path(
        "name/",
        login_required(UpdateNameView.as_view()),
        name="users_update_name",
    ),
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
