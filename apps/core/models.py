# Source / AI Citation
# Description: Create models for core app functionality
# AI Use: ChatGPT on 10/18/2025
# Prompt Summary: Requested guidance in setting up initial functionality
# for the app. Helped me create a PickupRequest model as an initial model.

from django.conf import settings
from django.db import models


class PickupRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    address = models.CharField(max_length=255)
    requested_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # These permissions are tied into PickupRequest because it was the
        # first model created and was a simple way to add custom permissions.
        permissions = [
            ("view_admin_dashboard", "Can view admin dashboard"),
            ("approve_pickuprequest", "Can approve pickup requests"),
            ("manage_users", "Can manage users"),
        ]

    def __str__(self):
        return f"{self.user} - {self.address} ({self.requested_date})"
