from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ChatRoomViewSet, ChatMessageViewSet, VoiceSessionViewSet
)

router = DefaultRouter()
router.register(r'rooms', ChatRoomViewSet, basename='chatroom')
router.register(r'messages', ChatMessageViewSet, basename='chatmessage')
router.register(r'voice', VoiceSessionViewSet, basename='voicesession')

urlpatterns = [
    path('', include(router.urls)),
]
