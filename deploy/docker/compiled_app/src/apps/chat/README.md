# KOGG Chat System

Real-time chat system with hierarchical access control for KOGG border control project.

## 🎯 Features

- **Real-time messaging** via WebSockets (Django Channels)
- **Hierarchical access control** (Operator → CHP Admin → Region Admin → SuperAdmin)
- **Offline notifications** with Celery background tasks
- **File attachments** via MinIO storage
- **Message reactions** and reactions tracking
- **Read/unread status** tracking per user
- **Typing indicators** and presence system
- **Message editing and deletion** with audit log
- **Automatic access management** when users are added/removed from checkpoints

## 📁 Project Structure

```
apps/chat/
├── models/
│   ├── chat.py              # Chat and ChatParticipant models
│   ├── message.py           # Message, MessageAttachment, MessageReaction
│   └── tracking.py          # MessageReadStatus, ChatAccessLog, UserPresence
├── consumers/
│   ├── base.py              # Base WebSocket consumer
│   └── chat.py              # Main chat consumer with event handlers
├── services/
│   ├── chat_service.py      # Chat creation and management
│   ├── access_service.py    # Access control and permissions
│   ├── notification_service.py  # Offline notifications
│   └── file_service.py      # File upload to MinIO
├── serializers/
│   ├── chat.py              # Chat serializers
│   └── message.py           # Message serializers
├── views/
│   ├── chat_views.py        # Chat REST API endpoints
│   └── message_views.py     # Message REST API endpoints
├── management/commands/
│   └── init_chats.py        # Initialize all chats
├── admin.py                 # Django admin configuration
├── signals.py               # Django signals for auto access management
├── tasks.py                 # Celery tasks
├── middleware.py            # JWT WebSocket authentication
├── constants.py             # Chat constants and enums
└── README.md                # This file
```

## 🚀 Setup and Installation

### 1. Install Dependencies

Dependencies are already added to `requirements/base.txt`:
- `channels==4.1.0`
- `channels-redis==4.2.0`
- `daphne==4.1.2`
- `celery==5.4.0`
- `redis==5.0.8`

### 2. Configure Settings

Already configured in `config/settings/base.py`:

```python
INSTALLED_APPS = [
    'daphne',  # Must be first
    ...
    'channels',
    'apps.chat',
]

ASGI_APPLICATION = 'config.asgi.application'

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [os.getenv('REDIS_URL', 'redis://localhost:6379/0')],
        },
    },
}
```

### 3. Run Migrations

```bash
python manage.py makemigrations chat
python manage.py migrate chat
```

### 4. Initialize Chats

```bash
python manage.py init_chats
```

This command will create:
- Country admin chat
- Region admin chats for all cities
- CHP chats for all checkpoints

### 5. Run Services

**Django with Daphne (ASGI):**
```bash
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

**Redis (required for Channels):**
```bash
redis-server
```

**Celery Worker (for offline notifications):**
```bash
celery -A config worker -l info
```

**Celery Beat (for periodic tasks):**
```bash
celery -A config beat -l info
```

## 📡 WebSocket Connection

### Connection URL
```
ws://domain/ws/chat/<room_name>/?token=<jwt_token>
```

### Authentication
JWT token can be passed via:
1. Query parameter: `?token=<jwt_token>`
2. Header: `Authorization: Bearer <jwt_token>`

### Example (JavaScript)
```javascript
const token = 'your-jwt-token';
const roomName = 'chp:123';
const ws = new WebSocket(`ws://localhost:8000/ws/chat/${roomName}/?token=${token}`);

ws.onopen = () => {
    console.log('Connected to chat');
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Message received:', data);
};

// Send message
ws.send(JSON.stringify({
    action: 'send_message',
    content: 'Hello!',
    message_type: 'text'
}));
```

## 🔧 WebSocket Commands & Events (CQRS Pattern)

This API follows the CQRS (Command Query Responsibility Segregation) pattern:
- **Commands** (Client → Server): Imperative actions (e.g., `message.send`)
- **Events** (Server → Client): Past tense notifications (e.g., `message.sent`)

### Commands (Client → Server)

#### Send Message
```json
{
    "type": "message.send",
    "content": "Hello!",
    "message_type": "text",
    "reply_to": "message-uuid"  // optional
}
```

#### Edit Message
```json
{
    "type": "message.edit",
    "message_id": "message-uuid",
    "content": "Updated content"
}
```

#### Delete Message
```json
{
    "type": "message.delete",
    "message_id": "message-uuid"
}
```

#### Typing Indicators
```json
{
    "type": "user.typing_start"
}

