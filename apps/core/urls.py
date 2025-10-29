from django.urls import path

from . import views
from .views import delete_account

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "dashboard/", views.UserDashboardView.as_view(), name="user_dashboard"
    ),
    path(
        "admin-dashboard/",
        views.AdminDashboardView.as_view(),
        name="admin_dashboard",
    ),
    path(
        "profile/delete/",
        delete_account,
        name='users_delete_account'
    ),
]
