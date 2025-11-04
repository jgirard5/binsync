# Source / AI Citation
# Description: Create models for core app functionality
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Requested guidance in setting up initial functionality
# for the app.

from django.contrib.auth.models import User
from django.db import models


class GroupMessage(models.Model):
    participants = models.ManyToManyField(User, related_name="group_messages")
    name = models.CharField(max_length=255)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_group_messages",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Group Message: {self.name}"


class DirectMessage(models.Model):
    user1 = models.ForeignKey(
        User, related_name="dm_as_user1", on_delete=models.CASCADE
    )
    user2 = models.ForeignKey(
        User, related_name="dm_as_user2", on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return (
            f"Direct Message between {self.user1.username} "
            f"and {self.user2.username}"
        )


class Message(models.Model):
    direct_message = models.ForeignKey(
        DirectMessage,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True,
    )
    group_message = models.ForeignKey(
        GroupMessage,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True,
    )
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender.username}"


class CorePermissions(models.Model):
    """App level permissions"""

    class Meta:
        managed = False  # No database table
        default_permissions = ()  # Don't create default add/change/delete/view
        permissions = [
            ("view_admin_dashboard", "Can view admin dashboard"),
            ("manage_users", "Can manage users"),
        ]
