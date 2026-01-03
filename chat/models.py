from django.db import models
from django.utils import timezone
from users.models import User
from matches.models import Fixture


class ChatRoom(models.Model):
    ROOM_TYPES = [
        ('pre_match', 'Pre-Match'),
        ('live_match', 'Live Match'),
        ('post_match', 'Post-Match'),
        ('general', 'General'),
    ]
    
    name = models.CharField(max_length=200)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES)
    
    fixture = models.ForeignKey(
        Fixture, 
        on_delete=models.CASCADE, 
        related_name='chat_rooms',
        null=True,
        blank=True
    )
    
    is_active = models.BooleanField(default=True)
    is_moderated = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    moderators = models.ManyToManyField(User, related_name='moderated_rooms', blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_room_type_display()})"
    
    @property
    def is_expired(self):
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False


class ChatMessage(models.Model):
    MESSAGE_TYPES = [
        ('text', 'Text'),
        ('emoji', 'Emoji'),
        ('reaction', 'Reaction'),
    ]
    
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES, default='text')
    content = models.TextField()
    
    is_deleted = models.BooleanField(default=False)
    deleted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deleted_messages'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['room', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username}: {self.content[:50]}"


class VoiceSession(models.Model):
    fixture = models.OneToOneField(Fixture, on_delete=models.CASCADE, related_name='voice_session')
    
    room_id = models.CharField(max_length=100, unique=True)
    
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    
    participants = models.ManyToManyField(User, related_name='voice_sessions', blank=True)
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"Voice: {self.fixture.match_id}"


class ModerationLog(models.Model):
    ACTION_TYPES = [
        ('delete_message', 'Delete Message'),
        ('mute_user', 'Mute User'),
        ('ban_user', 'Ban User'),
        ('warn_user', 'Warn User'),
    ]
    
    moderator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='moderation_actions')
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='moderation_received')
    
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    reason = models.TextField()
    
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, null=True, blank=True)
    message = models.ForeignKey(ChatMessage, on_delete=models.SET_NULL, null=True, blank=True)
    
    duration_minutes = models.IntegerField(null=True, blank=True, help_text="For temporary actions")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.moderator.username} - {self.get_action_type_display()} - {self.target_user.username}"
