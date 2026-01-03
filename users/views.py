from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import logout
from django.utils import timezone
from .models import User, Badge, UserBadge, Notification
from .serializers import (
    UserSerializer, UserRegistrationSerializer, LoginSerializer,
    BadgeSerializer, UserBadgeSerializer, NotificationSerializer,
    UserProfileSerializer
)
from .cloudinary_utils import upload_avatar
import logging

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'user': UserSerializer(user).data,
            'token': token.key,
            'message': 'Registration successful' + (' - pending admin approval' if user.role == 'player' else '')
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        
        if user.role == 'player' and user.approval_status != 'approved':
            return Response({
                'error': 'Your player account is pending approval'
            }, status=status.HTTP_403_FORBIDDEN)
        
        token, created = Token.objects.get_or_create(user=user)
        
        user.is_online = True
        user.last_active = timezone.now()
        user.save()
        
        return Response({
            'user': UserSerializer(user).data,
            'token': token.key
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    try:
        request.user.auth_token.delete()
        request.user.is_online = False
        request.user.save()
    except:
        pass
    
    logout(request)
    return Response({'message': 'Logged out successfully'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'team_name', 'region']
    ordering_fields = ['wins', 'points', 'fair_play_score', 'created_at']
    
    @action(detail=True, methods=['get'])
    def profile(self, request, pk=None):
        user = self.get_object()
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def upload_avatar(self, request):
        """
        Upload user avatar to Cloudinary.
        Expected POST data: avatar_file (image file)
        """
        try:
            avatar_file = request.FILES.get('avatar_file')
            
            if not avatar_file:
                return Response(
                    {'error': 'avatar_file is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate file type
            allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
            if avatar_file.content_type not in allowed_types:
                return Response(
                    {'error': 'Only JPEG, PNG, and WebP images are allowed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Upload to Cloudinary
            logger.info(f"Uploading avatar for user {request.user.id}")
            upload_result = upload_avatar(
                image_file=avatar_file,
                user_id=request.user.id
            )
            
            # Update user avatar URL (we'll use cloudinary_url for the avatar field)
            request.user.avatar = upload_result['cloudinary_url']
            request.user.save()
            
            logger.info(f"Avatar uploaded successfully for user {request.user.id}")
            
            return Response({
                'avatar_url': upload_result['cloudinary_url'],
                'message': 'Avatar uploaded successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Failed to upload avatar: {str(e)}")
            return Response(
                {'error': f'Upload failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def leaderboard(self, request):
        users = User.objects.filter(
            role='player',
            approval_status='approved'
        ).order_by('-wins', '-points', '-fair_play_score')[:50]
        
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def online(self, request):
        users = User.objects.filter(is_online=True)
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user
        ).order_by('-created_at')
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        Notification.objects.filter(
            user=request.user,
            is_read=False
        ).update(is_read=True)
        return Response({'message': 'All notifications marked as read'})
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({'message': 'Notification marked as read'})


class BadgeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Badge.objects.all()
    serializer_class = BadgeSerializer
    permission_classes = [IsAuthenticated]
