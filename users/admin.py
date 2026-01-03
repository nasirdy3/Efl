from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Badge, UserBadge, Notification, Achievement, UserAchievement


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'approval_status', 'level', 'xp', 'fan_score', 'team_name', 'region', 'is_online', 'created_at']
    list_filter = ['role', 'approval_status', 'is_online', 'region', 'verified_identity', 'level']
    search_fields = ['username', 'email', 'team_name', 'phone_number']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('EFL Info', {
            'fields': ('role', 'approval_status', 'avatar', 'bio', 'team_name', 'device', 'region', 'favorite_club')
        }),
        ('Stats', {
            'fields': ('wins', 'draws', 'losses', 'goals_for', 'goals_against')
        }),
        ('Gamification', {
            'fields': ('xp', 'level', 'fan_score', 'engagement_points')
        }),
        ('Fan Activity', {
            'fields': ('comments_count', 'likes_count', 'predictions_count', 'correct_predictions')
        }),
        ('Verification', {
            'fields': ('verified_identity', 'fair_play_score', 'approved_by', 'approved_at')
        }),
        ('Activity', {
            'fields': ('is_online', 'last_active')
        }),
    )
    
    actions = ['approve_players', 'reject_players', 'suspend_players']
    
    def approve_players(self, request, queryset):
        queryset.update(approval_status='approved', approved_by=request.user)
        self.message_user(request, f"{queryset.count()} players approved successfully.")
    approve_players.short_description = "Approve selected players"
    
    def reject_players(self, request, queryset):
        queryset.update(approval_status='rejected')
        self.message_user(request, f"{queryset.count()} players rejected.")
    reject_players.short_description = "Reject selected players"
    
    def suspend_players(self, request, queryset):
        queryset.update(approval_status='suspended')
        self.message_user(request, f"{queryset.count()} players suspended.")
    suspend_players.short_description = "Suspend selected players"


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ['name', 'badge_type', 'created_at']
    list_filter = ['badge_type']
    search_fields = ['name', 'description']


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ['user', 'badge', 'earned_at']
    list_filter = ['badge', 'earned_at']
    search_fields = ['user__username', 'badge__name']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__username', 'title', 'message']


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'requirement_value', 'xp_reward', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'description']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'progress', 'is_completed', 'completed_at']
    list_filter = ['is_completed', 'achievement__category', 'completed_at']
    search_fields = ['user__username', 'achievement__name']
