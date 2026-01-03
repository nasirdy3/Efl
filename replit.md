# 🏆 EFL — eFootball League System

**Tagline**: Where Mobile Gamers Play Like Pros

## Overview
EFL is a professional-grade eFootball League System built with Django backend and Flutter mobile app. The platform simulates a real gaming league for mobile players of Konami eFootball, featuring verified players, real-time standings, match recordings, fan experiences, and live communication.

## Current Status
**Phase**: V2.1 - Production Ready Enhancement  
**Version**: 2.1  
**Completion**: Backend ~95% | Documentation 100%  
**Last Updated**: October 28, 2025

## Project Architecture

### Technology Stack
- **Backend**: Django 5.2.7 + Django REST Framework
- **Database**: PostgreSQL (via Replit)
- **Real-time**: Django Channels + WebSockets + Redis
- **Media Storage**: Cloudinary (configured)
- **Task Queue**: Celery + Redis
- **Frontend** (planned): Flutter (Android-first)

### Core Applications
1. **users** - User authentication and management (Admin, Moderator, Player, Fan roles)
2. **leagues** - League and tournament management with Fan Zone features
3. **matches** - Fixture scheduling, match results, and Fair Play Detection
4. **chat** - Chat rooms and voice session metadata

### Key Features Implemented

#### Core Backend Features
✅ User model with four roles (Admin, **Moderator**, Player, Fan)  
✅ Player application portal with open/close functionality  
✅ Approval workflow for player registrations  
✅ League and tournament management system  
✅ Multiple competition types (Champions League, Super Cup, Ultimate League, etc.)  
✅ Fixture scheduling and match tracking  
✅ Match recording metadata support  
✅ Chat room system for pre/during/post match communication  
✅ Voice session tracking  
✅ Moderation logging system  
✅ Moderator assignment and fair play review  
✅ Standings and trophy tracking  
✅ Badge and notification system  
✅ Admin panel with custom actions  

#### V2 Gamification Features ✨ (NEW)
✅ XP and Level system for all users  
✅ In-app achievements with progress tracking  
✅ Fan scoring system for engagement  
✅ Prediction accuracy leaderboard  
✅ User activity tracking (comments, likes, predictions)  

#### V2 Fan Zone Features 🎯 (NEW)
✅ Fan Polls with voting system  
✅ MVP voting for matches  
✅ Match prediction system with point rewards  
✅ Prediction accuracy tracking  
✅ Fan leaderboard system  

#### V2 AI & Analytics 🤖 (NEW)
✅ AI-powered Fair Play Detection system  
✅ Automatic unusual score flagging  
✅ Suspicious pattern detection  
✅ Rapid goals analysis  
✅ Statistical anomaly detection  
✅ Moderator review workflow for alerts  

#### V2 Season Management 📚 (NEW)
✅ Season archive system  
✅ Historical season viewing  
✅ Champion and award tracking  
✅ Top scorer and best defense records  
✅ Most active fan awards  
✅ Highlight moments preservation  

#### Real-Time Features (NEW)
✅ WebSocket consumers for real-time chat (with authentication)  
✅ Live match score updates via WebSockets  
✅ Voice session management via WebSockets  
✅ Secure authentication and authorization for all WebSocket connections  

#### Background Processing (NEW)
✅ Celery task for match recording processing  
✅ Automatic standings update after match completion  
✅ Auto-cleanup of expired chat rooms and messages  
✅ Match result verification workflow  
✅ Player stats auto-update  

#### Fixture Generation (NEW)
✅ Management command to auto-generate fixtures  
✅ Support for Round-Robin format  
✅ Support for Knockout tournaments  
✅ Support for Group Stage + Knockout format  

#### Game-Style Web Interface (NEW)
✅ Futuristic dark theme with neon accents  
✅ Home page with live matches and top players  
✅ Live matches page with real-time indicators  
✅ Standings/leaderboard page with dynamic filtering  
✅ Highlights gallery with Cloudinary integration  
✅ Match detail pages  
✅ Player profile pages  
✅ Competitions overview page  
✅ Responsive design for mobile and desktop  

### Database Models

#### Users App
- `User` - Custom user model with role-based access (Admin, **Moderator**, Player, Fan)
  - **New fields**: xp, level, fan_score, predictions stats, fan activity
- `Badge` - Achievement badges
- `UserBadge` - User-badge relationships
- `Notification` - Push notifications
- `Achievement` ✨ - In-app achievements for gamification
- `UserAchievement` ✨ - User achievement progress tracking

