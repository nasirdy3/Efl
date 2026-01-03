from django.urls import path, include
from rest_framework.routers import DefaultRouter
from fcm_django.api.rest_framework import FCMDeviceAuthorizedViewSet
from .views import (
    UserViewSet, NotificationViewSet, BadgeViewSet,
    register_view, login_view, logout_view, profile_view
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'badges', BadgeViewSet, basename='badge')
router.register(r'devices', FCMDeviceAuthorizedViewSet, basename='fcm_device')

urlpatterns = [
    path('auth/register/', register_view, name='register'),
    path('auth/login/', login_view, name='login'),
    path('auth/logout/', logout_view, name='logout'),
    path('auth/profile/', profile_view, name='profile'),
    path('', include(router.urls)),
]
