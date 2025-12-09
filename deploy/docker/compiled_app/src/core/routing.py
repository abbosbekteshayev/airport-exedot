from django.urls import path
from apps.chat.consumers.chat import ChatConsumer

websocket_urlpatterns = [
    path('ws/chat/<str:room_uuid>/', ChatConsumer.as_asgi()),
]
