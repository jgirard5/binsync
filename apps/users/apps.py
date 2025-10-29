# Source / AI Citation
# Description:  New User Onboarding
# AI Use: ChatGPT on 10/26/2025
# Prompt Summary: Asked how to create a welcome explainer of app
# for first time users

from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.users"

    def ready(self):
        from . import signals  # noqa: F401
