from django.contrib import admin
from .models import (
    Season, Competition, Division, Standing, Trophy,
    FanPoll, PollOption, PollVote, MVPVote, MatchPrediction, SeasonArchive
)


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_date', 'end_date', 'is_active', 'created_at']
    list_filter = ['is_active', 'start_date']
    search_fields = ['name']


@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    list_display = ['name', 'competition_type', 'format', 'season', 'is_active', 'registration_open', 'player_application_portal_open', 'current_participants_count', 'max_participants', 'created_at']
    list_filter = ['competition_type', 'format', 'is_active', 'registration_open', 'player_application_portal_open', 'season']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    actions = ['open_player_portal', 'close_player_portal']
    
    def open_player_portal(self, request, queryset):
        queryset.update(player_application_portal_open=True)
        self.message_user(request, "Player application portal opened for selected competitions.")
    open_player_portal.short_description = "Open Player Application Portal"
    
    def close_player_portal(self, request, queryset):
        queryset.update(player_application_portal_open=False)
        self.message_user(request, "Player application portal closed for selected competitions.")
    close_player_portal.short_description = "Close Player Application Portal"


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ['name', 'competition', 'level']
    list_filter = ['competition', 'level']
    search_fields = ['name']


@admin.register(Standing)
class StandingAdmin(admin.ModelAdmin):
    list_display = ['player', 'division', 'position', 'played', 'wins', 'draws', 'losses', 'goal_difference', 'points']
    list_filter = ['division']
    search_fields = ['player__username']
    readonly_fields = ['goal_difference']
    
    def goal_difference(self, obj):
        return obj.goal_difference


@admin.register(Trophy)
class TrophyAdmin(admin.ModelAdmin):
    list_display = ['player', 'competition', 'position', 'season', 'awarded_at']
    list_filter = ['competition', 'season', 'position']
    search_fields = ['player__username']


# Fan Zone Admin

@admin.register(FanPoll)
class FanPollAdmin(admin.ModelAdmin):
    list_display = ['title', 'competition', 'created_by', 'created_at', 'expires_at', 'is_active']
    list_filter = ['is_active', 'competition', 'created_at']
    search_fields = ['title', 'description']


@admin.register(PollOption)
class PollOptionAdmin(admin.ModelAdmin):
    list_display = ['poll', 'option_text', 'votes_count']
    list_filter = ['poll']
    search_fields = ['option_text']


@admin.register(PollVote)
class PollVoteAdmin(admin.ModelAdmin):
    list_display = ['poll', 'user', 'option', 'voted_at']
    list_filter = ['poll', 'voted_at']
    search_fields = ['user__username']


@admin.register(MVPVote)
class MVPVoteAdmin(admin.ModelAdmin):
    list_display = ['fixture', 'voter', 'voted_player', 'voted_at']
    list_filter = ['voted_at']
    search_fields = ['voter__username', 'voted_player__username']


@admin.register(MatchPrediction)
class MatchPredictionAdmin(admin.ModelAdmin):
    list_display = ['fixture', 'user', 'prediction', 'predicted_home_score', 'predicted_away_score', 'is_correct', 'points_earned', 'created_at']
    list_filter = ['prediction', 'is_correct', 'created_at']
    search_fields = ['user__username']


@admin.register(SeasonArchive)
class SeasonArchiveAdmin(admin.ModelAdmin):
    list_display = ['season', 'champion_player', 'total_matches', 'total_goals', 'top_scorer', 'archived_at']
    list_filter = ['archived_at']
    search_fields = ['season__name', 'champion_player__username']
