from rest_framework import serializers
from .models import Season, Competition, Division, Standing, Trophy
from users.serializers import UserSerializer


class SeasonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Season
        fields = '__all__'


class DivisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Division
        fields = '__all__'


class CompetitionSerializer(serializers.ModelSerializer):
    divisions = DivisionSerializer(many=True, read_only=True)
    season_name = serializers.CharField(source='season.name', read_only=True)
    
    class Meta:
        model = Competition
        fields = [
            'id', 'name', 'slug', 'competition_type', 'format',
            'season', 'season_name', 'description', 'logo',
            'max_participants', 'registration_open', 'prize_description',
            'start_date', 'end_date', 'is_active', 'divisions',
            'created_at'
        ]


class StandingSerializer(serializers.ModelSerializer):
    player = UserSerializer(read_only=True)
    player_id = serializers.IntegerField(write_only=True, required=False)
    division_name = serializers.CharField(source='division.name', read_only=True)
    goal_difference = serializers.ReadOnlyField()
    
    class Meta:
        model = Standing
        fields = [
            'id', 'division', 'division_name', 'player', 'player_id',
            'played', 'wins', 'draws', 'losses', 'goals_for',
            'goals_against', 'goal_difference', 'points', 'position',
            'form', 'updated_at'
        ]
        read_only_fields = ['id', 'points', 'updated_at']


class LeaderboardSerializer(serializers.ModelSerializer):
    player_username = serializers.CharField(source='player.username', read_only=True)
    player_team = serializers.CharField(source='player.team_name', read_only=True)
    player_avatar = serializers.ImageField(source='player.avatar', read_only=True)
    goal_difference = serializers.ReadOnlyField()
    
    class Meta:
        model = Standing
        fields = [
            'position', 'player_username', 'player_team', 'player_avatar',
            'played', 'wins', 'draws', 'losses', 'goals_for',
            'goals_against', 'goal_difference', 'points', 'form'
        ]


class TrophySerializer(serializers.ModelSerializer):
    player = UserSerializer(read_only=True)
    competition_name = serializers.CharField(source='competition.name', read_only=True)
    season_name = serializers.CharField(source='season.name', read_only=True)
    
    class Meta:
        model = Trophy
        fields = [
            'id', 'player', 'competition', 'competition_name',
            'position', 'season', 'season_name', 'awarded_at'
        ]