#### Leagues App
- `Season` - Competition seasons
- `Competition` - Leagues, cups, tournaments
  - **New fields**: player_application_portal_open, current_participants_count
- `Division` - Competition divisions
- `Standing` - League tables and rankings
- `Trophy` - Player achievements
- `FanPoll` 🎯 - Fan polling system
- `PollOption` 🎯 - Poll options
- `PollVote` 🎯 - Individual poll votes
- `MVPVote` 🎯 - MVP voting for matches
- `MatchPrediction` 🎯 - Fan match predictions
- `SeasonArchive` 📚 - Historical season archives

#### Matches App
- `Fixture` - Match scheduling and results
- `MatchRecording` - Video recording metadata (Cloudinary)
- `MatchStats` - Detailed match statistics
- `Goal` - Goal tracking
- `FairPlayAlert` 🤖 - AI-powered fair play detection

#### Chat App
- `ChatRoom` - Pre/live/post match chat rooms
- `ChatMessage` - Temporary chat messages
- `VoiceSession` - Voice chat sessions
- `ModerationLog` - Moderation actions

## Running the Project

### Development Server
The Django development server runs automatically on port 5000:
```bash
python manage.py runserver 0.0.0.0:5000
```

### Admin Panel
Access at: `/admin/`

To create a superuser:
```bash
python manage.py createsuperuser
```

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

## Available Management Commands

### Generate Fixtures
```bash
python manage.py generate_fixtures <competition_id> [--division=<division_id>] [--start-date=YYYY-MM-DD]
```
Automatically generates fixtures for a competition based on its format (round-robin, knockout, or group+knockout).

### Create Superuser
```bash
python manage.py createsuperuser
```

## Celery Task Queue

Start Celery worker for background tasks:
```bash
celery -A efl_backend worker -l info
```

Available tasks:
- `process_match_recording` - Process uploaded match videos
- `update_standings_after_match` - Update league standings after match completion
- `cleanup_expired_chat_rooms` - Deactivate expired chat rooms
- `delete_old_chat_messages` - Permanently delete old messages
- `close_inactive_voice_sessions` - Close abandoned voice sessions
- `verify_match_result` - Admin/moderator match verification

## WebSocket Endpoints

All WebSocket connections require authentication via Django session or token.

### Chat Consumer
```
ws://localhost:5000/ws/chat/<room_id>/
```
Real-time chat with message creation, deletion, and typing indicators.

### Match Live Consumer
```
ws://localhost:5000/ws/match/<fixture_id>/
```
Live match updates for score changes and match events. Only players in the match or staff can update.

### Voice Consumer
```
ws://localhost:5000/ws/voice/<session_id>/
```
WebRTC signaling for voice chat. Only match participants can join.

## Next Steps

### Immediate Tasks
1. Create custom admin dashboard UI for player approvals (currently using Django admin)
2. Add unit tests for WebSocket consumers and Celery tasks
3. Set up periodic Celery tasks for cleanup

### Future Features
- Flutter mobile app development
- WebRTC peer-to-peer voice implementation
- Firebase Cloud Messaging for push notifications
- Video streaming for live match spectating
- Enhanced analytics and statistics
- Social features (friend system, messaging)
- Tournament bracket visualization

## Environment Variables

Required environment variables:
- `DATABASE_URL` - PostgreSQL connection string (auto-configured by Replit)
- `SECRET_KEY` - Django secret key
- `DEBUG` - Debug mode (True/False)
- `CLOUDINARY_CLOUD_NAME` - Cloudinary cloud name ✅
- `CLOUDINARY_API_KEY` - Cloudinary API key ✅
- `CLOUDINARY_API_SECRET` - Cloudinary API secret ✅

## User Roles

### Admin
- Approve/reject player registrations
- Create and manage leagues and tournaments
- **Open/close player application portal**
- Assign moderators
- Review match recordings
- Suspend users and manage fair play
- **Review AI fair play alerts**
- **Manage season archives**

### Moderator ✨ (NEW)
- Review and moderate fair play alerts
- Assist with dispute resolution
- Monitor match recordings
- Help with player verification
- Cannot create leagues (admin-only)

### Player
- **Apply to join tournaments when portal is open**
- Register and wait for approval
- Join tournaments and compete
- Upload match recordings
- Access voice chat during matches
- View stats and rankings
- **Earn XP and level up**
- **Unlock achievements**

### Fan
- Follow leagues and players
- **Vote in fan polls**
- **Make match predictions**
- **Vote for MVP**
- Comment on matches
- React to highlights
- **Earn fan score points**
- **Climb fan leaderboard**
- Earn engagement badges
- Cannot play unless upgraded to Player role

