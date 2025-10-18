from django.contrib.auth.decorators import login_required
from django.urls import path

from .views import ProfileView, UpdateNameView

urlpatterns = [
    path("profile/", login_required(ProfileView.as_view()), name="profile"),
    path(
        "name/",
        login_required(UpdateNameView.as_view()),
        name="users_update_name",
    ),
]
