from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    USER_ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('moderator', 'Moderator'),
        ('player', 'Player'),
        ('fan', 'Fan'),
    ]
    
    APPROVAL_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('suspended', 'Suspended'),
    ]
    
    role = models.CharField(max_length=10, choices=USER_ROLE_CHOICES, default='fan')
    approval_status = models.CharField(
        max_length=10, 
        choices=APPROVAL_STATUS_CHOICES, 
        default='pending'
    )
    
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    team_name = models.CharField(max_length=100, blank=True)
    device = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=100, blank=True)
    favorite_club = models.CharField(max_length=100, blank=True)
    
    phone_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    
    wins = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    goals_for = models.IntegerField(default=0)
    goals_against = models.IntegerField(default=0)
    
    verified_identity = models.BooleanField(default=False)
    fair_play_score = models.IntegerField(default=100)
    
    is_online = models.BooleanField(default=False)
    last_active = models.DateTimeField(default=timezone.now)
    
    # Gamification & Leveling System
    engagement_points = models.IntegerField(default=0)
    xp = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    
    # Fan Activity Tracking
    fan_score = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    likes_count = models.IntegerField(default=0)
    predictions_count = models.IntegerField(default=0)
    correct_predictions = models.IntegerField(default=0)
    
    approved_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_users'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['role', 'approval_status']),
            models.Index(fields=['is_online']),
        ]
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def games_played(self):
        return self.wins + self.draws + self.losses
    
    @property
    def goal_difference(self):
        return self.goals_for - self.goals_against
    
    @property
    def points(self):
        return (self.wins * 3) + self.draws
    
    def can_play(self):
        return self.role == 'player' and self.approval_status == 'approved'
    
    def can_moderate(self):
        return self.role in ['admin', 'moderator'] or self.is_staff
    
    def calculate_level(self):
        """Calculate level based on XP (100 XP per level)"""
        return 1 + (self.xp // 100)
    
    def add_xp(self, amount):
        """Add XP and update level"""
        self.xp += amount
        new_level = self.calculate_level()
        if new_level > self.level:
            self.level = new_level
        self.save()
    
    @property
    def prediction_accuracy(self):
        """Calculate prediction accuracy percentage"""
        if self.predictions_count == 0:
            return 0
        return round((self.correct_predictions / self.predictions_count) * 100, 2)


class Badge(models.Model):
    BADGE_TYPES = [
        ('achievement', 'Achievement'),
        ('rank', 'Rank'),
        ('engagement', 'Engagement'),
        ('special', 'Special'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    badge_type = models.CharField(max_length=20, choices=BADGE_TYPES)
    icon = models.ImageField(upload_to='badges/')
    requirement_description = models.TextField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class UserBadge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'badge')
        ordering = ['-earned_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.badge.name}"


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('approval', 'Approval'),
        ('fixture', 'Fixture'),
        ('invitation', 'Invitation'),
        ('chat', 'Chat'),
        ('highlight', 'Highlight'),
        ('system', 'System'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.URLField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"


class Achievement(models.Model):
    """In-app achievements for gamification"""
    ACHIEVEMENT_CATEGORIES = [
        ('wins', 'Wins'),
        ('goals', 'Goals'),
        ('participation', 'Participation'),
        ('social', 'Social'),
        ('predictions', 'Predictions'),
        ('special', 'Special'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=ACHIEVEMENT_CATEGORIES)
    icon = models.ImageField(upload_to='achievements/', null=True, blank=True)
    
    requirement_value = models.IntegerField()
    xp_reward = models.IntegerField(default=50)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    """Track user achievements"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    progress = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ('user', 'achievement')
        ordering = ['-completed_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"
    
    def check_completion(self):
        """Check if achievement requirement is met"""
        if not self.is_completed and self.progress >= self.achievement.requirement_value:
            self.is_completed = True
            self.completed_at = timezone.now()
            self.user.add_xp(self.achievement.xp_reward)
            self.save()
