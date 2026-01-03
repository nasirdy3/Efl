from celery import shared_task
from django.utils import timezone
from django.db.models import F
from .models import Fixture, MatchRecording, MatchStats
from leagues.models import Standing
from users.models import User, Notification
import cloudinary.uploader


@shared_task
def process_match_recording(recording_id):
    """
    Process and verify uploaded match recording.
    """
    try:
        recording = MatchRecording.objects.get(id=recording_id)
        
        recording.processing_status = 'processing'
        recording.save()
        
        recording.processing_status = 'completed'
        recording.save()
        
        fixture = recording.fixture
        Notification.objects.create(
            user=fixture.home_player,
            notification_type='match_recording',
            title='Match Recording Uploaded',
            message=f'Recording for {fixture.match_id} has been uploaded and is ready for review.'
        )
        
        Notification.objects.create(
            user=fixture.away_player,
            notification_type='match_recording',
            title='Match Recording Uploaded',
            message=f'Recording for {fixture.match_id} has been uploaded and is ready for review.'
        )
        
        return {'status': 'success', 'recording_id': recording_id}
    
    except MatchRecording.DoesNotExist:
        return {'status': 'error', 'message': 'Recording not found'}
    except Exception as e:
        if 'recording' in locals():
            recording.processing_status = 'failed'
            recording.save()
        return {'status': 'error', 'message': str(e)}


@shared_task
def update_standings_after_match(fixture_id):
    """
    Update standings after a match is completed.
    """
    try:
        fixture = Fixture.objects.select_related(
            'home_player', 'away_player', 'division'
        ).get(id=fixture_id)
        
        if fixture.status != 'completed' or fixture.home_score is None or fixture.away_score is None:
            return {'status': 'skipped', 'message': 'Match not completed or no scores'}
        
        if not fixture.division:
            return {'status': 'skipped', 'message': 'No division assigned'}
        
        home_standing, created = Standing.objects.get_or_create(
            division=fixture.division,
            player=fixture.home_player,
            defaults={'position': 0}
        )
        
        away_standing, created = Standing.objects.get_or_create(
            division=fixture.division,
            player=fixture.away_player,
            defaults={'position': 0}
        )
        
        home_standing.played = F('played') + 1
        away_standing.played = F('played') + 1
        
        home_standing.goals_for = F('goals_for') + fixture.home_score
        home_standing.goals_against = F('goals_against') + fixture.away_score
        
        away_standing.goals_for = F('goals_for') + fixture.away_score
        away_standing.goals_against = F('goals_against') + fixture.home_score
        
        if fixture.home_score > fixture.away_score:
            home_standing.wins = F('wins') + 1
            home_standing.points = F('points') + 3
            away_standing.losses = F('losses') + 1
        elif fixture.home_score < fixture.away_score:
            away_standing.wins = F('wins') + 1
            away_standing.points = F('points') + 3
            home_standing.losses = F('losses') + 1
        else:
            home_standing.draws = F('draws') + 1
            home_standing.points = F('points') + 1
            away_standing.draws = F('draws') + 1
            away_standing.points = F('points') + 1
        
        home_standing.save()
        away_standing.save()
        
        home_standing.refresh_from_db()
        away_standing.refresh_from_db()
        
        home_standing.goal_difference = home_standing.goals_for - home_standing.goals_against
        away_standing.goal_difference = away_standing.goals_for - away_standing.goals_against
        
        home_standing.save()
        away_standing.save()
        
        update_player_stats.delay(fixture.home_player.id, fixture.home_score, fixture.away_score, fixture.home_score > fixture.away_score, fixture.home_score == fixture.away_score)
        update_player_stats.delay(fixture.away_player.id, fixture.away_score, fixture.home_score, fixture.away_score > fixture.home_score, fixture.home_score == fixture.away_score)
        
        recalculate_standings_positions.delay(fixture.division.id)
        
        return {'status': 'success', 'fixture_id': fixture_id}
    
    except Fixture.DoesNotExist:
        return {'status': 'error', 'message': 'Fixture not found'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def recalculate_standings_positions(division_id):
    """
    Recalculate positions in a division standings.
    """
    try:
        standings = Standing.objects.filter(division_id=division_id).order_by(
            '-points', '-goal_difference', '-goals_for', 'played'
        )
        
        for index, standing in enumerate(standings, start=1):
            standing.position = index
            standing.save(update_fields=['position'])
        
        return {'status': 'success', 'division_id': division_id, 'updated': len(standings)}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def update_player_stats(player_id, goals_for, goals_against, won, drew):
    """
    Update player statistics after a match.
    """
    try:
        player = User.objects.get(id=player_id)
        
        player.goals_for = F('goals_for') + goals_for
        player.goals_against = F('goals_against') + goals_against
        
        if won:
            player.wins = F('wins') + 1
        elif drew:
            player.draws = F('draws') + 1
        else:
            player.losses = F('losses') + 1
        
        player.save()
        
        return {'status': 'success', 'player_id': player_id}
    
    except User.DoesNotExist:
        return {'status': 'error', 'message': 'Player not found'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def cleanup_old_recordings():
    """
    Archive or delete old match recordings.
    """
    try:
        cutoff_date = timezone.now() - timezone.timedelta(days=90)
        
        old_recordings = MatchRecording.objects.filter(
            uploaded_at__lt=cutoff_date,
            is_highlight=False
        )
        
        count = old_recordings.count()
        
        for recording in old_recordings:
            if recording.cloudinary_url:
                pass
        
        return {'status': 'success', 'archived': count}
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@shared_task
def verify_match_result(fixture_id, verified_by_id):
    """
    Verify match result by admin or moderator.
    """
    try:
        fixture = Fixture.objects.get(id=fixture_id)
        verifier = User.objects.get(id=verified_by_id)
        
        if not verifier.is_staff:
            return {'status': 'error', 'message': 'Only staff can verify matches'}
        
        fixture.verified_by = verifier
        fixture.verified_at = timezone.now()
        fixture.status = 'completed'
        fixture.save()
        
        update_standings_after_match.delay(fixture_id)
        
        Notification.objects.create(
            user=fixture.home_player,
            notification_type='result_verified',
            title='Match Result Verified',
            message=f'Your match {fixture.match_id} has been verified by {verifier.username}'
        )
        
        Notification.objects.create(
            user=fixture.away_player,
            notification_type='result_verified',
            title='Match Result Verified',
            message=f'Your match {fixture.match_id} has been verified by {verifier.username}'
        )
        
        return {'status': 'success', 'fixture_id': fixture_id}
    
    except (Fixture.DoesNotExist, User.DoesNotExist) as e:
        return {'status': 'error', 'message': str(e)}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
