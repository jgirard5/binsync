# Source / AI Citation
# Description: Create models for core app functionality
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Requested guidance in setting up initial functionality
# for the app. Helped me create a PickupRequest model as an initial model.

from django.conf import settings
from django.contrib.auth.models import User
from django.db import models


class PickupRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    address = models.CharField(max_length=255)
    requested_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # These permissions are tied into PickupRequest because it was the
        # first model created and was a simple way to add custom permissions.
        permissions = [
            ("view_admin_dashboard", "Can view admin dashboard"),
            ("approve_pickuprequest", "Can approve pickup requests"),
            ("manage_users", "Can manage users"),
        ]

    def __str__(self):
        return f"{self.user} - {self.address} ({self.requested_date})"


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
