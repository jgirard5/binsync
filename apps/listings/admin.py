# Source / AI Citation
# Description: Admin interface configuration for pickup listings
# AI Use: Claude Code on 11/03/2025
# Prompt Summary: Requested implementation of a comprehensive pickup listings
# feature to replace the unused PickupRequest model from core app

from django.contrib import admin

from .models import Pickup, PickupImage


class PickupImageInline(admin.TabularInline):
    model = PickupImage
    extra = 1
    fields = ["image", "uploaded_at"]
    readonly_fields = ["uploaded_at"]


@admin.register(Pickup)
class PickupAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "posted_by",
        "status",
        "price",
        "size",
        "requested_date",
        "created_at",
    ]
    list_filter = ["status", "created_at", "requested_date"]
    search_fields = ["title", "description", "address", "posted_by__username"]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [PickupImageInline]
    fieldsets = (
        (
            "Listing Information",
            {"fields": ("title", "description", "address")},
        ),
        (
            "Details",
            {"fields": ("size", "price", "requested_date")},
        ),
        (
            "Users",
            {"fields": ("posted_by", "assigned_to", "status")},
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        qs = super().get_queryset(request)
        return qs.select_related("posted_by", "assigned_to")


@admin.register(PickupImage)
class PickupImageAdmin(admin.ModelAdmin):
    list_display = ["pickup", "uploaded_at"]
    list_filter = ["uploaded_at"]
    readonly_fields = ["uploaded_at"]
