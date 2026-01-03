from rest_framework import serializers
from .models import ChatRoom, ChatMessage, VoiceSession, ModerationLog
from users.serializers import UserSerializer


class ChatRoomSerializer(serializers.ModelSerializer):
    fixture_details = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatRoom
        fields = [
            'id', 'name', 'room_type', 'fixture', 'fixture_details',
            'is_active', 'is_moderated', 'created_at', 'expires_at'
        ]
    
    def get_fixture_details(self, obj):
        if obj.fixture:
            from matches.serializers import FixtureListSerializer
            return FixtureListSerializer(obj.fixture).data
        return None


class ChatMessageSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_role = serializers.CharField(source='user.role', read_only=True)
    
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'room', 'user', 'user_username', 'user_role',
            'message_type', 'content', 'is_deleted', 'created_at'
        ]
        read_only_fields = ['created_at']


class VoiceSessionSerializer(serializers.ModelSerializer):
    participants = UserSerializer(many=True, read_only=True)
    fixture_details = serializers.SerializerMethodField()
    
    class Meta:
        model = VoiceSession
        fields = [
            'id', 'fixture', 'fixture_details', 'room_id',
            'participants', 'started_at', 'ended_at', 'is_active'
        ]
    
    def get_fixture_details(self, obj):
        if obj.fixture:
            from matches.serializers import FixtureListSerializer
            return FixtureListSerializer(obj.fixture).data
        return None


class ModerationLogSerializer(serializers.ModelSerializer):
    moderator = UserSerializer(read_only=True)
    target_user = UserSerializer(read_only=True)
    
    class Meta:
        model = ModerationLog
        fields = '__all__'
