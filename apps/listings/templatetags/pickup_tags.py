from django import template

register = template.Library()


@register.simple_tag
def can_see_pickup_images(pickup, user):
    return pickup.user_can_see_images(user)
