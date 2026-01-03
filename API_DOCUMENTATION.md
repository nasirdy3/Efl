# EFL REST API Documentation

Complete API reference for the eFootball League mobile app integration.

## Base URL
```
http://localhost:5000/api/
```

## Authentication

All endpoints except registration and login require token authentication.

### Headers
```http
Authorization: Token <your-token-here>
Content-Type: application/json
```

---

## Authentication Endpoints

### Register
`POST /api/auth/register/`

Register a new user account.

**Request Body:**
```json
{
  "username": "player123",
  "email": "player@example.com",
  "password": "secure_password",
  "password_confirm": "secure_password",
  "first_name": "John",
  "last_name": "Doe",
  "role": "player",
  "team_name": "FC Thunder",
  "device": "PS5",
  "region": "North America",
  "favorite_club": "Real Madrid",
  "phone_number": "+1234567890"
}
```

**Response:**
```json
{
  "user": { /* user object */ },
  "token": "abc123...",
  "message": "Registration successful - pending admin approval"
}
```

### Login
`POST /api/auth/login/`

Login to get authentication token.

**Request Body:**
```json
{
  "username": "player123",
  "password": "secure_password"
}
```

**Response:**
```json
{
  "user": { /* user object */ },
  "token": "abc123..."
}
```

### Logout
`POST /api/auth/logout/`

Logout and invalidate token.

**Response:**
```json
{
  "message": "Logged out successfully"
}
```

### Get Profile
`GET /api/auth/profile/`

Get current user's full profile.

**Response:**
```json
{
  "id": 1,
  "username": "player123",
  "email": "player@example.com",
  "role": "player",
  "approval_status": "approved",
  "wins": 15,
  "draws": 5,
  "losses": 3,
  "badges": [/* badge objects */],
  // ... more fields
}
```

---

## User Endpoints

### List Users
`GET /api/users/`

Get list of all users (paginated).

**Query Parameters:**
- `search` - Search by username, team_name, or region
- `ordering` - Order by: wins, points, fair_play_score, created_at

### Get User
`GET /api/users/{id}/`

Get specific user details.

### Get User Profile
`GET /api/users/{id}/profile/`

Get full user profile with badges.

### Leaderboard
`GET /api/users/leaderboard/`

Get top 50 players ranked by wins and points.

### Online Users
`GET /api/users/online/`

Get currently online users.

---

## League Endpoints

### List Seasons
`GET /api/leagues/seasons/`

Get all seasons.

### Current Season
`GET /api/leagues/seasons/current/`

Get the active season.

### List Competitions
`GET /api/leagues/competitions/`

Get all competitions.

**Query Parameters:**
- `is_active` - Filter by active status (true/false)
- `registration_open` - Filter by registration status (true/false)
- `type` - Filter by type: league, cup, tournament
- `season` - Filter by season ID

### Get Competition
`GET /api/leagues/competitions/{id}/`

Get specific competition details.

### Competition Divisions
`GET /api/leagues/competitions/{id}/divisions/`

Get all divisions in a competition.

### Competition Standings
`GET /api/leagues/competitions/{id}/standings/`

Get standings for all divisions in a competition.

### Division Standings
`GET /api/leagues/divisions/{id}/standings/`

Get leaderboard for specific division.

### Get Leaderboard
`GET /api/leagues/standings/leaderboard/?division={division_id}`

Get formatted leaderboard for a division.

### List Trophies
`GET /api/leagues/trophies/`

Get trophy cabinet.

**Query Parameters:**
- `player` - Filter by player ID
- `season` - Filter by season ID

---

## Match Endpoints

### List Fixtures
`GET /api/matches/fixtures/`

Get all fixtures.

**Query Parameters:**
- `status` - Filter by: scheduled, live, completed, postponed, cancelled
- `competition` - Filter by competition ID
- `division` - Filter by division ID
- `player` - Filter by player ID (home or away)
- `date` - Filter by date (YYYY-MM-DD)

### Get Fixture
`GET /api/matches/fixtures/{id}/`

Get detailed fixture information.

### Upcoming Matches
`GET /api/matches/fixtures/upcoming/`

Get next 20 upcoming matches.

### Live Matches
`GET /api/matches/fixtures/live/`

Get all currently live matches.

### Recent Matches
`GET /api/matches/fixtures/recent/`

Get last 20 completed matches.

### Start Match
`POST /api/matches/fixtures/{id}/start_match/`

