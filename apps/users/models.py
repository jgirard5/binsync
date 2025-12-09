import os

from django.conf import settings
from django.db import models
from django.utils import timezone

# Create your models here.
# Source / AI Citation
# Description:  New User Onboarding
# AI Use: ChatGPT on 10/26/2025
# Prompt Summary: Asked how to create a welcome explainer of app
# for first time users

"""
Source / AI Citation
Description: Upload and display profile pic
AI Use: Claude on 10/28/2025
Prompt Summary: Asked for assistance in creating a way to display
user profile pic and allows the user to select a picture
Also provided guidance for modifying aws configuration, models and views,
had help debugging which resulted in the use of logger
"""
"""
Source / AI Citation
Description: track user listings and
AI Use: Claude on 12/8/2025
Prompt Summary: asked for help to add a lifetime pickups/ listing counter to
the dashboard
"""


def unique_avatar_path(instance, filename):
    _, extension = os.path.splitext(filename)
    ext = extension.lower()
    if ext is None or ext not in [".jpg", ".jpeg", ".png", ".gif"]:
        raise ValueError("Invalid file extension")
    ts = timezone.now().strftime("%Y%m%d%H%M%S")
    if not hasattr(instance, "user") or not instance.user:
        raise ValueError("Avatar is being set without a user instance")
    user = instance.user
    unique_filename = f"{user.id}_{ts}{ext}"
    return os.path.join("avatars", unique_filename)


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    image = models.ImageField(
        upload_to=unique_avatar_path, blank=True, null=True
    )
    bio = models.TextField(
        max_length=500,
        blank=True,
        help_text="Tell others about yourself (max 500 characters)",
    )
    sustainability_interests = models.TextField(
        max_length=300,
        blank=True,
        help_text="Sustainability of Interest? (max 300 characters)",
    )
    welcome_seen = models.BooleanField(default=False)
    welcome_seen_at = models.DateTimeField(null=True, blank=True)
    nickname = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Your preferred display "
        "name (takes precedence over real name)",
    )
    name_locked = models.BooleanField(
        default=False,
        help_text="Whether the user's real name is locked from editing",
    )
    name_locked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the real name was first set and locked",
    )

    def get_pickups_posted_count(self):
        """Get the count of pickups posted by this user"""
        from apps.listings.models import Pickup

        return Pickup.objects.filter(posted_by=self.user).count()

    def get_pickups_completed_count(self):
        """Get the count of pickups completed by this user"""
        from apps.listings.models import Pickup, PickupStatus

        return Pickup.objects.filter(
            assigned_to=self.user, status=PickupStatus.COMPLETED
        ).count()

    def mark_welcome_seen(self):
        if not self.welcome_seen:
            self.welcome_seen = True
            self.welcome_seen_at = timezone.now()
            self.save(update_fields=["welcome_seen", "welcome_seen_at"])

    def get_image_url(self):
        if self.image and hasattr(self.image, "url"):
            return self.image.url
        return "/static/images/default-avatar.png"

    def __str__(self):
        return f"Profile for {self.user}"
