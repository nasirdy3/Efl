from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<room_id>\d+)/$', consumers.ChatConsumer.as_asgi()),
    re_path(r'ws/match/(?P<fixture_id>\d+)/$', consumers.MatchLiveConsumer.as_asgi()),
    re_path(r'ws/voice/(?P<session_id>\d+)/$', consumers.VoiceConsumer.as_asgi()),
]
