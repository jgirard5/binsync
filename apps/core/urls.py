from django.urls import path

from . import views

# Source / AI Citation
# Description: Report System for Content
# AI Use: CHATGPT Code on 11/13/2025
# Prompt Summary: Requested implementation of
# a reporting system to work for listings and messages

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
    path("messages/", views.unified_message_list, name="message_list"),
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
    path("submit-report/", views.submit_report, name="submit_report"),
    path(
        "admin-dashboard/reports/", views.admin_reports, name="admin_reports"
    ),
    path(
        "admin-dashboard/report/<int:pk>/resolve/",
        views.resolve_report,
        name="resolve_report",
    ),
    path(
        "admin-dashboard/report/<int:pk>/unresolve/",
        views.unresolve_report,
        name="unresolve_report",
    ),
    path(
        "admin-dashboard/report/<int:pk>/delete-content/",
        views.delete_reported_content,
        name="delete_reported_content",
    ),
    path(
        "admin-dashboard/report/<int:pk>/restore-content/",
        views.restore_reported_content,
        name="restore_reported_content",
    ),
    path(
        "admin-dashboard/report/<int:pk>/suspend-user/",
        views.suspend_user_from_report,
        name="suspend_user_from_report",
    ),
    path(
        "admin-dashboard/report/<int:pk>/reinstate-user/",
        views.reinstate_user_from_report,
        name="reinstate_user_from_report",
    ),
]
