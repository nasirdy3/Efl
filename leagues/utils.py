from .models import Standing


def update_standings(division):
    """
    Recalculate and update standings positions for a division.
    """
    standings = Standing.objects.filter(division=division).order_by(
        '-points',
        '-goal_difference',
        '-goals_for',
        'played'
    )
    
    for index, standing in enumerate(standings, start=1):
        standing.position = index
        standing.save(update_fields=['position'])
    
    return standings.count()


def get_division_leaderboard(division):
    """
    Get formatted leaderboard for a division.
    """
    standings = Standing.objects.filter(division=division).select_related('player').order_by('position')
    
    leaderboard = []
    for standing in standings:
        leaderboard.append({
            'position': standing.position,
            'player': standing.player.username,
            'played': standing.played,
            'wins': standing.wins,
            'draws': standing.draws,
            'losses': standing.losses,
            'goals_for': standing.goals_for,
            'goals_against': standing.goals_against,
            'goal_difference': standing.goal_difference,
            'points': standing.points
        })
    
    return leaderboard
