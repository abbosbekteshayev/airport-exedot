from typing import Optional, TYPE_CHECKING, Any
from dataclasses import dataclass, field

if TYPE_CHECKING:
    from apps.user.models import User
    from apps.chat.models import Chat
    from apps.chat.ws.client import WSClient


@dataclass
class WSMessage:
    """Encapsulates WebSocket message context with convenient reply methods"""

    event_type: str
    data: dict
    channel_name: str
    room_group_name: str
    ws_client: "WSClient"
    scope: dict = field(default_factory=dict)
    user: Optional["User"] = None
    chat: Optional["Chat"] = None

    async def reply(self, data: dict, type_: Optional[str] = None) -> None:
        """Send to the current device only"""
        await self.ws_client.send_to_channel(
            self.channel_name,
            data,
            type_ or self.event_type
        )

    async def reply_group(self, data: dict, type_: Optional[str] = None) -> None:
        """Broadcast to all users in the room"""
        await self.ws_client.send_to_group(
            self.room_group_name,
            data,
            type_ or self.event_type
        )

    async def reply_user(self, user_id: int, data: dict, type_: Optional[str] = None) -> None:
        """Send to all devices of a specific user"""
        await self.ws_client.send_to_user_socket(user_id, data, type_ or self.event_type)

    async def send_error(self, message: str) -> None:
        """Send error message to current device"""
        from apps.chat.constants import EventType
        await self.reply({'error': message}, type_=EventType.ERROR)
