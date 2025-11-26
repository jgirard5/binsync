from django.urls import re_path

from apps.core import consumers

websocket_urlpatterns = [
    re_path(r"chat/(?P<room_name>[\w_]+)/$", consumers.ChatConsumer.as_asgi()),
    re_path(r"notifications/$", consumers.NotificationConsumer.as_asgi()),
]
