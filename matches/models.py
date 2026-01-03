from django.db import models
from django.utils import timezone
from users.models import User
from leagues.models import Competition, Division


class Fixture(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('pending', 'Pending'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('disputed', 'Disputed'),
    ]
    
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name='fixtures')
    division = models.ForeignKey(Division, on_delete=models.CASCADE, related_name='fixtures', null=True, blank=True)
    
    match_id = models.CharField(max_length=50, unique=True)
    
    home_player = models.ForeignKey(User, on_delete=models.CASCADE, related_name='home_matches')
    away_player = models.ForeignKey(User, on_delete=models.CASCADE, related_name='away_matches')
    
    scheduled_time = models.DateTimeField()
    actual_start_time = models.DateTimeField(null=True, blank=True)
    actual_end_time = models.DateTimeField(null=True, blank=True)
    
    home_score = models.IntegerField(null=True, blank=True)
    away_score = models.IntegerField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    round_number = models.IntegerField(default=1)
    matchday = models.IntegerField(default=1)
    
    is_knockout = models.BooleanField(default=False)
    
    verified_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='verified_matches'
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['scheduled_time']
        indexes = [
            models.Index(fields=['status', 'scheduled_time']),
            models.Index(fields=['competition', 'status']),
        ]
    
    def __str__(self):
        return f"{self.home_player.username} vs {self.away_player.username} - {self.match_id}"
    
    @property
    def is_live(self):
        return self.status == 'ongoing'
    
    @property
    def result_text(self):
        if self.home_score is not None and self.away_score is not None:
            return f"{self.home_score} - {self.away_score}"
        return "vs"


class MatchRecording(models.Model):
    QUALITY_CHOICES = [
        ('720p', '720p'),
        ('1080p', '1080p'),
        ('1440p', '1440p'),
    ]
    
    fixture = models.OneToOneField(Fixture, on_delete=models.CASCADE, related_name='recording')
    
    cloudinary_url = models.URLField()
    cloudinary_public_id = models.CharField(max_length=255)
    
    thumbnail_url = models.URLField(blank=True)
    
    duration = models.IntegerField(help_text="Duration in seconds")
    file_size = models.BigIntegerField(help_text="File size in bytes")
    quality = models.CharField(max_length=10, choices=QUALITY_CHOICES, default='720p')
    
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    is_verified = models.BooleanField(default=False)
    is_highlight = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    
    views_count = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"Recording: {self.fixture.match_id}"


class MatchStats(models.Model):
    fixture = models.OneToOneField(Fixture, on_delete=models.CASCADE, related_name='stats')
    
    home_possession = models.IntegerField(null=True, blank=True)
    away_possession = models.IntegerField(null=True, blank=True)
    
    home_shots = models.IntegerField(null=True, blank=True)
    away_shots = models.IntegerField(null=True, blank=True)
    
    home_shots_on_target = models.IntegerField(null=True, blank=True)
    away_shots_on_target = models.IntegerField(null=True, blank=True)
    
    home_corners = models.IntegerField(null=True, blank=True)
    away_corners = models.IntegerField(null=True, blank=True)
    
    home_fouls = models.IntegerField(null=True, blank=True)
    away_fouls = models.IntegerField(null=True, blank=True)
    
    home_yellow_cards = models.IntegerField(default=0)
    away_yellow_cards = models.IntegerField(default=0)
    
    home_red_cards = models.IntegerField(default=0)
    away_red_cards = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Stats: {self.fixture.match_id}"


class Goal(models.Model):
    fixture = models.ForeignKey(Fixture, on_delete=models.CASCADE, related_name='goals')
    player = models.ForeignKey(User, on_delete=models.CASCADE, related_name='goals_scored')
    minute = models.IntegerField()
    
    is_penalty = models.BooleanField(default=False)
    is_own_goal = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['minute']
    
    def __str__(self):
        return f"{self.player.username} - {self.minute}'"


class FairPlayAlert(models.Model):
    """AI-powered fair play detection system"""
    ALERT_TYPES = [
        ('unusual_score', 'Unusual Score'),
        ('suspicious_pattern', 'Suspicious Pattern'),
        ('rapid_goals', 'Rapid Goals'),
        ('stat_anomaly', 'Statistical Anomaly'),
        ('behavior_flag', 'Behavior Flag'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('cleared', 'Cleared'),
        ('confirmed', 'Confirmed Violation'),
    ]
    
    fixture = models.ForeignKey(Fixture, on_delete=models.CASCADE, related_name='fair_play_alerts')
    alert_type = models.CharField(max_length=30, choices=ALERT_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    
    description = models.TextField()
    details = models.JSONField(default=dict)
    
    confidence_score = models.FloatField(help_text="AI confidence score (0-100)")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_alerts'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    moderator_notes = models.TextField(blank=True)
    
    action_taken = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-severity', '-created_at']
        indexes = [
            models.Index(fields=['status', 'severity']),
            models.Index(fields=['fixture', 'status']),
        ]
    
    def __str__(self):
        return f"Fair Play Alert: {self.fixture.match_id} - {self.get_alert_type_display()} ({self.severity})"
    
    @staticmethod
    def analyze_match(fixture):
        """Analyze a completed match for fair play concerns"""
        alerts = []
        
        if fixture.status != 'completed' or fixture.home_score is None:
            return alerts
        
        total_score = fixture.home_score + fixture.away_score
        score_diff = abs(fixture.home_score - fixture.away_score)
        
        if total_score > 15:
            alerts.append({
                'type': 'unusual_score',
                'severity': 'high',
                'description': f'Unusually high total score: {total_score} goals',
                'confidence': 85.0,
                'details': {'total_goals': total_score}
            })
        
        if score_diff > 10:
            alerts.append({
                'type': 'unusual_score',
                'severity': 'medium',
                'description': f'Large score difference: {score_diff} goals',
                'confidence': 70.0,
                'details': {'score_difference': score_diff}
            })
        
        goals = fixture.goals.all().order_by('minute')
        if goals.count() > 3:
            for i in range(len(goals) - 3):
                time_span = goals[i+3].minute - goals[i].minute
                if time_span <= 5:
                    alerts.append({
                        'type': 'rapid_goals',
                        'severity': 'medium',
                        'description': f'4 goals scored in {time_span} minutes',
                        'confidence': 75.0,
                        'details': {'goals_in_span': 4, 'minutes': time_span}
                    })
        
        for alert_data in alerts:
            FairPlayAlert.objects.create(
                fixture=fixture,
                alert_type=alert_data['type'],
                severity=alert_data['severity'],
                description=alert_data['description'],
                confidence_score=alert_data['confidence'],
                details=alert_data.get('details', {})
            )
