from django.core.management.base import BaseCommand
from django.utils import timezone
from matches.models import Fixture
from leagues.models import Competition, Division
from users.models import User
from datetime import timedelta
import uuid


class Command(BaseCommand):
    help = 'Generate fixtures for a competition'

    def add_arguments(self, parser):
        parser.add_argument('competition_id', type=int, help='ID of the competition')
        parser.add_argument('--division', type=int, help='Specific division ID (optional)')
        parser.add_argument('--start-date', type=str, help='Start date (YYYY-MM-DD)')

    def handle(self, *args, **options):
        competition_id = options['competition_id']
        division_id = options.get('division')
        start_date_str = options.get('start_date')
        
        try:
            competition = Competition.objects.get(id=competition_id)
            
            if start_date_str:
                from datetime import datetime
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
                start_date = timezone.make_aware(start_date)
            else:
                start_date = competition.start_date
                start_date = timezone.make_aware(
                    timezone.datetime.combine(start_date, timezone.datetime.min.time())
                )
            
            if division_id:
                divisions = Division.objects.filter(id=division_id, competition=competition)
            else:
                divisions = competition.divisions.all()
            
            if not divisions.exists():
                self.stdout.write(self.style.ERROR('No divisions found'))
                return
            
            total_created = 0
            
            for division in divisions:
                self.stdout.write(f'\nGenerating fixtures for {division.name}...')
                
                players = User.objects.filter(
                    role='player',
                    approval_status='approved'
                )[:division.competition.max_participants]
                
                if players.count() < 2:
                    self.stdout.write(self.style.WARNING(
                        f'Not enough players in {division.name}. Need at least 2.'
                    ))
                    continue
                
                created_count = 0
                
                if competition.format == 'round_robin':
                    created_count = self.generate_round_robin(
                        competition, division, list(players), start_date
                    )
                elif competition.format == 'knockout':
                    created_count = self.generate_knockout(
                        competition, division, list(players), start_date
                    )
                elif competition.format == 'group_knockout':
                    created_count = self.generate_group_knockout(
                        competition, division, list(players), start_date
                    )
                
                total_created += created_count
                self.stdout.write(self.style.SUCCESS(
                    f'Created {created_count} fixtures for {division.name}'
                ))
            
            self.stdout.write(self.style.SUCCESS(
                f'\nTotal fixtures created: {total_created}'
            ))
        
        except Competition.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Competition with ID {competition_id} not found'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))

    def generate_round_robin(self, competition, division, players, start_date):
        """
        Generate round-robin fixtures (everyone plays everyone).
        """
        created = 0
        current_date = start_date
        matchday = 1
        
        for i in range(len(players)):
            for j in range(i + 1, len(players)):
                home_player = players[i]
                away_player = players[j]
                
                match_id = f'{competition.slug}-{division.id}-{uuid.uuid4().hex[:8]}'
                
                fixture = Fixture.objects.create(
                    competition=competition,
                    division=division,
                    match_id=match_id,
                    home_player=home_player,
                    away_player=away_player,
                    scheduled_time=current_date,
                    matchday=matchday,
                    status='scheduled',
                    is_knockout=False
                )
                
                from chat.tasks import create_fixture_chat_rooms
                create_fixture_chat_rooms.delay(fixture.id)
                
                created += 1
                current_date += timedelta(days=3)
                
                if created % 2 == 0:
                    matchday += 1
        
        return created

    def generate_knockout(self, competition, division, players, start_date):
        """
        Generate knockout tournament fixtures.
        """
        created = 0
        current_date = start_date
        round_number = 1
        
        while len(players) > 1:
            round_name = self.get_round_name(len(players))
            self.stdout.write(f'  Creating {round_name} ({len(players)} players)...')
            
            next_round_players = []
            
            for i in range(0, len(players), 2):
                if i + 1 < len(players):
                    home_player = players[i]
                    away_player = players[i + 1]
                    
                    match_id = f'{competition.slug}-{division.id}-R{round_number}-{uuid.uuid4().hex[:6]}'
                    
                    Fixture.objects.create(
                        competition=competition,
                        division=division,
                        match_id=match_id,
                        home_player=home_player,
                        away_player=away_player,
                        scheduled_time=current_date,
                        round_number=round_number,
                        status='scheduled',
                        is_knockout=True
                    )
                    
                    next_round_players.append(home_player)
                    created += 1
                else:
                    next_round_players.append(players[i])
            
            players = next_round_players
            current_date += timedelta(days=7)
            round_number += 1
        
        return created

    def generate_group_knockout(self, competition, division, players, start_date):
        """
        Generate group stage + knockout fixtures.
        """
        created = 0
        
        groups_count = max(2, len(players) // 4)
        group_size = len(players) // groups_count
        
        groups = [players[i:i + group_size] for i in range(0, len(players), group_size)]
        
        current_date = start_date
        
        for group_idx, group in enumerate(groups, start=1):
            self.stdout.write(f'  Creating Group {group_idx} fixtures...')
            
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    match_id = f'{competition.slug}-{division.id}-G{group_idx}-{uuid.uuid4().hex[:6]}'
                    
                    Fixture.objects.create(
                        competition=competition,
                        division=division,
                        match_id=match_id,
                        home_player=group[i],
                        away_player=group[j],
                        scheduled_time=current_date,
                        round_number=1,
                        matchday=group_idx,
                        status='scheduled',
                        is_knockout=False
                    )
                    
                    created += 1
                    current_date += timedelta(days=2)
        
        self.stdout.write('  Note: Knockout stage will be created after group stage completion')
        
        return created

    def get_round_name(self, players_count):
        """
        Get round name based on number of players.
        """
        if players_count == 2:
            return 'Final'
        elif players_count == 4:
            return 'Semi-Finals'
        elif players_count == 8:
            return 'Quarter-Finals'
        elif players_count == 16:
            return 'Round of 16'
        else:
            return f'Round of {players_count}'
