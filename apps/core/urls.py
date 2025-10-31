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
    path(
        "messages/dm/", views.direct_message_list, name="direct_message_list"
    ),
    path(
        "messages/dm/<int:dm_id>/",
        views.direct_message_detail,
        name="direct_message_detail",
    ),
    path(
        "messages/dm/create/<int:user_id>/",
        views.create_direct_message,
        name="create_direct_message",
    ),
    path(
        "messages/group/", views.group_message_list, name="group_message_list"
    ),
    path(
        "messages/group/<int:group_id>/",
        views.group_message_detail,
        name="group_message_detail",
    ),
    path(
        "messages/group/create/",
        views.create_group_message,
        name="create_group_message",
    ),
]
