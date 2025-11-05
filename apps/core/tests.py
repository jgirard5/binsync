# Source / AI Citation
# Description: Test suite for core app permissions and views
# AI Use: Claude Code on 11/04/2025
# Prompt Summary: Requested help developing permission testing for the app

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from apps.core.models import CorePermissions
from apps.listings.models import Pickup

User = get_user_model()


class PermissionExistenceTestCase(TestCase):
    def test_core_permissions_exist(self):
        core_ct = ContentType.objects.get_for_model(CorePermissions)

        view_admin_perm = Permission.objects.filter(
            content_type=core_ct, codename="view_admin_dashboard"
        ).first()
        self.assertIsNotNone(view_admin_perm)
        self.assertEqual(view_admin_perm.name, "Can view admin dashboard")

        manage_users_perm = Permission.objects.filter(
            content_type=core_ct, codename="manage_users"
        ).first()
        self.assertIsNotNone(manage_users_perm)
        self.assertEqual(manage_users_perm.name, "Can manage users")

    def test_listings_permissions_exist(self):
        listings_ct = ContentType.objects.get_for_model(Pickup)

        approve_pickup_perm = Permission.objects.filter(
            content_type=listings_ct, codename="approve_pickup"
        ).first()
        self.assertIsNotNone(approve_pickup_perm)
        self.assertEqual(
            approve_pickup_perm.name, "Can approve pickup requests"
        )


class GroupPermissionTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        """
        Manually trigger group and permission setup
        since post_migrate doesn't run in tests
        """
        from apps.core.apps import create_roles

        create_roles(sender=None)

    def test_admin_group_exists(self):
        admin_group = Group.objects.filter(name="admin").first()
        self.assertIsNotNone(admin_group)

    def test_regular_group_exists(self):
        regular_group = Group.objects.filter(name="regular").first()
        self.assertIsNotNone(regular_group)

    def test_admin_group_has_all_permissions(self):
        admin_group = Group.objects.get(name="admin")

        # Get expected permissions
        core_ct = ContentType.objects.get_for_model(CorePermissions)
        listings_ct = ContentType.objects.get_for_model(Pickup)

        core_perms = set(
            Permission.objects.filter(
                content_type=core_ct,
                codename__in=["view_admin_dashboard", "manage_users"],
            ).values_list("codename", flat=True)
        )

        listings_perms = set(
            Permission.objects.filter(
                content_type=listings_ct, codename="approve_pickup"
            ).values_list("codename", flat=True)
        )

        admin_group_perms = set(
            admin_group.permissions.values_list("codename", flat=True)
        )

        # Check that all expected permissions are present
        expected_perms = core_perms | listings_perms
        self.assertTrue(
            expected_perms.issubset(admin_group_perms),
            f"Missing permissions: {expected_perms - admin_group_perms}",
        )

    def test_regular_group_has_no_special_permissions(self):
        regular_group = Group.objects.get(name="regular")

        custom_perms = regular_group.permissions.filter(
            codename__in=[
                "view_admin_dashboard",
                "manage_users",
                "approve_pickup",
            ]
        )
        self.assertEqual(custom_perms.count(), 0)


class UserPermissionTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        """
        Manually trigger group and permission setup
        since post_migrate doesn't run in tests
        """
        from apps.core.apps import create_roles

        create_roles(sender=None)

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin_test", password="testpass123"
        )
        self.regular_user = User.objects.create_user(
            username="regular_test", password="testpass123"
        )
        self.superuser = User.objects.create_superuser(
            username="super_test", password="testpass123"
        )

        admin_group = Group.objects.get(name="admin")
        regular_group = Group.objects.get(name="regular")

        self.admin_user.groups.add(admin_group)
        self.regular_user.groups.add(regular_group)

    def test_admin_user_has_admin_dashboard_permission(self):
        self.assertTrue(self.admin_user.has_perm("core.view_admin_dashboard"))

    def test_admin_user_has_manage_users_permission(self):
        self.assertTrue(self.admin_user.has_perm("core.manage_users"))

    def test_admin_user_has_approve_pickup_permission(self):
        self.assertTrue(self.admin_user.has_perm("listings.approve_pickup"))

    def test_regular_user_cannot_view_admin_dashboard(self):
        self.assertFalse(
            self.regular_user.has_perm("core.view_admin_dashboard")
        )

    def test_regular_user_cannot_manage_users(self):
        self.assertFalse(self.regular_user.has_perm("core.manage_users"))

    def test_regular_user_cannot_approve_pickups(self):
        self.assertFalse(self.regular_user.has_perm("listings.approve_pickup"))

    def test_superuser_has_all_permissions(self):
        self.assertTrue(self.superuser.has_perm("core.view_admin_dashboard"))
        self.assertTrue(self.superuser.has_perm("core.manage_users"))
        self.assertTrue(self.superuser.has_perm("listings.approve_pickup"))


class AdminDashboardViewTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        """
        Manually trigger group and permission setup
        since post_migrate doesn't run in tests
        """
        from apps.core.apps import create_roles

        create_roles(sender=None)

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin_test", password="testpass123"
        )
        self.regular_user = User.objects.create_user(
            username="regular_test", password="testpass123"
        )

        admin_group = Group.objects.get(name="admin")
        regular_group = Group.objects.get(name="regular")

        self.admin_user.groups.add(admin_group)
        self.regular_user.groups.add(regular_group)

        self.admin_dashboard_url = reverse("admin_dashboard")

    def test_anonymous_user_gets_403_forbidden(self):
        response = self.client.get(self.admin_dashboard_url)
        self.assertEqual(response.status_code, 403)

    def test_admin_user_can_access_dashboard(self):
        self.client.login(username="admin_test", password="testpass123")
        response = self.client.get(self.admin_dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/admin_dashboard.html")

    def test_regular_user_gets_403_forbidden(self):
        self.client.login(username="regular_test", password="testpass123")
        response = self.client.get(self.admin_dashboard_url)
        self.assertEqual(response.status_code, 403)

    def test_superuser_can_access_dashboard(self):
        User.objects.create_superuser(
            username="super_test", password="testpass123"
        )
        self.client.login(username="super_test", password="testpass123")
        response = self.client.get(self.admin_dashboard_url)
        self.assertEqual(response.status_code, 200)
