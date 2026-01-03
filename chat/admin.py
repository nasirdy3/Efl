from django.contrib import admin
from .models import ChatRoom, ChatMessage, VoiceSession, ModerationLog


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'room_type', 'fixture', 'is_active', 'created_at', 'expires_at']
    list_filter = ['room_type', 'is_active', 'is_moderated']
    search_fields = ['name', 'fixture__match_id']
    filter_horizontal = ['moderators']


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'message_type', 'content_preview', 'is_deleted', 'created_at']
    list_filter = ['message_type', 'is_deleted', 'created_at']
    search_fields = ['user__username', 'content']
    
    def content_preview(self, obj):
        return obj.content[:50]
    content_preview.short_description = 'Content'


@admin.register(VoiceSession)
class VoiceSessionAdmin(admin.ModelAdmin):
    list_display = ['fixture', 'room_id', 'is_active', 'started_at', 'ended_at']
    list_filter = ['is_active', 'started_at']
    search_fields = ['fixture__match_id', 'room_id']
    filter_horizontal = ['participants']


@admin.register(ModerationLog)
class ModerationLogAdmin(admin.ModelAdmin):
    list_display = ['moderator', 'target_user', 'action_type', 'chat_room', 'created_at']
    list_filter = ['action_type', 'created_at']
    search_fields = ['moderator__username', 'target_user__username', 'reason']
