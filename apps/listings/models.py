# Source / AI Citation
# Description: Pickup and PickupImage models for trash/recycling listings
# AI Use: Claude Code on 11/03/2025
# Prompt Summary: Requested implementation of a comprehensive pickup listings
# feature to replace the unused PickupRequest model from core app
# Source / AI Citation
# Description: Adding privacy settings for listing images
# AI Use: Claude Code on 12/03/2025
# Prompt Summary: Requested help implementing privacy settings for images
# Source / AI Citation
# Description: Added moderation option for reported listings
# Adding a moderation banner, moderation mode, reports option
# AI Use: CHAT GPT Code on 12/8/2025
# Prompt Summary: Asked how to make a moderation system for
# Edittng reported content.
import os

from django.conf import settings
from django.db import models
from django.utils import timezone


def pickup_image_path(instance, filename):
    """Create image path for pickup images based on user"""
    _, extension = os.path.splitext(filename)
    ext = extension.lower()
    if ext not in [".jpg", ".jpeg", ".png", ".gif"]:
        raise ValueError("Invalid file extension")
    ts = timezone.now().strftime("%Y%m%d%H%M%S")
    unique_filename = f"{instance.pickup.posted_by.id}_{ts}_{filename}"
    return os.path.join(
        "pickups", str(instance.pickup.posted_by.id), unique_filename
    )


class PickupStatus(models.TextChoices):
    AVAILABLE = "available", "Available"
    ASSIGNED = "assigned", "Assigned"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class Pickup(models.Model):
    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posted_pickups",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_pickups",
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    address = models.CharField(max_length=255)
    size = models.IntegerField(help_text="Number of trash bags/recycling bins")
    price = models.DecimalField(
        max_digits=6, decimal_places=2, help_text="Price in dollars"
    )
    status = models.CharField(
        max_length=20,
        choices=PickupStatus.choices,
        default=PickupStatus.AVAILABLE,
    )
    images_private = models.BooleanField(
        default=False,
        help_text="If enabled, images are only "
        "visible to you and the assigned recycler.",
    )
    moderated = models.BooleanField(default=False)
    requested_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)

    photo_hidden = models.BooleanField(default=False)
    approved_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_pickups",
    )

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("approve_pickup", "Can approve pickup requests"),
        ]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["requested_date"]),
        ]

    def __str__(self):
        return f"{self.title} - {self.posted_by} ({self.status})"

    def can_be_edited_by(self, user):
        return self.posted_by == user

    def can_be_assigned_to(self, user):
        return self.status == PickupStatus.AVAILABLE and self.posted_by != user

    def can_be_moderated_by(self, user):
        return self.has_perm("core.view_admin_dashboard")

    def assign_to_user(self, user):
        if self.can_be_assigned_to(user):
            self.assigned_to = user
            self.status = PickupStatus.ASSIGNED
            self.approved_user = user
            self.save()
            return True
        return False

    def mark_completed(self, user):
        if self.assigned_to == user and self.status == PickupStatus.ASSIGNED:
            self.status = PickupStatus.COMPLETED
            self.save()
            return True
        return False

    def user_can_see_images(self, user):
        if not self.images.exists():
            return False

        if self.images_private:
            return (
                user == self.posted_by
                or user == self.assigned_to
                or user.has_perm("core.view_admin_dashboard")
            )

        return True


class PickupImage(models.Model):
    """
    Separate model for Pickup Image so that a Pickup can have
    multiple images
    """

    pickup = models.ForeignKey(
        Pickup, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to=pickup_image_path)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["uploaded_at"]

    def __str__(self):
        return f"Image for {self.pickup.title}"


class PickupRequestStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    DECLINED = "declined", "Declined"


class PickupRequest(models.Model):
    pickup = models.ForeignKey(
        Pickup, on_delete=models.CASCADE, related_name="pickup_requests"
    )
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pickup_requests",
    )
    status = models.CharField(
        max_length=20,
        choices=PickupRequestStatus.choices,
        default=PickupRequestStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Request by {self.requester} for {self.pickup} ({self.status})"


def mark_completed(self, user):
    if self.assigned_to == user and self.status == PickupStatus.ASSIGNED:
        self.status = PickupStatus.COMPLETED
        self.save()

        # Increment the completed count
        user.profile.pickups_completed_count += 1
        user.profile.save(update_fields=["pickups_completed_count"])

        return True
    return False
