# Source / AI Citation
# Description: User profile clickable links template tag
# AI Use: Claude Code on 11/17/2025
# Prompt Summary: Asked for how to create clickable profile links for users

from django import template
from django.urls import reverse
from django.utils.html import format_html

register = template.Library()


@register.simple_tag(takes_context=True)
def user_profile_link(context, user, css_class=""):
    if not user:
        return ""

    display_name = user.get_display_name()
    request = context.get("request")

    if request and request.user == user:
        if css_class:
            return format_html(
                '<span class="{css_class}">{name}</span>',
                css_class=css_class,
                name=display_name,
            )
        else:
            return display_name

    profile_url = reverse("public_profile", kwargs={"username": user.username})

    if css_class:
        return format_html(
            '<a href="{url}" class="{css_class}">{name}</a>',
            url=profile_url,
            css_class=css_class,
            name=display_name,
        )
    else:
        return format_html(
            '<a href="{url}">{name}</a>', url=profile_url, name=display_name
        )


@register.filter
def profile_url(user):
    if not user:
        return "#"

    return reverse("public_profile", kwargs={"username": user.username})
