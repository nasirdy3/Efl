from celery import shared_task
from django.utils import timezone
from .models import ChatRoom, ChatMessage, VoiceSession


@shared_task
def cleanup_expired_chat_rooms():
    """
    Delete expired chat rooms and their messages.
    """
    try:
        now = timezone.now()
        
        expired_rooms = ChatRoom.objects.filter(
            expires_at__lt=now,
            is_active=True
        )
        
        count = 0
        for room in expired_rooms:
            room.is_active = False
            room.save()
            count += 1
        
        return {'status': 'success', 'deactivated': count}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def delete_old_chat_messages():
    """
    Permanently delete chat messages from completed matches.
    """
    try:
        cutoff_date = timezone.now() - timezone.timedelta(hours=24)
        
        rooms_to_clean = ChatRoom.objects.filter(
            expires_at__lt=cutoff_date,
            is_active=False
        )
        
        total_deleted = 0
        for room in rooms_to_clean:
            deleted_count = ChatMessage.objects.filter(room=room).delete()[0]
            total_deleted += deleted_count
            room.delete()
        
        return {'status': 'success', 'deleted_messages': total_deleted, 'deleted_rooms': len(rooms_to_clean)}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def close_inactive_voice_sessions():
    """
    Close voice sessions that have been inactive for too long.
    """
    try:
        cutoff_time = timezone.now() - timezone.timedelta(hours=6)
        
        inactive_sessions = VoiceSession.objects.filter(
            is_active=True,
            started_at__lt=cutoff_time,
            ended_at__isnull=True
        )
        
        count = 0
        for session in inactive_sessions:
            session.is_active = False
            session.ended_at = timezone.now()
            session.save()
            count += 1
        
        return {'status': 'success', 'closed_sessions': count}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def create_fixture_chat_rooms(fixture_id):
    """
    Automatically create chat rooms for a new fixture.
    """
    try:
        from matches.models import Fixture
        
        fixture = Fixture.objects.get(id=fixture_id)
        
        match_time = fixture.scheduled_time
        
        pre_match_expiry = match_time
        live_match_expiry = match_time + timezone.timedelta(hours=2)
        post_match_expiry = match_time + timezone.timedelta(hours=6)
        
        ChatRoom.objects.get_or_create(
            fixture=fixture,
            room_type='pre_match',
            defaults={
                'name': f'Pre-Match: {fixture.match_id}',
                'expires_at': pre_match_expiry,
                'is_active': True
            }
        )
        
        ChatRoom.objects.get_or_create(
            fixture=fixture,
            room_type='live_match',
            defaults={
                'name': f'Live: {fixture.match_id}',
                'expires_at': live_match_expiry,
                'is_active': False
            }
        )
        
        ChatRoom.objects.get_or_create(
            fixture=fixture,
            room_type='post_match',
            defaults={
                'name': f'Post-Match: {fixture.match_id}',
                'expires_at': post_match_expiry,
                'is_active': False
            }
        )
        
        return {'status': 'success', 'fixture_id': fixture_id}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
