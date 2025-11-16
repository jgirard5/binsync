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

    from apps.core.models import CorePermissions
    from apps.listings.models import Pickup

    regular_group, _ = Group.objects.get_or_create(name="regular")
    admin_group, _ = Group.objects.get_or_create(name="admin")

    core_ct = ContentType.objects.get_for_model(CorePermissions)
    core_perms = Permission.objects.filter(
        content_type=core_ct,
        codename__in=["view_admin_dashboard", "manage_users"],
    )

    listings_ct = ContentType.objects.get_for_model(Pickup)
    listings_perms = Permission.objects.filter(
        content_type=listings_ct,
        codename__in=["approve_pickup"],
    )

    # noinspection PyUnresolvedReferences
    admin_group.permissions.set(list(core_perms) + list(listings_perms))

    regular_group.permissions.clear()


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"

    def ready(self):
        post_migrate.connect(create_roles, sender=self)
