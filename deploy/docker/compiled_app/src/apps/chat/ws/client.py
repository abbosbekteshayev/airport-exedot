from typing import Optional

from channels.layers import get_channel_layer

from apps.chat.constants import EventType


class WSClient:
    """
    Async abstraction over channel layer operations.
    Provides methods for sending messages and managing groups.
    """

    def __init__(self, channel_layer=None):
        self.channel_layer = channel_layer or get_channel_layer()

    async def add_to_group(self, group: str, channel: str) -> None:
        await self.channel_layer.group_add(group, channel)

    async def remove_from_group(self, group: str, channel: str) -> None:
        await self.channel_layer.group_discard(group, channel)

    async def send_to_group(self, group: str, data: dict, type_: Optional[str] = None) -> None:
        event = self._create_event(data, type_)
        await self.channel_layer.group_send(group, event)

    async def send_to_channel(self, channel: str, data: dict, type_: Optional[str] = None) -> None:
        """Send message to a specific channel"""
        event = self._create_event(data, type_)
        await self.channel_layer.send(channel, event)

    async def add_to_room(self, room_name: str, channel: str) -> None:
        group = f"chat_{room_name}"
        await self.add_to_group(group, channel)

    async def remove_from_room(self, room_name: str, channel: str) -> None:
        group = f"chat_{room_name}"
        await self.remove_from_group(group, channel)

    async def send_to_room(self, room_name: str, data: dict, type_: Optional[str] = None) -> None:
        group = f"chat_{room_name}"
        await self.send_to_group(group, data, type_)

    async def add_to_user_socket(self, user_id: int, channel: str) -> None:
        """Add channel to user's personal socket group"""
        group = f"user_{user_id}"
        await self.add_to_group(group, channel)

    async def remove_from_user_socket(self, user_id: int, channel: str) -> None:
        """Remove channel from user's personal socket group"""
        group = f"user_{user_id}"
        await self.remove_from_group(group, channel)

    async def send_to_user_socket(self, user_id: int, data: dict, type_: Optional[str] = None) -> None:
        """Send message to all of user's connected devices"""
        group = f"user_{user_id}"
        await self.send_to_group(group, data, type_)

    async def send_to_users(self, user_ids: list, data: dict, type_: Optional[str] = None) -> None:
        """Send message to multiple users"""
        for user_id in user_ids:
            await self.send_to_user_socket(user_id, data, type_)

    def _create_event(self, data: dict, type_: Optional[str] = None) -> dict:
        if type_:
            data = {'type': type_, **data}
        return {
            'type': EventType.BROADCAST,
            'data': data
        }
