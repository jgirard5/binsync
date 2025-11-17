# Source / AI Citation
# Description: Setup roles for admin and regular users in Django.
# Give permissions conditionally based on roles
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Requested minimal setup to separate permissions
# for admin and regular users


# Source / AI Citation
# Description: Rework permissions so admin dashboard is visible
# AI Use: ChatGPT on 11/15/2025
# Prompt Summary: Requested help making admin dashboard visible,
# updated apps.py and made signals.py
from django.apps import AppConfig
from django.db.models.signals import m2m_changed, post_migrate


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"

    def ready(self):
        # Import safely here; apps are loaded
        from django.contrib.auth.models import User

        from apps.core.signals import create_roles, sync_user_admin_permissions

        post_migrate.connect(create_roles, sender=self)

        # Sync permissions when users join or leave groups
        m2m_changed.connect(
            sync_user_admin_permissions, sender=User.groups.through
        )
