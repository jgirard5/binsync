from django.contrib.auth import get_user_model
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Pickup, PickupStatus

User = get_user_model()

"""
Source / AI Citation
Description: track user listings and
AI Use: Claude on 12/8/2025
Prompt Summary: asked for help to add a lifetime pickups/ listing counter to
the dashboard
"""


@receiver(post_save, sender=Pickup)
def increment_pickups_posted(sender, instance, created, **kwargs):
    """
    Increment the poster's pickups_posted_count when a new pickup is created
    """
    if created:
        profile = instance.posted_by.profile
        profile.pickups_posted_count += 1
        profile.save(update_fields=["pickups_posted_count"])


@receiver(pre_save, sender=Pickup)
def store_old_status(sender, instance, **kwargs):
    """
    Store the old status before saving to detect status changes
    """
    if instance.pk:
        try:
            old_instance = Pickup.objects.get(pk=instance.pk)
            instance._old_status = old_instance.status
        except Pickup.DoesNotExist:
            instance._old_status = None
    else:
        instance._old_status = None


@receiver(post_save, sender=Pickup)
def increment_pickups_completed(sender, instance, created, **kwargs):
    """
    Increment the assigned user's pickups_completed_count when status changes
    to COMPLETED
    """
    if not created and instance.assigned_to:
        old_status = getattr(instance, "_old_status", None)
        # Check if status just changed to COMPLETED
        if (
            old_status != PickupStatus.COMPLETED
            and instance.status == PickupStatus.COMPLETED
        ):
            profile = instance.assigned_to.profile
            profile.pickups_completed_count += 1
            profile.save(update_fields=["pickups_completed_count"])