Mark match as started (changes status to 'live').

### End Match
`POST /api/matches/fixtures/{id}/end_match/`

Mark match as completed.

### List Match Recordings
`GET /api/matches/recordings/`

Get all match recordings.

**Query Parameters:**
- `highlight` - Filter highlights (true/false)
- `public` - Filter public recordings (true/false)

### Get Highlights
`GET /api/matches/recordings/highlights/`

Get top 20 highlight reels.

### Increment Views
`POST /api/matches/recordings/{id}/increment_views/`

Increment view count for a recording.

### List Goals
`GET /api/matches/goals/`

Get all goals.

**Query Parameters:**
- `fixture` - Filter by fixture ID
- `player` - Filter by player ID

---

## Chat Endpoints

### List Chat Rooms
`GET /api/chat/rooms/`

Get all chat rooms.

**Query Parameters:**
- `is_active` - Filter by active status (true/false)
- `type` - Filter by type: pre_match, live_match, post_match, general
- `fixture` - Filter by fixture ID

### Create Chat Room
`POST /api/chat/rooms/`

Create a new chat room.

**Request Body:**
```json
{
  "name": "Match #123 Chat",
  "room_type": "live_match",
  "fixture": 123,
  "is_active": true,
  "is_moderated": true
}
```

### List Messages
`GET /api/chat/messages/`

Get chat messages.

**Query Parameters:**
- `room` - Filter by room ID

### Send Message
`POST /api/chat/messages/`

Send a chat message.

**Request Body:**
```json
{
  "room": 1,
  "content": "Great match!",
  "message_type": "text"
}
```

### Delete Message
`POST /api/chat/messages/{id}/delete_message/`

Delete a message (own messages or admin).

### List Voice Sessions
`GET /api/chat/voice/`

Get voice sessions.

**Query Parameters:**
- `is_active` - Filter by active status (true/false)
- `fixture` - Filter by fixture ID

### Join Voice Session
`POST /api/chat/voice/{id}/join/`

Join a voice session.

### Leave Voice Session
`POST /api/chat/voice/{id}/leave/`

Leave a voice session.

### End Voice Session
`POST /api/chat/voice/{id}/end_session/`

End a voice session (staff only).

---

## Notifications

### List Notifications
`GET /api/notifications/`

Get user's notifications (newest first).

### Mark All Read
`POST /api/notifications/mark_all_read/`

Mark all notifications as read.

### Mark Read
`POST /api/notifications/{id}/mark_read/`

Mark specific notification as read.

---

## Response Codes

- `200 OK` - Success
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Permission denied
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## Pagination

List endpoints return paginated results:

```json
{
  "count": 100,
  "next": "http://localhost:5000/api/users/?page=2",
  "previous": null,
  "results": [ /* array of objects */ ]
}
```

---

## Example: Flutter Integration

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';

class EFLApi {
  static const String baseUrl = 'http://your-server:5000/api';
  String? authToken;

  // Login
  Future<void> login(String username, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login/'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'username': username,
        'password': password,
      }),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      authToken = data['token'];
    }
  }

  // Get upcoming matches
  Future<List<dynamic>> getUpcomingMatches() async {
    final response = await http.get(
      Uri.parse('$baseUrl/matches/fixtures/upcoming/'),
      headers: {
        'Authorization': 'Token $authToken',
      },
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    }
    return [];
  }

  // Send chat message
  Future<void> sendMessage(int roomId, String content) async {
    await http.post(
      Uri.parse('$baseUrl/chat/messages/'),
      headers: {
        'Authorization': 'Token $authToken',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        'room': roomId,
        'content': content,
        'message_type': 'text',
      }),
    );
  }
}
```

---

## Testing

You can test the API using curl:

```bash
# Register
curl -X POST http://localhost:5000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testplayer",
    "email": "test@example.com",
    "password": "testpass123",
    "password_confirm": "testpass123",
    "role": "player",
    "team_name": "Test FC"
  }'

# Login
curl -X POST http://localhost:5000/api/auth/login/ \
  -H "Content-Type": application/json" \
  -d '{"username": "testplayer", "password": "testpass123"}'

# Get upcoming matches (replace TOKEN)
curl http://localhost:5000/api/matches/fixtures/upcoming/ \
  -H "Authorization: Token YOUR_TOKEN_HERE"
```

---

## Need Help?

For questions or issues, check the admin panel at `/admin/` or contact the development team.
