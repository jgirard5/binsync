from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.listings.models import Pickup, PickupStatus

User = get_user_model()

"""
Source / AI Citation
Description: track user listings and
AI Use: Claude on 12/8/2025
Prompt Summary: asked for help to add a lifetime pickups/ listing counter
to the dashboard
"""


class Command(BaseCommand):
    help = "Initialize pickup counters for all existing users"

    def handle(self, *args, **options):
        for user in User.objects.all():
            posted_count = Pickup.objects.filter(posted_by=user).count()
            completed_count = Pickup.objects.filter(
                assigned_to=user, status=PickupStatus.COMPLETED
            ).count()

            user.profile.pickups_posted_count = posted_count
            user.profile.pickups_completed_count = completed_count
            user.profile.save(
                update_fields=[
                    "pickups_posted_count",
                    "pickups_completed_count",
                ]
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"User {user.username}: {posted_count} posted, "
                    f"{completed_count} completed"
                )
            )

        self.stdout.write(
            self.style.SUCCESS("Successfully initialized all counters")
        )
