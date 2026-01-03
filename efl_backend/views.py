from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from matches.models import Fixture, MatchRecording
from leagues.models import Competition, Division, Standing, Season
from users.models import User
from django.db.models import Q


def home_view(request):
    """
    Home page with live matches, upcoming fixtures, and top players.
    """
    live_matches = Fixture.objects.filter(status='ongoing').select_related(
        'home_player', 'away_player', 'competition'
    )[:6]
    
    upcoming_matches = Fixture.objects.filter(
        status='scheduled',
        scheduled_time__gte=timezone.now()
    ).select_related('home_player', 'away_player', 'competition').order_by('scheduled_time')[:8]
    
    recent_results = Fixture.objects.filter(
        status='completed'
    ).select_related('home_player', 'away_player', 'competition').order_by('-actual_end_time')[:6]
    
    top_players = User.objects.filter(
        role='player',
        approval_status='approved'
    ).order_by('-wins', '-goals_for')[:10]
    
    active_competitions = Competition.objects.filter(
        is_active=True
    ).order_by('-created_at')[:6]
    
    recent_highlights = MatchRecording.objects.filter(
        is_highlight=True,
        is_public=True
    ).select_related('fixture').order_by('-uploaded_at')[:4]
    
    context = {
        'live_matches': live_matches,
        'upcoming_matches': upcoming_matches,
        'recent_results': recent_results,
        'top_players': top_players,
        'active_competitions': active_competitions,
        'recent_highlights': recent_highlights,
    }
    
    return render(request, 'pages/home.html', context)


def live_matches_view(request):
    """
    Page showing all live and upcoming matches.
    """
    live_matches = Fixture.objects.filter(status='ongoing').select_related(
        'home_player', 'away_player', 'competition', 'division'
    )
    
    upcoming_matches = Fixture.objects.filter(
        status='scheduled',
        scheduled_time__gte=timezone.now()
    ).select_related('home_player', 'away_player', 'competition', 'division').order_by('scheduled_time')
    
    context = {
        'live_matches': live_matches,
        'upcoming_matches': upcoming_matches,
    }
    
    return render(request, 'pages/live_matches.html', context)


def standings_view(request, competition_id=None, division_id=None):
    """
    Standings and leaderboard page.
    """
    competitions = Competition.objects.filter(is_active=True)
    
    if competition_id:
        competition = get_object_or_404(Competition, id=competition_id)
        divisions = competition.divisions.all()
    else:
        competition = competitions.first() if competitions.exists() else None
        divisions = competition.divisions.all() if competition else Division.objects.none()
    
    if division_id:
        division = get_object_or_404(Division, id=division_id)
    else:
        division = divisions.first() if divisions.exists() else None
    
    standings = []
    if division:
        standings = Standing.objects.filter(division=division).select_related('player').order_by('position')
    
    context = {
        'competitions': competitions,
        'competition': competition,
        'divisions': divisions,
        'division': division,
        'standings': standings,
    }
    
    return render(request, 'pages/standings.html', context)


def highlights_view(request):
    """
    Highlights gallery page.
    """
    highlights = MatchRecording.objects.filter(
        is_highlight=True,
        is_public=True
    ).select_related('fixture', 'uploaded_by').order_by('-uploaded_at')
    
    competition_filter = request.GET.get('competition')
    if competition_filter:
        highlights = highlights.filter(fixture__competition_id=competition_filter)
    
    competitions = Competition.objects.filter(is_active=True)
    
    context = {
        'highlights': highlights,
        'competitions': competitions,
    }
    
    return render(request, 'pages/highlights.html', context)


def match_detail_view(request, fixture_id):
    """
    Match detail page.
    """
    fixture = get_object_or_404(
        Fixture.objects.select_related(
            'home_player', 'away_player', 'competition', 'division', 'verified_by'
        ),
        id=fixture_id
    )
    
    recordings = fixture.recordings.all()
    goals = fixture.goals.select_related('player').order_by('minute')
    stats = fixture.stats.first() if hasattr(fixture, 'stats') else None
    
    context = {
        'fixture': fixture,
        'recordings': recordings,
        'goals': goals,
        'stats': stats,
    }
    
    return render(request, 'pages/match_detail.html', context)


def player_profile_view(request, player_id):
    """
    Player profile page.
    """
    player = get_object_or_404(
        User.objects.prefetch_related('home_matches', 'away_matches', 'badges'),
        id=player_id
    )
    
    if player.role != 'player':
        player = None
    
    recent_matches = Fixture.objects.filter(
        Q(home_player=player) | Q(away_player=player),
        status='completed'
    ).select_related('home_player', 'away_player', 'competition').order_by('-actual_end_time')[:10]
    
    standings = Standing.objects.filter(player=player).select_related('division')
    
    context = {
        'player': player,
        'recent_matches': recent_matches,
        'standings': standings,
    }
    
    return render(request, 'pages/player_profile.html', context)


def about_view(request):
    """
    About page.
    """
    return render(request, 'pages/about.html')


def sponsors_view(request):
    """
    Sponsors page.
    """
    return render(request, 'pages/sponsors.html')


def partners_view(request):
    """
    Partners page.
    """
    return render(request, 'pages/partners.html')


def contact_view(request):
    """
    Contact page.
    """
    return render(request, 'pages/contact.html')


def competitions_view(request):
    """
    All competitions page.
    """
    competitions = Competition.objects.all().select_related('season', 'created_by').order_by('-created_at')
    
    context = {
        'competitions': competitions,
    }
    
    return render(request, 'pages/competitions.html', context)
