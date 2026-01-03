from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import ChatRoom, ChatMessage, VoiceSession, ModerationLog
from .serializers import (
    ChatRoomSerializer, ChatMessageSerializer, VoiceSessionSerializer,
    ModerationLogSerializer
)


class ChatRoomViewSet(viewsets.ModelViewSet):
    queryset = ChatRoom.objects.all()
    serializer_class = ChatRoomSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('fixture')
        
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        room_type = self.request.query_params.get('type')
        if room_type:
            queryset = queryset.filter(room_type=room_type)
        
        fixture = self.request.query_params.get('fixture')
        if fixture:
            queryset = queryset.filter(fixture_id=fixture)
        
        return queryset.order_by('-created_at')


class ChatMessageViewSet(viewsets.ModelViewSet):
    queryset = ChatMessage.objects.all()
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('user', 'room')
        
        room = self.request.query_params.get('room')
        if room:
            queryset = queryset.filter(room_id=room)
        
        return queryset.filter(is_deleted=False).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def delete_message(self, request, pk=None):
        message = self.get_object()
        
        if message.user != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You can only delete your own messages'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        message.is_deleted = True
        message.deleted_by = request.user
        message.save()
        
        return Response({'message': 'Message deleted'})


class VoiceSessionViewSet(viewsets.ModelViewSet):
    queryset = VoiceSession.objects.all()
    serializer_class = VoiceSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('fixture')
        
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        fixture = self.request.query_params.get('fixture')
        if fixture:
            queryset = queryset.filter(fixture_id=fixture)
        
        return queryset.order_by('-started_at')
    
    @action(detail=True, methods=['post'])
    def join(self, request, pk=None):
        session = self.get_object()
        
        if not session.is_active:
            return Response(
                {'error': 'This voice session is no longer active'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        session.participants.add(request.user)
        return Response({'message': 'Joined voice session'})
    
    @action(detail=True, methods=['post'])
    def leave(self, request, pk=None):
        session = self.get_object()
        session.participants.remove(request.user)
        return Response({'message': 'Left voice session'})
    
    @action(detail=True, methods=['post'])
    def end_session(self, request, pk=None):
        session = self.get_object()
        
        if not request.user.is_staff:
            return Response(
                {'error': 'Only staff can end voice sessions'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        session.is_active = False
        session.ended_at = timezone.now()
        session.save()
        
        return Response({'message': 'Voice session ended'})
