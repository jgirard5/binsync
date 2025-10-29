# Source / AI Citation
# Description:  New User Onboarding
# AI Use: ChatGPT on 10/26/2025
# Prompt Summary: Asked how to create a welcome explainer of app
# for first time users
from django.conf import settings
from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)


@receiver(user_logged_in)
def set_welcome_session(sender, user, request, **kwargs):
    if hasattr(user, "profile") and not user.profile.welcome_seen:
        request.session["show_welcome"] = True
    elif not hasattr(user, "profile"):
        # If users somehow don't have a profile, create one
        profile = Profile.objects.create(user=user)
        request.session["show_welcome"] = False
        profile.welcome_seen = True
        profile.welcome_seen_at = timezone.now()
        profile.save(update_fields=["welcome_seen", "welcome_seen_at"])
