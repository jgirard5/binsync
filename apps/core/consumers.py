import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model

from .models import DirectMessage, GroupMessage, Message

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    # Connection function,
    # this creates a channel layer for a group message
    async def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"
        user = self.scope["user"]
        if not user.is_authenticated:
            await self.close()
            return
        await self.channel_layer.group_add(
            self.room_group_name, self.channel_name
        )
        await self.accept()

    # Disconnection function
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name, self.channel_name
        )

    # Receiving text from a message
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json["message"]
        sender_username = text_data_json["sender"]
        user = self.scope["user"]
        await self.save_message(user, message)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "sender": sender_username,
            },
        )

    # Sends chat message through WebSocket
    async def chat_message(self, event):
        message = event["message"]
        sender = event["sender"]

        await self.send(
            text_data=json.dumps({"message": message, "sender": sender})
        )

    # Saves chat message to database
    @database_sync_to_async
    def save_message(self, user, content):
        room_name = self.room_name
        # Determine if the chat is a direct or group message
        if room_name.startswith("dm_"):
            dm_id = room_name.replace("dm_", "")
            dm = DirectMessage.objects.get(id=dm_id)
            Message.objects.create(
                direct_message=dm, sender=user, content=content
            )
        elif room_name.startswith("group_"):
            group_id = room_name.replace("group_", "")
            group = GroupMessage.objects.get(id=group_id)
            Message.objects.create(
                group_message=group, sender=user, content=content
            )


class NotificationConsumer(AsyncWebsocketConsumer):
    # Connection and disconnection functions for notifications
    async def connect(self):
        user = self.scope["User"]
        if not user.is_authenticated:
            await self.close()
            return

        self.user_group_name = f"user_{user.id}_notifications"

        await self.channel_layer.group_add(
            self.user_group_name, self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "user_group_name"):
            await self.channel_layer.group_discard(
                self.user_group_name, self.channel_name
            )

    # Message for notification from room group
