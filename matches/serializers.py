from rest_framework import serializers
from .models import Fixture, MatchRecording, MatchStats, Goal
from users.serializers import UserSerializer


class GoalSerializer(serializers.ModelSerializer):
    player = UserSerializer(read_only=True)
    player_username = serializers.CharField(source='player.username', read_only=True)
    
    class Meta:
        model = Goal
        fields = [
            'id', 'fixture', 'player', 'player_username',
            'minute', 'is_penalty', 'is_own_goal', 'created_at'
        ]


class MatchStatsSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatchStats
        fields = '__all__'


class MatchRecordingSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.CharField(source='uploaded_by.username', read_only=True)
    
    class Meta:
        model = MatchRecording
        fields = [
            'id', 'fixture', 'cloudinary_url', 'cloudinary_public_id',
            'thumbnail_url', 'duration', 'file_size', 'quality',
            'uploaded_by', 'uploaded_by_username', 'uploaded_at',
            'is_verified', 'is_highlight', 'is_public', 'views_count'
        ]
        read_only_fields = ['uploaded_at', 'views_count']


class FixtureSerializer(serializers.ModelSerializer):
    home_player = UserSerializer(read_only=True)
    away_player = UserSerializer(read_only=True)
    competition_name = serializers.CharField(source='competition.name', read_only=True)
    recording = MatchRecordingSerializer(read_only=True)
    stats = MatchStatsSerializer(read_only=True)
    goals = GoalSerializer(many=True, read_only=True)
    result_text = serializers.ReadOnlyField()
    is_live = serializers.ReadOnlyField()
    
    class Meta:
        model = Fixture
        fields = [
            'id', 'match_id', 'competition', 'competition_name',
            'division', 'home_player', 'away_player', 'scheduled_time',
            'actual_start_time', 'actual_end_time', 'home_score',
            'away_score', 'status', 'round_number', 'matchday',
            'is_knockout', 'result_text', 'is_live', 'recording',
            'stats', 'goals', 'verified_by', 'verified_at', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['match_id', 'created_at', 'updated_at']


class FixtureListSerializer(serializers.ModelSerializer):
    home_player_username = serializers.CharField(source='home_player.username', read_only=True)
    home_player_team = serializers.CharField(source='home_player.team_name', read_only=True)
    away_player_username = serializers.CharField(source='away_player.username', read_only=True)
    away_player_team = serializers.CharField(source='away_player.team_name', read_only=True)
    competition_name = serializers.CharField(source='competition.name', read_only=True)
    result_text = serializers.ReadOnlyField()
    is_live = serializers.ReadOnlyField()
    
    class Meta:
        model = Fixture
        fields = [
            'id', 'match_id', 'competition_name', 'home_player_username',
            'home_player_team', 'away_player_username', 'away_player_team',
            'scheduled_time', 'home_score', 'away_score', 'status',
            'result_text', 'is_live', 'matchday'
        ]


class HighlightSerializer(serializers.ModelSerializer):
    fixture = FixtureListSerializer(read_only=True)
    
    class Meta:
        model = MatchRecording
        fields = [
            'id', 'fixture', 'cloudinary_url', 'thumbnail_url',
            'duration', 'quality', 'views_count', 'uploaded_at'
        ]
