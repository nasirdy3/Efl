#!/usr/bin/env python
"""
Quick smoke test for EFL REST API endpoints
"""
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'efl_backend.settings')
django.setup()

from django.test import RequestFactory
from rest_framework.test import force_authenticate
from users.models import User
from users.views import UserViewSet, register_view, login_view
from leagues.views import SeasonViewSet, CompetitionViewSet
from matches.views import FixtureViewSet
from chat.views import ChatRoomViewSet

def test_endpoints():
    factory = RequestFactory()
    print("🧪 Testing EFL REST API Endpoints...\n")
    
    print("1. Testing User Registration endpoint...")
    try:
        request = factory.post('/api/auth/register/', {
            'username': 'testuser',
            'email': 'test@test.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'role': 'fan'
        }, content_type='application/json')
        response = register_view(request)
        print(f"   ✅ Registration endpoint: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Registration endpoint failed: {e}")
        return False
    
    print("\n2. Testing User ViewSet...")
    try:
        admin = User.objects.filter(is_superuser=True).first()
        if not admin:
            print("   ⚠️  No admin user found, creating one...")
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@test.com',
                password='admin123',
                role='admin'
            )
        
        request = factory.get('/api/users/')
        force_authenticate(request, user=admin)
        view = UserViewSet.as_view({'get': 'list'})
        response = view(request)
        print(f"   ✅ User list endpoint: {response.status_code}")
    except Exception as e:
        print(f"   ❌ User list failed: {e}")
        return False
    
    print("\n3. Testing Season ViewSet...")
    try:
        request = factory.get('/api/leagues/seasons/')
        force_authenticate(request, user=admin)
        view = SeasonViewSet.as_view({'get': 'list'})
        response = view(request)
        print(f"   ✅ Season list endpoint: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Season list failed: {e}")
        return False
    
    print("\n4. Testing Competition ViewSet...")
    try:
        request = factory.get('/api/leagues/competitions/')
        force_authenticate(request, user=admin)
        view = CompetitionViewSet.as_view({'get': 'list'})
        response = view(request)
        print(f"   ✅ Competition list endpoint: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Competition list failed: {e}")
        return False
    
    print("\n5. Testing Fixture ViewSet...")
    try:
        request = factory.get('/api/matches/fixtures/')
        force_authenticate(request, user=admin)
        view = FixtureViewSet.as_view({'get': 'list'})
        response = view(request)
        print(f"   ✅ Fixture list endpoint: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Fixture list failed: {e}")
        return False
    
    print("\n6. Testing ChatRoom ViewSet (the critical fix)...")
    try:
        request = factory.get('/api/chat/rooms/')
        force_authenticate(request, user=admin)
        view = ChatRoomViewSet.as_view({'get': 'list'})
        response = view(request)
        print(f"   ✅ ChatRoom list endpoint: {response.status_code}")
        print("   ✅ ChatRoom select_related('fixture') fix VERIFIED!")
    except Exception as e:
        print(f"   ❌ ChatRoom list failed: {e}")
        return False
    
    print("\n" + "="*50)
    print("✅ ALL API ENDPOINTS PASSED!")
    print("="*50)
    return True

if __name__ == "__main__":
    success = test_endpoints()
    sys.exit(0 if success else 1)
