from django.db import models
from django.utils import timezone
from users.models import User


class Season(models.Model):
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_date']
    
    def __str__(self):
        return self.name


class Competition(models.Model):
    COMPETITION_TYPES = [
        ('league', 'League'),
        ('cup', 'Cup'),
        ('tournament', 'Tournament'),
        ('super_cup', 'Super Cup'),
    ]
    
    FORMAT_CHOICES = [
        ('round_robin', 'Round Robin'),
        ('knockout', 'Knockout'),
        ('group_knockout', 'Group Stage + Knockout'),
    ]
    
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    competition_type = models.CharField(max_length=20, choices=COMPETITION_TYPES)
    format = models.CharField(max_length=20, choices=FORMAT_CHOICES, default='round_robin')
    
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name='competitions')
    
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='competition_logos/', null=True, blank=True)
    
    max_participants = models.IntegerField(default=20)
    registration_open = models.BooleanField(default=True)
    player_application_portal_open = models.BooleanField(default=False)
    current_participants_count = models.IntegerField(default=0)
    
    prize_description = models.TextField(blank=True)
    
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.season.name})"


class Division(models.Model):
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name='divisions')
    name = models.CharField(max_length=100)
    level = models.IntegerField(default=1)
    
    class Meta:
        ordering = ['competition', 'level']
        unique_together = ('competition', 'name')
    
    def __str__(self):
        return f"{self.competition.name} - {self.name}"


class Standing(models.Model):
    division = models.ForeignKey(Division, on_delete=models.CASCADE, related_name='standings')
    player = models.ForeignKey(User, on_delete=models.CASCADE, related_name='standings')
    
    played = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    goals_for = models.IntegerField(default=0)
    goals_against = models.IntegerField(default=0)
    points = models.IntegerField(default=0)
    
    position = models.IntegerField(default=0)
    
    form = models.CharField(max_length=10, blank=True)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['division', '-points', '-goals_for']
        unique_together = ('division', 'player')
    
    def __str__(self):
        return f"{self.player.username} - {self.division.name}"
    
    @property
    def goal_difference(self):
        return self.goals_for - self.goals_against
    
    def update_stats(self):
        self.points = (self.wins * 3) + self.draws
        self.save()


class Trophy(models.Model):
    player = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trophies')
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE)
    position = models.IntegerField()
    season = models.ForeignKey(Season, on_delete=models.CASCADE)
    
    awarded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-awarded_at']
    
    def __str__(self):
        return f"{self.player.username} - {self.competition.name} (Position {self.position})"


# Fan Zone Models

class FanPoll(models.Model):
    """Polls for fans to vote on various topics"""
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name='polls', null=True, blank=True)
    
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_polls')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class PollOption(models.Model):
    """Options for fan polls"""
    poll = models.ForeignKey(FanPoll, on_delete=models.CASCADE, related_name='options')
    option_text = models.CharField(max_length=200)
    votes_count = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.poll.title} - {self.option_text}"


class PollVote(models.Model):
    """Individual vote on a poll"""
    poll = models.ForeignKey(FanPoll, on_delete=models.CASCADE, related_name='votes')
    option = models.ForeignKey(PollOption, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='poll_votes')
    voted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('poll', 'user')
        ordering = ['-voted_at']
    
    def __str__(self):
        return f"{self.user.username} voted on {self.poll.title}"


class MVPVote(models.Model):
    """MVP voting system for matches"""
    from matches.models import Fixture
    
    fixture = models.ForeignKey('matches.Fixture', on_delete=models.CASCADE, related_name='mvp_votes')
    voter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mvp_votes_cast')
    voted_player = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mvp_votes_received')
    voted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('fixture', 'voter')
        ordering = ['-voted_at']
    
    def __str__(self):
        return f"{self.voter.username} voted {self.voted_player.username} as MVP"


class MatchPrediction(models.Model):
    """Fan predictions for match outcomes"""
    from matches.models import Fixture
    
    PREDICTION_TYPES = [
        ('home_win', 'Home Win'),
        ('away_win', 'Away Win'),
        ('draw', 'Draw'),
    ]
    
    fixture = models.ForeignKey('matches.Fixture', on_delete=models.CASCADE, related_name='predictions')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='match_predictions')
    
    prediction = models.CharField(max_length=20, choices=PREDICTION_TYPES)
    predicted_home_score = models.IntegerField(null=True, blank=True)
    predicted_away_score = models.IntegerField(null=True, blank=True)
    
    confidence_level = models.IntegerField(default=50)
    
    is_correct = models.BooleanField(null=True, blank=True)
    points_earned = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('fixture', 'user')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} predicts {self.prediction} for {self.fixture}"
    
    def check_prediction(self):
        """Check if prediction was correct after match completes"""
        if self.fixture.status == 'completed' and self.fixture.home_score is not None:
            if self.fixture.home_score > self.fixture.away_score:
                result = 'home_win'
            elif self.fixture.away_score > self.fixture.home_score:
                result = 'away_win'
            else:
                result = 'draw'
            
            self.is_correct = (result == self.prediction)
            
            # Award points based on accuracy
            if self.is_correct:
                self.points_earned = 10
                if (self.predicted_home_score == self.fixture.home_score and 
                    self.predicted_away_score == self.fixture.away_score):
                    self.points_earned = 25
            
            self.save()
            
            # Update user stats
            if self.is_correct:
                self.user.correct_predictions += 1
            self.user.save()


class SeasonArchive(models.Model):
    """Archive of past seasons for historical viewing"""
    season = models.OneToOneField(Season, on_delete=models.CASCADE, related_name='archive')
    champion_player = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='championships')
    
    total_matches = models.IntegerField(default=0)
    total_goals = models.IntegerField(default=0)
    top_scorer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='top_scorer_awards')
    top_scorer_goals = models.IntegerField(default=0)
    
    best_defense_player = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='best_defense_awards')
    best_defense_ga = models.IntegerField(default=0)
    
    most_active_fan = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='fan_awards')
    
    highlight_moments = models.TextField(blank=True)
    
    archived_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-archived_at']
    
    def __str__(self):
        return f"Archive: {self.season.name}"
