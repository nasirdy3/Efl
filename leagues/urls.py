from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SeasonViewSet, CompetitionViewSet, DivisionViewSet,
    StandingViewSet, TrophyViewSet
)

router = DefaultRouter()
router.register(r'seasons', SeasonViewSet, basename='season')
router.register(r'competitions', CompetitionViewSet, basename='competition')
router.register(r'divisions', DivisionViewSet, basename='division')
router.register(r'standings', StandingViewSet, basename='standing')
router.register(r'trophies', TrophyViewSet, basename='trophy')

urlpatterns = [
    path('', include(router.urls)),
]
