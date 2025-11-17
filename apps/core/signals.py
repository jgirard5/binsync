# Source / AI Citation
# Description: Rework permissions so admin dashboard is visible
# AI Use: ChatGPT on 11/15/2025
# Prompt Summary: Requested help making admin dashboard visible,
# updated apps.py and made signals.py
from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import m2m_changed, post_migrate
from django.dispatch import receiver


@receiver(post_migrate)
def create_roles(sender, **kwargs):
    if sender.name != "apps.core":
        return

    from apps.core.models import CorePermissions
    from apps.listings.models import Pickup

    # Create groups
    regular_group, _ = Group.objects.get_or_create(name="regular")
    admin_group, _ = Group.objects.get_or_create(name="admin")

    # Core permissions
    core_ct = ContentType.objects.get_for_model(CorePermissions)
    core_perms = Permission.objects.filter(
        content_type=core_ct,
        codename__in=["view_admin_dashboard", "manage_users"],
    )

    # Optional listing permissions
    listings_ct = ContentType.objects.get_for_model(Pickup)
    listings_perms = Permission.objects.filter(
        content_type=listings_ct,
        codename__in=["approve_pickup"],
    )

    # Assign permissions to admin group
    admin_group.permissions.set(list(core_perms) + list(listings_perms))

    # Regular group gets no special perms
    regular_group.permissions.clear()


@receiver(m2m_changed, sender=User.groups.through)
def sync_user_admin_permissions(sender, instance, action, pk_set, **kwargs):
    if action != "post_add":
        return

    try:
        admin_group = Group.objects.get(name="admin")
    except Group.DoesNotExist:
        return

    if admin_group.pk in pk_set:
        for perm in admin_group.permissions.all():
            instance.user_permissions.add(perm)
        instance.save()
