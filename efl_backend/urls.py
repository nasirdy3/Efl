from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views
from users import admin_views

urlpatterns = [
    path('admin/analytics/', admin_views.analytics_dashboard, name='admin_analytics'),
    path('admin/', admin.site.urls),
    
    path('', views.home_view, name='home'),
    path('live/', views.live_matches_view, name='live_matches'),
    path('standings/', views.standings_view, name='standings'),
    path('standings/<int:competition_id>/', views.standings_view, name='standings_competition'),
    path('standings/<int:competition_id>/<int:division_id>/', views.standings_view, name='standings_division'),
    path('highlights/', views.highlights_view, name='highlights'),
    path('match/<int:fixture_id>/', views.match_detail_view, name='match_detail'),
    path('player/<int:player_id>/', views.player_profile_view, name='player_profile'),
    path('competitions/', views.competitions_view, name='competitions'),
    
    path('about/', views.about_view, name='about'),
    path('sponsors/', views.sponsors_view, name='sponsors'),
    path('partners/', views.partners_view, name='partners'),
    path('contact/', views.contact_view, name='contact'),
    
    path('api/', include('users.urls')),
    path('api/leagues/', include('leagues.urls')),
    path('api/matches/', include('matches.urls')),
    path('api/chat/', include('chat.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