{
    "type": "user.typing_stop"
}
```

#### Mark as Read
```json
{
    "type": "message.mark_read",
    "message_ids": ["uuid1", "uuid2"]
}
```

#### Fetch Message History
```json
{
    "type": "message.fetch",
    "limit": 50,
    "offset": 0
}
```

#### React to Message
```json
{
    "type": "message.react",
    "message_id": "message-uuid",
    "reaction_type": "like"
}
```

### Events (Server → Client)

When you send a command, the server will broadcast an event to all participants:

| Command | Resulting Event | Description |
|---------|----------------|-------------|
| `message.send` | `message.sent` | New message was sent |
| `message.edit` | `message.edited` | Message was edited |
| `message.delete` | `message.deleted` | Message was deleted |
| `message.react` | `message.reacted` | Reaction was added |
| `message.mark_read` | `messages.read` | Messages marked as read |
| `message.fetch` | `messages.fetched` | Message history retrieved |
| `user.typing_start` / `user.typing_stop` | `user.typing` | User typing status changed |

#### Example Event Response
```json
{
    "type": "message.sent",
    "id": "message-uuid",
    "chat_id": "chat-uuid",
    "sender": {
        "id": 1,
        "username": "john",
        "full_name": "John Doe"
    },
    "content": "Hello!",
    "message_type": "text",
    "created_at": "2025-11-10T10:30:00Z"
}
```

## 🌐 REST API Endpoints

### Chat Endpoints

**GET /api/v1/chat/chats/** - List all accessible chats
**GET /api/v1/chat/chats/{id}/** - Get chat details
**GET /api/v1/chat/chats/my_chats/** - Get user's active chats
**GET /api/v1/chat/chats/{id}/participants/** - Get chat participants
**POST /api/v1/chat/chats/{id}/mark_all_read/** - Mark all messages as read

### Message Endpoints

**GET /api/v1/chat/messages/** - List messages (filterable by chat)
**POST /api/v1/chat/messages/** - Send a new message
**GET /api/v1/chat/messages/{id}/** - Get specific message
**PATCH /api/v1/chat/messages/{id}/** - Edit message
**DELETE /api/v1/chat/messages/{id}/** - Delete message
**POST /api/v1/chat/messages/{id}/react/** - Add reaction
**DELETE /api/v1/chat/messages/{id}/unreact/** - Remove reaction

### Example: Send Message via REST API

```bash
curl -X POST http://localhost:8000/api/v1/chat/messages/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "chat-uuid",
    "content": "Hello from REST API!",
    "message_type": "text"
  }'
```

## 🔐 Access Control Rules

### Chat Hierarchy

1. **CHP Chat** (`chp:<checkpoint_id>`)
   - Operators: Access only their own CHP chat
   - CHP Admin: Access their own CHP chat + region admin chat
   - Removed automatically when user loses checkpoint access

2. **Region Admin Chat** (`region:<city_id>:admins`)
   - CHP Admins from same region
   - Region Admins
   - Super Admins

3. **Country Admin Chat** (`country:admins`)
   - Super Admins only

### Automatic Access Management

Django signals automatically:
- Add user to chat when added to checkpoint
- Remove user from chat when removed from checkpoint
- Remove user from all chats when deactivated
- Create chat when new checkpoint is created

## 📤 File Upload

Files are uploaded to MinIO and stored as `MessageAttachment`.

**Supported file types:**
- Images: JPEG, PNG, GIF, WebP
- Videos: MP4, MPEG, QuickTime
- Audio: MP3, OGG, WAV
- Documents: PDF, Word, Excel

**Max file size:** 50MB

### Upload via REST API
```python
import requests

url = "http://localhost:8000/api/v1/chat/messages/"
headers = {"Authorization": f"Bearer {token}"}
files = {'attachments': open('file.jpg', 'rb')}
data = {
    'chat_id': 'chat-uuid',
    'content': 'Check this image!',
    'message_type': 'image'
}

response = requests.post(url, headers=headers, data=data, files=files)
```

## 🔔 Offline Notifications

When a user is offline:
1. Message is saved to database
2. `MessageReadStatus` created with `delivered_at=null`
3. Celery task `send_offline_notification` is queued
4. Push notification sent (Firebase/OneSignal - to be configured)
5. When user comes online, pending messages are delivered

### Configure Push Notifications

Edit `apps/chat/services/notification_service.py`:
```python
def send_push_notification(user: User, message: Message):
    # Add your Firebase/OneSignal implementation here
    pass
```

## 📊 Database Models

### Key Models

- **Chat**: Chat rooms
- **ChatParticipant**: User membership in chats
- **Message**: Chat messages
- **MessageAttachment**: File attachments
- **MessageReaction**: Message reactions
- **MessageReadStatus**: Read/delivery tracking
- **ChatAccessLog**: Access audit log
- **UserPresence**: Online/offline status

## 🔧 Celery Tasks

Configure in `config/celery.py`:

```python
from celery import Celery
from celery.schedules import crontab

app = Celery('config')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'cleanup-old-messages': {
        'task': 'apps.chat.tasks.cleanup_old_messages',
        'schedule': crontab(hour=2, minute=0),  # 2 AM daily
    },
    'cleanup-inactive-presence': {
        'task': 'apps.chat.tasks.cleanup_inactive_presence',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
}
```

## 🐛 Troubleshooting

### WebSocket Connection Failed
- Check Redis is running
- Verify REDIS_URL in .env
- Check JWT token is valid
- Verify user has access to chat room

### Messages Not Delivered
- Check Celery worker is running
- Verify Redis connection
- Check user presence status

### Files Not Uploading
- Verify MinIO is running
- Check MinIO credentials in .env
- Verify bucket exists
- Check file size and type restrictions

## 📝 TODO / Future Enhancements

- [ ] Voice messages recording
- [ ] Message forwarding between chats
- [ ] Group mentions (@username)
- [ ] Message search with full-text indexing
- [ ] Chat export (PDF/Excel)
- [ ] Message scheduling
- [ ] Chat analytics dashboard
- [ ] Multi-language support for system messages

## 👥 Team & Support

For questions or issues, contact the KOGG development team.

---

**Generated with Claude Code** 🤖
