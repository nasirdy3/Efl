from django.contrib import admin
from .models import Fixture, MatchRecording, MatchStats, Goal, FairPlayAlert


@admin.register(Fixture)
class FixtureAdmin(admin.ModelAdmin):
    list_display = ['match_id', 'home_player', 'away_player', 'result_text', 'status', 'scheduled_time', 'competition']
    list_filter = ['status', 'competition', 'is_knockout', 'scheduled_time']
    search_fields = ['match_id', 'home_player__username', 'away_player__username']
    readonly_fields = ['match_id', 'created_at', 'updated_at']
    
    actions = ['mark_as_completed', 'mark_as_cancelled']
    
    def mark_as_completed(self, request, queryset):
        queryset.update(status='completed', verified_by=request.user)
        self.message_user(request, f"{queryset.count()} matches marked as completed.")
    mark_as_completed.short_description = "Mark selected matches as completed"
    
    def mark_as_cancelled(self, request, queryset):
        queryset.update(status='cancelled')
        self.message_user(request, f"{queryset.count()} matches cancelled.")
    mark_as_cancelled.short_description = "Cancel selected matches"


@admin.register(MatchRecording)
class MatchRecordingAdmin(admin.ModelAdmin):
    list_display = ['fixture', 'uploaded_by', 'quality', 'is_verified', 'is_highlight', 'views_count', 'uploaded_at']
    list_filter = ['quality', 'is_verified', 'is_highlight', 'uploaded_at']
    search_fields = ['fixture__match_id', 'uploaded_by__username']
    readonly_fields = ['cloudinary_public_id', 'uploaded_at', 'views_count']
    
    actions = ['mark_as_verified', 'mark_as_highlight']
    
    def mark_as_verified(self, request, queryset):
        queryset.update(is_verified=True)
        self.message_user(request, f"{queryset.count()} recordings verified.")
    mark_as_verified.short_description = "Verify selected recordings"
    
    def mark_as_highlight(self, request, queryset):
        queryset.update(is_highlight=True)
        self.message_user(request, f"{queryset.count()} recordings marked as highlights.")
    mark_as_highlight.short_description = "Mark as highlights"


@admin.register(MatchStats)
class MatchStatsAdmin(admin.ModelAdmin):
    list_display = ['fixture', 'home_possession', 'away_possession', 'home_shots', 'away_shots']
    search_fields = ['fixture__match_id']


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ['fixture', 'player', 'minute', 'is_penalty', 'is_own_goal']
    list_filter = ['is_penalty', 'is_own_goal']
    search_fields = ['fixture__match_id', 'player__username']


@admin.register(FairPlayAlert)
class FairPlayAlertAdmin(admin.ModelAdmin):
    list_display = ['fixture', 'alert_type', 'severity', 'status', 'confidence_score', 'reviewed_by', 'created_at']
    list_filter = ['alert_type', 'severity', 'status', 'created_at']
    search_fields = ['fixture__match_id', 'description']
    readonly_fields = ['created_at', 'confidence_score', 'details']
    
    actions = ['mark_as_reviewed', 'clear_alerts', 'confirm_violations']
    
    def mark_as_reviewed(self, request, queryset):
        queryset.update(status='reviewed', reviewed_by=request.user)
        self.message_user(request, f"{queryset.count()} alerts marked as reviewed.")
    mark_as_reviewed.short_description = "Mark as reviewed"
    
    def clear_alerts(self, request, queryset):
        queryset.update(status='cleared', reviewed_by=request.user)
        self.message_user(request, f"{queryset.count()} alerts cleared.")
    clear_alerts.short_description = "Clear selected alerts"
    
    def confirm_violations(self, request, queryset):
        queryset.update(status='confirmed', reviewed_by=request.user)
        self.message_user(request, f"{queryset.count()} violations confirmed.")
    confirm_violations.short_description = "Confirm violations"
