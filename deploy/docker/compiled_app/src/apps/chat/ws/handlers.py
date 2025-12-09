import logging
from django.utils import timezone

from apps.chat.constants import EventType
from apps.chat.ws.message import WSMessage
from apps.chat.dataclasses import (
    SendMessageDTO, EditMessageDTO, DeleteMessageDTO,
    MarkAsReadDTO, FetchMessagesDTO, ReactToMessageDTO,
)
from core.exceptions.base import ValidationException

logger = logging.getLogger(__name__)

_handlers = {}


def ws_handler(event_type: str):
    """Decorator to register WebSocket event handlers"""
    def decorator(func):
        _handlers[event_type.lower()] = func
        return func
    return decorator


def get_handlers():
    return _handlers


@ws_handler(EventType.MESSAGE_SEND)
async def handle_send_message(msg: WSMessage):
    """
    Handle sending a new message with optional file attachments

    Text message:
    {"type": "message.send", "content": "Hello!", "message_type": "text"}

    Image/Document message:
    {"type": "message.send", "content": "Check this out", "message_type": "image",
     "attachment_ids": ["file-id-1", "file-id-2"]}

    Audio/Video message (requires duration):
    {"type": "message.send", "content": "Voice message", "message_type": "audio",
     "attachment_ids": ["file-id"], "duration": 45}
    """
    from apps.chat.services import MessageService

    try:
        dto = SendMessageDTO.from_dict(msg.data)
        dto.validate()

        message = await MessageService.create_message(msg.chat, msg.user, dto)
        if not message:
            await msg.send_error('Failed to save message')
            return

        message_data = await MessageService.serialize_message(message)

        await msg.reply_group(message_data, type_=EventType.MESSAGE_SENT)

    except ValidationException as e:
        await msg.send_error(str(e))
    except Exception as e:
        logger.error(f"Error handling message.send: {str(e)}", exc_info=True)
        await msg.send_error(f'Internal server error: {str(e)}')


@ws_handler(EventType.MESSAGE_EDIT)
async def handle_edit_message(msg: WSMessage):
    """
    Edit a message
    {"type": "message.edit", "message_id": "...", "content": "..."}
    """
    from apps.chat.services import MessageService

    try:
        dto = EditMessageDTO.from_dict(msg.data)
        dto.validate()

        message = await MessageService.update_message(msg.user, dto)
        if not message:
            await msg.send_error('Failed to edit message or permission denied')
            return

        # Broadcast to group
        await msg.reply_group({
            'message_id': str(message.id),
            'content': message.content,
            'edited_at': message.edited_at.isoformat()
        }, type_=EventType.MESSAGE_EDITED)

    except ValidationException as e:
        await msg.send_error(str(e))
    except Exception as e:
        logger.error(f"Error handling message.edit: {str(e)}", exc_info=True)
        await msg.send_error('Internal server error')


@ws_handler(EventType.MESSAGE_DELETE)
async def handle_delete_message(msg: WSMessage):
    """
    Delete a message
    {"type": "message.delete", "message_id": "..."}
    """
    from apps.chat.services import MessageService

    try:
        # Validate and parse DTO
        dto = DeleteMessageDTO.from_dict(msg.data)
        dto.validate()

        # Delete message via service
        success = await MessageService.delete_message(msg.user, dto)
        if not success:
            await msg.send_error('Failed to delete message or permission denied')
            return

        # Broadcast to group
        await msg.reply_group({
            'message_id': dto.message_id,
            'deleted_at': timezone.now().isoformat()
        }, type_=EventType.MESSAGE_DELETED)

    except ValidationException as e:
        await msg.send_error(str(e))
    except Exception as e:
        logger.error(f"Error handling message.delete: {str(e)}", exc_info=True)
        await msg.send_error('Internal server error')


@ws_handler(EventType.USER_TYPING_START)
async def handle_typing_start(msg: WSMessage):
    """
    Typing indicator start
    {"type": "user.typing_start"}
    """
    await msg.reply_group({
        'user_id': msg.user.id,
        'username': msg.user.username,
        'is_typing': True
    }, type_=EventType.USER_TYPING)


@ws_handler(EventType.USER_TYPING_STOP)
async def handle_typing_stop(msg: WSMessage):
    """
    Typing indicator stop
    {"type": "user.typing_stop"}
    """
    await msg.reply_group({
        'user_id': msg.user.id,
        'username': msg.user.username,
        'is_typing': False
    }, type_=EventType.USER_TYPING)


@ws_handler(EventType.MESSAGE_MARK_READ)
async def handle_mark_as_read(msg: WSMessage):
    """
    Mark messages as read
    {"type": "message.mark_read", "message_ids": ["...", "..."]}
    """
    from apps.chat.services import MessageService

    try:
        # Validate and parse DTO
        dto = MarkAsReadDTO.from_dict(msg.data)
        dto.validate()

        # Mark messages as read via service
        await MessageService.mark_messages_as_read(msg.user, dto)

        # Broadcast to group
        await msg.reply_group({
            'message_ids': dto.message_ids,
            'user_id': msg.user.id,
            'read_at': timezone.now().isoformat()
        }, type_=EventType.MESSAGES_READ)

    except ValidationException as e:
        await msg.send_error(str(e))
    except Exception as e:
        logger.error(f"Error handling message.mark_read: {str(e)}", exc_info=True)
        await msg.send_error('Internal server error')


@ws_handler(EventType.MESSAGE_FETCH)
async def handle_get_messages(msg: WSMessage):
    """
    Fetch message history
    {"type": "message.fetch", "limit": 50, "offset": 0}
    """
    from apps.chat.services import MessageService

    try:
        # Validate and parse DTO
        dto = FetchMessagesDTO.from_dict(msg.data)
        dto.validate()

        # Fetch messages via service
        messages = await MessageService.fetch_messages(msg.chat, dto)

        # Reply to user only (not broadcast)
        await msg.reply({
            'messages': messages,
            'limit': dto.limit,
            'offset': dto.offset
        }, type_=EventType.MESSAGES_FETCHED)

    except ValidationException as e:
        await msg.send_error(str(e))
    except Exception as e:
        logger.error(f"Error handling message.fetch: {str(e)}", exc_info=True)
        await msg.send_error('Internal server error')


@ws_handler(EventType.MESSAGE_REACT)
async def handle_react_to_message(msg: WSMessage):
    """
    React to a message
    {"type": "message.react", "message_id": "...", "reaction_type": "👍"}
    """
    from apps.chat.services import MessageService

    try:
        # Validate and parse DTO
        dto = ReactToMessageDTO.from_dict(msg.data)
        dto.validate()

        # Add reaction via service
        success = await MessageService.add_reaction(msg.user, dto)
        if not success:
            await msg.send_error('Failed to add reaction')
            return

        # Broadcast to group
        await msg.reply_group({
            'message_id': dto.message_id,
            'user_id': msg.user.id,
            'reaction_type': dto.reaction_type
        }, type_=EventType.MESSAGE_REACTED)

    except ValidationException as e:
        await msg.send_error(str(e))
    except Exception as e:
        logger.error(f"Error handling message.react: {str(e)}", exc_info=True)
        await msg.send_error('Internal server error')
