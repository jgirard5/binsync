# Source / AI Citation
# Description: Setup roles for admin and regular users in Django.
# Give permissions conditionally based on roles
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Requested minimal setup to separate permissions
# for admin and regular users

from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_roles(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission
    from django.contrib.contenttypes.models import ContentType

    from apps.core.models import PickupRequest

    regular_group, _ = Group.objects.get_or_create(name="regular")
    admin_group, _ = Group.objects.get_or_create(name="admin")

    ct = ContentType.objects.get_for_model(PickupRequest)
    perms = Permission.objects.filter(
        content_type=ct,
        codename__in=[
            "view_admin_dashboard",
            "approve_pickuprequest",
            "manage_users",
        ],
    )

    # noinspection PyUnresolvedReferences
    admin_group.permissions.set(perms)

    regular_group.permissions.clear()


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"

    def ready(self):
        post_migrate.connect(create_roles, sender=self)
