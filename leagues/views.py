from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.db.models import Q
from .models import Season, Competition, Division, Standing, Trophy
from .serializers import (
    SeasonSerializer, CompetitionSerializer, DivisionSerializer,
    StandingSerializer, LeaderboardSerializer, TrophySerializer
)


class SeasonViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Season.objects.all()
    serializer_class = SeasonSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    @action(detail=False, methods=['get'])
    def current(self, request):
        season = Season.objects.filter(is_active=True).first()
        if season:
            serializer = self.get_serializer(season)
            return Response(serializer.data)
        return Response({'error': 'No active season'}, status=status.HTTP_404_NOT_FOUND)


class CompetitionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Competition.objects.all()
    serializer_class = CompetitionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'slug', 'competition_type']
    ordering_fields = ['start_date', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        registration_open = self.request.query_params.get('registration_open')
        if registration_open is not None:
            queryset = queryset.filter(registration_open=registration_open.lower() == 'true')
        
        comp_type = self.request.query_params.get('type')
        if comp_type:
            queryset = queryset.filter(competition_type=comp_type)
        
        season = self.request.query_params.get('season')
        if season:
            queryset = queryset.filter(season_id=season)
        
        return queryset
    
    @action(detail=True, methods=['get'])
    def divisions(self, request, pk=None):
        competition = self.get_object()
        divisions = competition.divisions.all()
        serializer = DivisionSerializer(divisions, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def standings(self, request, pk=None):
        competition = self.get_object()
        standings = Standing.objects.filter(
            division__competition=competition
        ).select_related('player', 'division').order_by('division', 'position')
        
        serializer = StandingSerializer(standings, many=True)
        return Response(serializer.data)


class DivisionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Division.objects.all()
    serializer_class = DivisionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    @action(detail=True, methods=['get'])
    def standings(self, request, pk=None):
        division = self.get_object()
        standings = division.standings.select_related('player').order_by('position')
        serializer = LeaderboardSerializer(standings, many=True)
        return Response(serializer.data)


class StandingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Standing.objects.all()
    serializer_class = StandingSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['position', 'points', 'goals_for', 'wins']
    ordering = ['position']
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('player', 'division')
        
        division = self.request.query_params.get('division')
        if division:
            queryset = queryset.filter(division_id=division)
        
        player = self.request.query_params.get('player')
        if player:
            queryset = queryset.filter(player_id=player)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def leaderboard(self, request):
        division_id = request.query_params.get('division')
        
        if not division_id:
            return Response(
                {'error': 'Division parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        standings = Standing.objects.filter(
            division_id=division_id
        ).select_related('player').order_by('position')
        
        serializer = LeaderboardSerializer(standings, many=True)
        return Response(serializer.data)


class TrophyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Trophy.objects.all()
    serializer_class = TrophySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('player', 'competition', 'season')
        
        player = self.request.query_params.get('player')
        if player:
            queryset = queryset.filter(player_id=player)
        
        season = self.request.query_params.get('season')
        if season:
            queryset = queryset.filter(season_id=season)
        
        return queryset.order_by('-awarded_at')