## Design & Brand Identity

The platform embodies a professional esports league system with EFL V2 branding:

### Visual Style (V2 Enhanced)
- **Main Colors**:
  - **Royal Blue (#0047AB)** — trust, power, and depth (Primary)
  - **Metallic Silver (#C0C0C0)** — modern, sleek, professional (Secondary)
  - **Electric Purple (#8B00FF)** — vibrant esports energy (Accent)
  - **Golden Yellow (#FFD700)** — victory and ranking highlight
  - **Neon Red (#FF073A)** — live matches and alerts
  - **Dark Charcoal (#121212)** — contrast and focus (Background)

### UI/UX Features
- Futuristic neon highlights with blue-purple-silver combination
- Electric purple accents for vibrant esports vibe
- 3D player cards with glow effects
- Hover transitions and subtle motion animations
- Dark sports theme with metallic contrast
- **Fonts**: Orbitron (headings) and Poppins (content)
- Professional esports presentation
- Real-time updates and live features
- Gamification elements (XP bars, level badges, achievement popups)

## Recent Changes (October 28, 2025)

### V2.1 Production Enhancement Sprint (Latest)
- ✅ **Implemented Cloudinary Upload Pipeline** for video/image uploads with compression
- ✅ **Set up Celery Beat** for periodic background tasks (cleanup, maintenance)
- ✅ **Integrated Firebase Cloud Messaging (FCM)** for push notifications
- ✅ **Enhanced WebRTC Voice Chat** backend signaling server
- ✅ **Created Public Website Pages** (About, Sponsors, Partners, Contact)
- ✅ **Built Admin Analytics Dashboard** with comprehensive metrics at `/admin/analytics/`
- ✅ **Created Complete Flutter Implementation Guides** for all mobile features
- ✅ **Added FCM Device Registration** endpoints at `/api/devices/`
- ✅ **Architect Approved** all implementations as production-ready

### V2 Enhancement Session
- ✅ **Added Moderator role** to user system
- ✅ **Implemented Player Application Portal** with open/close controls
- ✅ **Built XP and Level system** with automatic progression
- ✅ **Created Achievement system** with progress tracking
- ✅ **Developed Fan Zone features**: Polls, MVP voting, Match predictions
- ✅ **Implemented AI Fair Play Detection** system
- ✅ **Added Season Archive** functionality
- ✅ **Built Fan Leaderboard** system
- ✅ **Enhanced brand identity** with royal blue, metallic silver, and electric purple
- ✅ **Updated all admin panels** with new models and actions
- ✅ **Created comprehensive Flutter API integration guide**
- ✅ Database migrations created and applied for all new features

### Previous Session Updates
- ✅ Implemented secure WebSocket consumers for real-time chat, live matches, and voice
- ✅ Created Celery background tasks for match processing and standings updates
- ✅ Built automatic fixture generation system with multiple tournament formats
- ✅ Designed and implemented game-style web interface with futuristic theme
- ✅ Created all public pages: home, live matches, standings, highlights, player profiles
- ✅ Fixed critical security vulnerabilities in WebSocket authentication
- ✅ Configured ASGI server (Daphne) for WebSocket support
- ✅ Set up Cloudinary integration for media storage

### Initial Setup
- Initial Django project setup
- PostgreSQL database configured
- Core models created and migrated
- Admin interfaces set up
- REST API endpoints for mobile app
- Development server configured and running

## API Documentation

For complete API integration with the Flutter app, see:
- **[FLUTTER_API_INTEGRATION.md](FLUTTER_API_INTEGRATION.md)** - Comprehensive API guide
- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - REST API endpoints documentation

## New Features Summary

### Player Application Portal
Admins can now open/close player applications for specific competitions. When open, fans can apply to become players. The portal automatically closes when max participants are reached.

### XP & Leveling System
- Users earn XP for various activities
- Automatic level progression (100 XP per level)
- Achievements unlock XP rewards
- Visual level badges and progress bars

### Fan Zone
- **Polls**: Admins create polls, fans vote
- **MVP Voting**: Fans vote for match MVPs
- **Predictions**: Predict match outcomes, earn points for accuracy
- **Leaderboards**: Track top fans by activity and prediction accuracy

### AI Fair Play Detection
- Automatically analyzes completed matches
- Flags unusual scores (>15 total goals)
- Detects suspicious patterns
- Identifies rapid goal sequences
- Moderators review and clear/confirm alerts

### Season Archives
- Preserve historical season data
- Track champions, top scorers, best defenders
- Store highlight moments
- View past league statistics
