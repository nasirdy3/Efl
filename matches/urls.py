from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FixtureViewSet, MatchRecordingViewSet, GoalViewSet
)

router = DefaultRouter()
router.register(r'fixtures', FixtureViewSet, basename='fixture')
router.register(r'recordings', MatchRecordingViewSet, basename='recording')
router.register(r'goals', GoalViewSet, basename='goal')

urlpatterns = [
    path('', include(router.urls)),
]
