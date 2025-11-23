# Source / AI Citation
# Description: Enhanced notification data with profile images and group names
# AI Use: Claude Code on 11/17/2025
# Prompt Summary: Requested way to provide additional details
# to the toast notifications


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
        recipient_id = await self.get_recipient_id()
        await self.save_message(user, message)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "sender": sender_username,
            },
        )
        # Different kinds of notifications based on message type
        if self.room_name.startswith("dm_"):
            recipient_id = await self.get_recipient_id()
            if recipient_id:
                sender_image = await self.get_sender_image(user)
                await self.channel_layer.group_send(
                    f"user_{recipient_id}_notifications",
                    {
                        "type": "notification_message",
                        "message": message,
                        "sender": sender_username,
                        "sender_image": sender_image,
                        "dm_id": self.room_name.replace("dm_", ""),
                        "chat_type": "direct",
                    },
                )
        elif self.room_name.startswith("group_"):
            participant_ids = await self.get_group_participants()
            sender_image = await self.get_sender_image(user)
            group_name = await self.get_group_name()
            for participant_id in participant_ids:
                if participant_id != user.id:
                    await self.channel_layer.group_send(
                        f"user_{participant_id}_notifications",
                        {
                            "type": "notification_message",
                            "message": message,
                            "sender": sender_username,
                            "sender_image": sender_image,
                            "group_id": self.room_name.replace("group_", ""),
                            "group_name": group_name,
                            "chat_type": "group",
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
    def get_recipient_id(self):
        room_name = self.room_name
        if room_name.startswith("dm_"):
            dm_id = room_name.replace("dm_", "")
            dm = DirectMessage.objects.get(id=dm_id)
            current_user = self.scope["user"]
            if dm.user1 == current_user:
                return dm.user2.id
            else:
                return dm.user1.id
        return None

    @database_sync_to_async
    # Function for getting participants in a group
    def get_group_participants(self):
        room_name = self.room_name
        if room_name.startswith("group_"):
            group_id = room_name.replace("group_", "")
            group = GroupMessage.objects.get(id=group_id)
            # Return list of all participant IDs
            return list(group.participants.values_list("id", flat=True))
        return []

    @database_sync_to_async
    def get_sender_image(self, user):
        if user.profile.image:
            return user.profile.image.url
        return "/static/images/default-avatar.png"

    @database_sync_to_async
    def get_group_name(self):
        room_name = self.room_name
        if room_name.startswith("group_"):
            group_id = room_name.replace("group_", "")
            group = GroupMessage.objects.get(id=group_id)
            return group.name
        return ""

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
        user = self.scope["user"]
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
    async def notification_message(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "type": "notification",
                    "message": event["message"],
                    "sender": event["sender"],
                    "sender_image": event.get("sender_image"),
                    "dm_id": event.get("dm_id"),
                    "group_id": event.get("group_id"),
                    "group_name": event.get("group_name"),
                    "chat_type": event.get("chat_type"),
                }
            )
        )
