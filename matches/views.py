from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.utils import timezone
from django.db.models import Q
from .models import Fixture, MatchRecording, MatchStats, Goal
from .serializers import (
    FixtureSerializer, FixtureListSerializer, MatchRecordingSerializer,
    MatchStatsSerializer, GoalSerializer, HighlightSerializer
)
from .cloudinary_utils import upload_match_video
from .tasks import process_match_recording
import logging

logger = logging.getLogger(__name__)


class FixtureViewSet(viewsets.ModelViewSet):
    queryset = Fixture.objects.all()
    serializer_class = FixtureSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['match_id', 'home_player__username', 'away_player__username']
    ordering_fields = ['scheduled_time', 'created_at']
    ordering = ['-scheduled_time']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return FixtureListSerializer
        return FixtureSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related(
            'home_player', 'away_player', 'competition', 'division'
        )
        
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        competition = self.request.query_params.get('competition')
        if competition:
            queryset = queryset.filter(competition_id=competition)
        
        division = self.request.query_params.get('division')
        if division:
            queryset = queryset.filter(division_id=division)
        
        player = self.request.query_params.get('player')
        if player:
            queryset = queryset.filter(
                Q(home_player_id=player) | Q(away_player_id=player)
            )
        
        date = self.request.query_params.get('date')
        if date:
            queryset = queryset.filter(scheduled_time__date=date)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        fixtures = self.get_queryset().filter(
            status='scheduled',
            scheduled_time__gte=timezone.now()
        ).order_by('scheduled_time')[:20]
        
        serializer = FixtureListSerializer(fixtures, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def live(self, request):
        fixtures = self.get_queryset().filter(status='live')
        serializer = FixtureListSerializer(fixtures, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        fixtures = self.get_queryset().filter(
            status='completed'
        ).order_by('-actual_end_time')[:20]
        
        serializer = FixtureListSerializer(fixtures, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def start_match(self, request, pk=None):
        fixture = self.get_object()
        
        if fixture.status != 'scheduled':
            return Response(
                {'error': 'Match has already started or completed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        fixture.status = 'live'
        fixture.actual_start_time = timezone.now()
        fixture.save()
        
        return Response({'message': 'Match started'})
    
    @action(detail=True, methods=['post'])
    def end_match(self, request, pk=None):
        fixture = self.get_object()
        
        if fixture.status != 'live':
            return Response(
                {'error': 'Match is not currently live'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        fixture.status = 'completed'
        fixture.actual_end_time = timezone.now()
        fixture.save()
        
        return Response({'message': 'Match ended'})


class MatchRecordingViewSet(viewsets.ModelViewSet):
    queryset = MatchRecording.objects.all()
    serializer_class = MatchRecordingSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('fixture', 'uploaded_by')
        
        is_highlight = self.request.query_params.get('highlight')
        if is_highlight is not None:
            queryset = queryset.filter(is_highlight=is_highlight.lower() == 'true')
        
        is_public = self.request.query_params.get('public')
        if is_public is not None:
            queryset = queryset.filter(is_public=is_public.lower() == 'true')
        
        return queryset.filter(is_public=True).order_by('-uploaded_at')
    
    def create(self, request, *args, **kwargs):
        """
        Upload match recording video to Cloudinary.
        Expected POST data: fixture_id, video_file, quality (optional)
        """
        try:
            fixture_id = request.data.get('fixture_id')
            video_file = request.FILES.get('video_file')
            quality = request.data.get('quality', '720p')
            
            if not fixture_id or not video_file:
                return Response(
                    {'error': 'fixture_id and video_file are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Verify fixture exists
            try:
                fixture = Fixture.objects.get(id=fixture_id)
            except Fixture.DoesNotExist:
                return Response(
                    {'error': 'Fixture not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Upload to Cloudinary
            logger.info(f"Uploading video for match {fixture.match_id} by user {request.user.id}")
            upload_result = upload_match_video(
                video_file=video_file,
                match_id=fixture.match_id,
                user_id=request.user.id,
                quality=quality
            )
            
            # Create MatchRecording instance
            recording = MatchRecording.objects.create(
                fixture=fixture,
                uploaded_by=request.user,
                cloudinary_url=upload_result['cloudinary_url'],
                cloudinary_public_id=upload_result['cloudinary_public_id'],
                thumbnail_url=upload_result['thumbnail_url'],
                duration=upload_result.get('duration', 0),
                file_size=upload_result.get('file_size', 0),
                quality=quality,
                processing_status='pending'
            )
            
            # Trigger async processing
            process_match_recording.delay(recording.id)
            
            serializer = self.get_serializer(recording)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Failed to upload match recording: {str(e)}")
            return Response(
                {'error': f'Upload failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def highlights(self, request):
        recordings = self.get_queryset().filter(
            is_highlight=True,
            is_public=True
        )[:20]
        
        serializer = HighlightSerializer(recordings, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def increment_views(self, request, pk=None):
        recording = self.get_object()
        recording.views_count += 1
        recording.save()
        return Response({'views': recording.views_count})


class GoalViewSet(viewsets.ModelViewSet):
    queryset = Goal.objects.all()
    serializer_class = GoalSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('fixture', 'player')
        
        fixture = self.request.query_params.get('fixture')
        if fixture:
            queryset = queryset.filter(fixture_id=fixture)
        
        player = self.request.query_params.get('player')
        if player:
            queryset = queryset.filter(player_id=player)
        
        return queryset.order_by('minute')
