from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Badge, UserBadge, Notification


class UserSerializer(serializers.ModelSerializer):
    games_played = serializers.ReadOnlyField()
    goal_difference = serializers.ReadOnlyField()
    points = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'approval_status', 'avatar', 'bio', 'team_name',
            'device', 'region', 'favorite_club', 'phone_number',
            'wins', 'draws', 'losses', 'goals_for', 'goals_against',
            'games_played', 'goal_difference', 'points',
            'verified_identity', 'fair_play_score', 'is_online',
            'engagement_points', 'created_at'
        ]
        read_only_fields = ['id', 'approval_status', 'verified_identity', 'fair_play_score', 'created_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'role', 'team_name',
            'device', 'region', 'favorite_club', 'phone_number'
        ]
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        
        if data['role'] not in ['player', 'fan']:
            raise serializers.ValidationError("Can only register as player or fan")
        
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        
        user = User.objects.create_user(
            password=password,
            **validated_data
        )
        
        if user.role == 'player':
            user.approval_status = 'pending'
        else:
            user.approval_status = 'approved'
        
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        username = data.get('username')
        password = data.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError("Invalid credentials")
            if not user.is_active:
                raise serializers.ValidationError("Account is disabled")
        else:
            raise serializers.ValidationError("Must include username and password")
        
        data['user'] = user
        return data


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = '__all__'


class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)
    
    class Meta:
        model = UserBadge
        fields = ['id', 'badge', 'earned_at']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class UserProfileSerializer(serializers.ModelSerializer):
    badges = UserBadgeSerializer(many=True, read_only=True)
    games_played = serializers.ReadOnlyField()
    goal_difference = serializers.ReadOnlyField()
    points = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email',
            'role', 'approval_status', 'avatar', 'bio', 'team_name',
            'region', 'favorite_club', 'wins', 'draws', 'losses',
            'goals_for', 'goals_against', 'games_played',
            'goal_difference', 'points', 'verified_identity',
            'fair_play_score', 'engagement_points', 'badges',
            'is_online', 'created_at'
        ]
