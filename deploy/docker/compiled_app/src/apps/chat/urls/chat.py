from django.urls import path, include
from rest_framework_nested import routers
from apps.chat.views import ChatViewSet, ChatMessageViewSet

app_name = 'chat'

# Main router for chats
router = routers.DefaultRouter()
router.register('', ChatViewSet, basename='chat')

# Nested router for messages
chats_router = routers.NestedDefaultRouter(router, '', lookup='chat')
chats_router.register('messages', ChatMessageViewSet, basename='chat-messages')

urlpatterns = [
    path('', include(router.urls)),
    path('', include(chats_router.urls)),
]
