from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Profile

User = get_user_model()


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = "Profile"
    fk_name = "user"


# Unregister the default User admin
admin.site.unregister(User)


# Extend the default User admin
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
