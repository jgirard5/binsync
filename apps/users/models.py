"""
Source / AI Citation
Description: Upload and display profile pic
AI Use: Claude on 10/28/2025
Prompt Summary: Asked for assistance in creating a way to display
user profile pic and allows the user to select a picture
Also provided guidance for modifying aws configuration, models and views,
had help debugging which resulted in the use of logger
"""

from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="avatars/")

    def __str__(self):
        return self.user.username
