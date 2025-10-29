from django.urls import path

from . import views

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
]
