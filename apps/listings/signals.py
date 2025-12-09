from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Pickup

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
    Increment the poster's pickups_posted_count when created
    """
    if created:
        instance.posted_by.profile.pickups_posted_count += 1
        instance.posted_by.profile.save(update_fields=["pickups_posted_count"])
