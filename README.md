# 🏆 EFL — eFootball League System

**Tagline**: Where Mobile Gamers Play Like Pros

A professional-grade eFootball League platform built with Django backend and Flutter mobile app, designed for competitive mobile gaming that feels like a real esports league.

## 🎮 Quick Start

The Django development server is already running at: **http://localhost:5000**

### Create an Admin User

Run this command to create your first admin user:
```bash
python create_admin.py
```

Or use Django's built-in command:
```bash
python manage.py createsuperuser
```

### Access Admin Panel

Visit: **http://localhost:5000/admin/**

## 🏗️ Project Structure

```
efl_backend/          # Main Django project settings
├── settings.py       # Configuration
├── urls.py          # URL routing
└── asgi.py          # ASGI/WebSocket config

users/               # User management app
├── models.py        # User, Badge, Notification models
└── admin.py         # Admin interface

leagues/             # League & tournament management
├── models.py        # Season, Competition, Standing models
└── admin.py         # Admin interface

matches/             # Match & fixture management
├── models.py        # Fixture, Recording, Stats models
└── admin.py         # Admin interface

chat/                # Chat & voice sessions
├── models.py        # ChatRoom, Message, VoiceSession models
└── admin.py         # Admin interface

templates/           # HTML templates
static/              # CSS, JS, images
```

## 🔑 Key Features

### ✅ Implemented
- **User Roles**: Admin, Player, Fan with approval workflow
- **League Management**: Seasons, competitions, divisions
- **Match System**: Fixture scheduling, results tracking
- **Recording Support**: Cloudinary integration ready
- **Chat System**: Pre/during/post match chat rooms
- **Voice Sessions**: Metadata tracking for WebRTC
- **Admin Panel**: Full control with custom actions
- **REST API**: Token authentication configured

### 🚧 Coming Next
- REST API endpoints for mobile app
- Cloudinary media upload integration
- Real-time WebSocket connections
- Flutter mobile app
- Automated fixture generation
- Live standings updates

## 👥 User Roles

### Admin
- Approve/reject player registrations
- Create leagues and tournaments
- Assign moderators
- Review match recordings
- Manage fair play

### Player
- Register and await approval
- Join tournaments
- Upload match recordings
- Access voice chat
- View stats and rankings

### Fan
- Follow leagues and players
- Comment on matches
- React to highlights
- Earn engagement badges

## 🛠️ Technology Stack

- **Backend**: Django 5.2.7
- **API**: Django REST Framework
- **Database**: PostgreSQL
- **Real-time**: Django Channels + WebSockets
- **Task Queue**: Celery + Redis
- **Media**: Cloudinary (to be configured)
- **Frontend** (planned): Flutter

## 🔐 Security Notes

For production deployment:
1. Change `SECRET_KEY` in settings
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS` properly
4. Set up Cloudinary credentials
5. Enable HTTPS

## 📝 Database Models

### Users
- Custom User model with role-based access
- Badge and achievement system
- Notification system

### Leagues
- Season and competition management
- Division system
- Dynamic standings and rankings
- Trophy tracking

### Matches
- Fixture scheduling
- Match recording metadata
- Detailed statistics
- Goal tracking

### Chat
- Temporary chat rooms
- Moderation logging
- Voice session tracking

## 🎨 Design & Brand Identity

The platform uses a **professional esports interface** with:

### Visual Style
- **Main Colors**:
  - Royal Blue (#0047AB) — trust, power, and depth
  - Crimson Red (#DC143C) — energy and competition
  - Golden Yellow (#FFD700) — victory and ranking highlight
  - Dark Charcoal (#121212) — contrast and focus

### UI/UX Features
- Futuristic neon highlights with blue-red-gold combination
- 3D player cards with glow effects
- Hover transitions and subtle motion animations
- Dark sports theme with vibrant contrast
- **Fonts**: Orbitron (headings) and Poppins (content)
- Professional esports presentation

## 📚 Next Steps

1. **Configure Cloudinary** for media uploads
2. **Build REST APIs** for Flutter app
3. **Implement WebSockets** for real-time features
4. **Create Flutter app** for mobile players
5. **Set up fixture automation**
6. **Build standings dashboard**

## 💡 Development Commands

```bash
# Run migrations
python manage.py migrate

# Create migrations after model changes
python manage.py makemigrations

# Create admin user
python create_admin.py

# Access Django shell
python manage.py shell

# Collect static files
python manage.py collectstatic
```

## 🌐 Environment Variables

Required for full functionality:
- `DATABASE_URL` - PostgreSQL (auto-configured)
- `SECRET_KEY` - Django secret
- `DEBUG` - Debug mode
- `CLOUDINARY_CLOUD_NAME` - Media storage
- `CLOUDINARY_API_KEY` - Media storage
- `CLOUDINARY_API_SECRET` - Media storage

---

**EFL — eFootball League System**  
*Where Mobile Gamers Play Like Pros* 🎮⚽  
Built with Django & Flutter
