#!/usr/bin/env python
"""
Helper script to create an admin superuser for EFL
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'efl_backend.settings')
django.setup()

from users.models import User

def create_admin():
    username = input("Enter admin username (default: admin): ").strip() or "admin"
    email = input("Enter admin email: ").strip()
    password = input("Enter admin password: ").strip()
    
    if not email or not password:
        print("Error: Email and password are required!")
        return
    
    try:
        if User.objects.filter(username=username).exists():
            print(f"User '{username}' already exists!")
            return
        
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            role='admin',
            approval_status='approved'
        )
        print(f"✅ Admin user '{username}' created successfully!")
        print(f"You can now login at /admin/ with these credentials.")
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")

if __name__ == "__main__":
    print("=== EFL Admin User Creator ===\n")
    create_admin()
