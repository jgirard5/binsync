from django.apps import AppConfig

# Source / AI Citation
# Description:  New User Onboarding
# AI Use: ChatGPT on 10/26/2025
# Prompt Summary: Asked how to create a welcome explainer of app
# for first time users

"""
Source / AI Citation
Description: track user listings and
AI Use: Claude on 12/8/2025
Prompt Summary: asked for help to add a lifetime pickups/ listing counter to
the dashboard
"""


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.users"

    def ready(self):
        from django.contrib.auth import get_user_model

        from . import signals  # noqa: F401

        User = get_user_model()

        def get_display_name(self):
            if not hasattr(self, "profile"):
                return self.username

            if self.profile.nickname and self.profile.nickname.strip():
                return self.profile.nickname.strip()

            full_name = f"{self.first_name} {self.last_name}".strip()
            if full_name:
                return full_name

            return self.username

        User.get_display_name = get_display_name
