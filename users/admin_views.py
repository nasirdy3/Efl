"""
Custom admin analytics dashboard views.
"""
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta

from users.models import User, Notification
from matches.models import Fixture, MatchRecording
from leagues.models import Competition, Division, Season
from chat.models import ChatRoom, ChatMessage, VoiceSession


@staff_member_required
def analytics_dashboard(request):
    """
    Main analytics dashboard with key metrics and charts.
    """
    now = timezone.now()
    last_30_days = now - timedelta(days=30)
    last_7_days = now - timedelta(days=7)
    
    total_users = User.objects.count()
    total_players = User.objects.filter(role='player').count()
    total_fans = User.objects.filter(role='fan').count()
    total_admins = User.objects.filter(is_staff=True).count()
    
    new_users_30d = User.objects.filter(date_joined__gte=last_30_days).count()
    new_users_7d = User.objects.filter(date_joined__gte=last_7_days).count()
    
    approved_players = User.objects.filter(role='player', approval_status='approved').count()
    pending_players = User.objects.filter(role='player', approval_status='pending').count()
    rejected_players = User.objects.filter(role='player', approval_status='rejected').count()
    
    total_matches = Fixture.objects.count()
    completed_matches = Fixture.objects.filter(status='completed').count()
    ongoing_matches = Fixture.objects.filter(status='ongoing').count()
    scheduled_matches = Fixture.objects.filter(status='scheduled').count()
    
    matches_30d = Fixture.objects.filter(created_at__gte=last_30_days).count()
    matches_7d = Fixture.objects.filter(created_at__gte=last_7_days).count()
    
    total_recordings = MatchRecording.objects.count()
    public_highlights = MatchRecording.objects.filter(is_highlight=True, is_public=True).count()
    total_views = MatchRecording.objects.aggregate(Sum('views'))['views__sum'] or 0
    
    active_competitions = Competition.objects.filter(is_active=True).count()
    total_competitions = Competition.objects.count()
    
    active_chat_rooms = ChatRoom.objects.filter(is_active=True).count()
    total_messages = ChatMessage.objects.count()
    messages_30d = ChatMessage.objects.filter(created_at__gte=last_30_days).count()
    
    active_voice_sessions = VoiceSession.objects.filter(is_active=True).count()
    total_voice_sessions = VoiceSession.objects.count()
    
    top_players = User.objects.filter(
        role='player',
        approval_status='approved'
    ).order_by('-wins', '-goals_for')[:10]
    
    recent_matches = Fixture.objects.select_related(
        'home_player', 'away_player', 'competition'
    ).order_by('-created_at')[:10]
    
    recent_users = User.objects.order_by('-date_joined')[:10]
    
    pending_approvals = User.objects.filter(
        role='player',
        approval_status='pending'
    ).order_by('date_joined')[:10]
    
    context = {
        'total_users': total_users,
        'total_players': total_players,
        'total_fans': total_fans,
        'total_admins': total_admins,
        'new_users_30d': new_users_30d,
        'new_users_7d': new_users_7d,
        'approved_players': approved_players,
        'pending_players': pending_players,
        'rejected_players': rejected_players,
        'total_matches': total_matches,
        'completed_matches': completed_matches,
        'ongoing_matches': ongoing_matches,
        'scheduled_matches': scheduled_matches,
        'matches_30d': matches_30d,
        'matches_7d': matches_7d,
        'total_recordings': total_recordings,
        'public_highlights': public_highlights,
        'total_views': total_views,
        'active_competitions': active_competitions,
        'total_competitions': total_competitions,
        'active_chat_rooms': active_chat_rooms,
        'total_messages': total_messages,
        'messages_30d': messages_30d,
        'active_voice_sessions': active_voice_sessions,
        'total_voice_sessions': total_voice_sessions,
        'top_players': top_players,
        'recent_matches': recent_matches,
        'recent_users': recent_users,
        'pending_approvals': pending_approvals,
    }
    
    return render(request, 'admin/analytics_dashboard.html', context)
