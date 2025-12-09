# Source / AI Citation
# Description: Create models for core app functionality
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Requested guidance in setting up initial functionality
# for the app.
#
# Source / AI Citation
# Description: Report System for Content
# AI Use: CHATGPT Code on 11/13/2025
# Prompt Summary: Requested implementation of
# a reporting system to work for listings and messages

# Source / AI Citation
# Description: Added moderation option for reported listings
# Adding a moderation banner, moderation mode, reports option
# AI Use: CHAT GPT Code on 12/8/2025
# Prompt Summary: Asked how to make a moderation system for
# Edittng reported content.
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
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
            f"Direct Message between "
            f"{self.user1.get_display_name()} and "
            f"{self.user2.get_display_name()}"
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
    is_deleted = models.BooleanField(default=False)

    def __str__(self):
        return f"Message from {self.sender.get_display_name()}"


class CorePermissions(models.Model):
    """App level permissions"""

    class Meta:
        managed = False  # No database table
        default_permissions = ()  # Don't create default add/change/delete/view
        permissions = [
            ("view_admin_dashboard", "Can view admin dashboard"),
            ("manage_users", "Can manage users"),
        ]


class Report(models.Model):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="reports_made",
    )

    details = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    resolved = models.BooleanField(default=False)
    action_taken = models.CharField(max_length=255, blank=True)
    moderated = models.BooleanField(default=False)

    def __str__(self):
        return f"Report on {self.content_type} #{self.object_id}"
