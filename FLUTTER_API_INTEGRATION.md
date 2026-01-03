# 🎮 EFL Flutter App - API Integration Guide

## Overview

This comprehensive guide explains how to connect the EFL Flutter mobile app to the Django REST API backend. The EFL platform provides a **private, secure API** that is hidden from the web interface but accessible to the Flutter app for full functionality.

---

## 🔐 API Architecture

### API Privacy
- The API is **NOT** publicly exposed through the web UI
- API endpoints are located at `/api/v1/`
- Authentication is required for all protected endpoints
- The web frontend uses Django templates (server-side rendering)
- The Flutter app uses REST API for all data operations

### Base URL Structure

```
Development: https://<your-repl-name>.<your-username>.repl.co/api/v1/
Production: https://your-custom-domain.com/api/v1/
```

---

## 📡 Available API Endpoints

### Authentication Endpoints

#### Register User
```
POST /api/v1/auth/register/
```
**Request Body:**
```json
{
  "username": "player123",
  "email": "player@example.com",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!",
  "team_name": "FC Barcelona",
  "device": "Android",
  "region": "North America",
  "favorite_club": "Barcelona"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "username": "player123",
    "email": "player@example.com",
    "role": "fan",
    "approval_status": "pending",
    "team_name": "FC Barcelona",
    "level": 1,
    "xp": 0,
    "fan_score": 0
  },
  "token": "a1b2c3d4e5f6g7h8i9j0..."
}
```

#### Login
```
POST /api/v1/auth/login/
```
**Request Body:**
```json
{
  "username": "player123",
  "password": "SecurePass123!"
}
```

**Response:**
```json
{
  "token": "a1b2c3d4e5f6g7h8i9j0...",
  "user": {
    "id": 1,
    "username": "player123",
    "role": "fan",
    "level": 5,
    "xp": 450
  }
}
```

#### Apply as Player
```
POST /api/v1/auth/apply-as-player/
```
**Headers:** `Authorization: Token <your-token>`

**Request Body:**
```json
{
  "competition_id": 1
}
```

**Response:**
```json
{
  "message": "Application submitted successfully",
  "status": "pending"
}
```

---

### User Endpoints

#### Get User Profile
```
GET /api/v1/users/me/
```
**Headers:** `Authorization: Token <your-token>`

**Response:**
```json
{
  "id": 1,
  "username": "player123",
  "email": "player@example.com",
  "role": "player",
  "approval_status": "approved",
  "avatar": "https://cloudinary.com/...",
  "bio": "Professional eFootball player",
  "team_name": "FC Barcelona",
  "level": 5,
  "xp": 450,
  "fan_score": 120,
  "wins": 15,
  "draws": 5,
  "losses": 3,
  "goals_for": 45,
  "goals_against": 20,
  "fair_play_score": 98,
  "badges": [...],
  "achievements": [...]
}
```

#### Update User Profile
```
PATCH /api/v1/users/me/
```
**Headers:** `Authorization: Token <your-token>`

**Request Body:**
```json
{
  "bio": "Updated bio",
  "avatar": "<base64-image-data>"
}
```

#### Get User Stats
```
GET /api/v1/users/{id}/stats/
```

#### Get User Achievements
```
GET /api/v1/users/me/achievements/
```

#### Get Fan Leaderboard
```
GET /api/v1/users/fan-leaderboard/
```
**Query Parameters:**
- `limit` (optional): Number of results, default 10

---

### Competition/League Endpoints

#### List All Competitions
```
GET /api/v1/competitions/
```
**Query Parameters:**
- `season`: Filter by season ID
- `is_active`: Filter active competitions (true/false)
- `competition_type`: league, cup, tournament, super_cup
- `player_application_portal_open`: Filter by portal status

**Response:**
```json
{
  "count": 3,
  "results": [
    {
      "id": 1,
      "name": "EFL Champions League Season 1",
      "slug": "efl-champions-league-s1",
      "competition_type": "league",
      "format": "round_robin",
      "season": {...},
      "max_participants": 20,
      "current_participants_count": 15,
      "player_application_portal_open": true,
      "registration_open": true,
      "start_date": "2025-11-01",
      "end_date": "2026-02-28",
      "logo": "https://cloudinary.com/..."
    }
  ]
}
```

#### Get Competition Details
```
GET /api/v1/competitions/{id}/
```

#### Get Competition Standings
```
GET /api/v1/competitions/{id}/standings/
```

**Response:**
```json
{
  "divisions": [
    {
      "id": 1,
      "name": "Division 1",
      "standings": [
        {
          "position": 1,
          "player": {...},
          "played": 10,
          "wins": 8,
          "draws": 1,
          "losses": 1,
          "goals_for": 25,
          "goals_against": 8,
          "goal_difference": 17,
          "points": 25,
          "form": "WWDWW"
        }
      ]
    }
  ]
}
```

---

### Match Endpoints

#### List Fixtures
```
GET /api/v1/fixtures/
```
**Query Parameters:**
- `competition`: Filter by competition ID
- `status`: scheduled, ongoing, completed, cancelled
- `player`: Filter by player ID
- `date_from`: Filter from date (YYYY-MM-DD)
- `date_to`: Filter to date (YYYY-MM-DD)

#### Get Match Details
```
GET /api/v1/fixtures/{id}/
```

**Response:**
```json
{
  "id": 1,
  "match_id": "EFL-CL-2025-001",
  "competition": {...},
  "home_player": {...},
  "away_player": {...},
  "scheduled_time": "2025-11-05T18:00:00Z",
  "home_score": 3,
  "away_score": 2,
  "status": "completed",
  "stats": {...},
  "goals": [...],
  "recording": {...},
  "mvp_votes": [...],
  "predictions": [...]
}
```

#### Submit Match Result (Players Only)
```
POST /api/v1/fixtures/{id}/submit-result/
```
**Headers:** `Authorization: Token <your-token>`

**Request Body:**
```json
{
  "home_score": 3,
  "away_score": 2,
  "goals": [
    {"player_id": 1, "minute": 15},
    {"player_id": 1, "minute": 34},
    {"player_id": 2, "minute": 56},
    {"player_id": 1, "minute": 78, "is_penalty": true},
    {"player_id": 2, "minute": 89}
  ]
}
```

#### Upload Match Recording
```
POST /api/v1/fixtures/{id}/upload-recording/
```
**Headers:** `Authorization: Token <your-token>`

**Request Body (multipart/form-data):**
- `video_file`: Video file (mp4, mov)
- `quality`: 720p, 1080p, 1440p
- `duration`: Duration in seconds

**Note:** The Flutter app should upload directly to Cloudinary and then send the public URL to this endpoint.

#### Get Live Matches
```
GET /api/v1/fixtures/live/
```

#### Get Upcoming Fixtures
```
GET /api/v1/fixtures/upcoming/
```

---

### Fan Zone Endpoints

#### List Polls
```
GET /api/v1/fan-zone/polls/
```

#### Vote on Poll
```
POST /api/v1/fan-zone/polls/{id}/vote/
```
**Headers:** `Authorization: Token <your-token>`

**Request Body:**
```json
{
  "option_id": 2
}
```

#### Make Match Prediction
```
POST /api/v1/fan-zone/predictions/
```
**Headers:** `Authorization: Token <your-token>`

**Request Body:**
```json
{
  "fixture_id": 5,
  "prediction": "home_win",
  "predicted_home_score": 3,
  "predicted_away_score": 1,
  "confidence_level": 75
}
```

#### Vote for MVP
```
POST /api/v1/fan-zone/mvp-vote/
```
**Headers:** `Authorization: Token <your-token>`

**Request Body:**
```json
{
  "fixture_id": 5,
  "voted_player_id": 12
}
```

#### Get Prediction Leaderboard
```
GET /api/v1/fan-zone/prediction-leaderboard/
```

---

### Highlights & Media Endpoints

#### Get Highlights
```
GET /api/v1/highlights/
```
**Query Parameters:**
- `competition`: Filter by competition
- `player`: Filter by player
- `is_verified`: true/false

#### Get Match Recordings
```
GET /api/v1/fixtures/{id}/recordings/
```

---

### Season Archive Endpoints

#### Get Season Archives
```
GET /api/v1/archives/
```

#### Get Archive Details
```
GET /api/v1/archives/{season_id}/
```

**Response:**
```json
{
  "season": {...},
  "champion_player": {...},
  "total_matches": 156,
  "total_goals": 487,
  "top_scorer": {...},
  "top_scorer_goals": 34,
  "best_defense_player": {...},
  "most_active_fan": {...},
  "highlight_moments": "...",
  "archived_at": "2026-03-01T00:00:00Z"
}
```

---

### Notifications Endpoints

#### Get User Notifications
```
GET /api/v1/notifications/
```
**Headers:** `Authorization: Token <your-token>`

#### Mark Notification as Read
```
POST /api/v1/notifications/{id}/mark-read/
```

---

## 🔌 WebSocket Endpoints

### Real-Time Chat
```
ws://<domain>/ws/chat/<room_id>/
```

**Messages Format:**
```json
{
  "type": "chat_message",
  "message": "Hello everyone!",
  "user": "player123"
}
```

### Live Match Updates
```
ws://<domain>/ws/match/<fixture_id>/
```

**Messages Format:**
```json
{
  "type": "score_update",
  "home_score": 2,
  "away_score": 1,
  "minute": 45
}
```

### Voice Chat Signaling
```
ws://<domain>/ws/voice/<session_id>/
```

---

## 🛠️ Flutter Integration Setup

### 1. Install Dependencies

Add to `pubspec.yaml`:
```yaml
dependencies:
  flutter:
    sdk: flutter
  http: ^1.1.0
  dio: ^5.3.0
  web_socket_channel: ^2.4.0
  flutter_secure_storage: ^9.0.0
  provider: ^6.1.0
  cloudinary_sdk: ^4.0.0
  agora_rtc_engine: ^6.2.0  # For voice chat
  screen_recorder: ^1.0.0   # For match recording
```

### 2. Create API Service

```dart
// lib/services/api_service.dart
import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class ApiService {
  static const String baseUrl = 'https://your-repl.repl.co/api/v1';
  final Dio _dio = Dio();
  final FlutterSecureStorage _storage = FlutterSecureStorage();

  ApiService() {
    _dio.options.baseUrl = baseUrl;
    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) async {
        final token = await _storage.read(key: 'auth_token');
        if (token != null) {
          options.headers['Authorization'] = 'Token $token';
        }
        return handler.next(options);
      },
    ));
  }

  Future<Response> login(String username, String password) async {
    return await _dio.post('/auth/login/', data: {
      'username': username,
      'password': password,
    });
  }

  Future<Response> getCompetitions() async {
    return await _dio.get('/competitions/');
  }

  Future<Response> getLiveMatches() async {
    return await _dio.get('/fixtures/live/');
  }

  // Add more methods as needed
}
```

### 3. Authentication Flow

```dart
// lib/providers/auth_provider.dart
import 'package:flutter/material.dart';
import '../services/api_service.dart';

class AuthProvider extends ChangeNotifier {
  final ApiService _api = ApiService();
  bool _isAuthenticated = false;
  Map<String, dynamic>? _user;

  bool get isAuthenticated => _isAuthenticated;
  Map<String, dynamic>? get user => _user;

  Future<bool> login(String username, String password) async {
    try {
      final response = await _api.login(username, password);
      _user = response.data['user'];
      _isAuthenticated = true;
      notifyListeners();
      return true;
    } catch (e) {
      return false;
    }
  }
}
```

### 4. WebSocket Integration

```dart
// lib/services/websocket_service.dart
import 'package:web_socket_channel/web_socket_channel.dart';

class WebSocketService {
  WebSocketChannel? _channel;

  void connectToMatch(int fixtureId) {
    _channel = WebSocketChannel.connect(
      Uri.parse('ws://your-repl.repl.co/ws/match/$fixtureId/'),
    );

    _channel!.stream.listen((message) {
      // Handle live match updates
      print('Match update: $message');
    });
  }

  void sendMessage(Map<String, dynamic> message) {
    _channel?.sink.add(jsonEncode(message));
  }

  void disconnect() {
    _channel?.sink.close();
  }
}
```

### 5. Match Recording (Background)

```dart
// lib/services/match_recorder.dart
import 'package:screen_recorder/screen_recorder.dart';

class MatchRecorder {
  final ScreenRecorder _recorder = ScreenRecorder();

  Future<void> startRecording() async {
    // Request permissions
    await _recorder.requestPermissions();
    
    // Start recording WITHOUT overlay (important for eFootball detection)
    await _recorder.startRecording(
      showOverlay: false,  // Critical: no overlay
      recordAudio: true,
      recordMicrophone: true,
    );
  }

  Future<String?> stopRecording() async {
    final filePath = await _recorder.stopRecording();
    return filePath;
  }

  Future<void> uploadToCloudinary(String filePath) async {
    // Upload logic here
  }
}
```

---

## 🔒 Security Best Practices

### 1. Token Storage
- Use `flutter_secure_storage` to store authentication tokens
- Never store tokens in plain text or SharedPreferences
- Refresh tokens regularly

### 2. API Key Management
```dart
// lib/config/api_config.dart
class ApiConfig {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://your-repl.repl.co/api/v1',
  );
  
  static const String cloudinaryCloudName = String.fromEnvironment('CLOUDINARY_CLOUD_NAME');
  static const String cloudinaryApiKey = String.fromEnvironment('CLOUDINARY_API_KEY');
}
```

### 3. SSL Pinning (Production)
```dart
_dio.httpClientAdapter = IOHttpClientAdapter(
  createHttpClient: () {
    final client = HttpClient();
    client.badCertificateCallback = (cert, host, port) => false;
    return client;
  },
);
```

---

## 📱 Voice Chat Integration

### Using Agora for Voice Communication

```dart
// lib/services/voice_chat_service.dart
import 'package:agora_rtc_engine/agora_rtc_engine.dart';

class VoiceChatService {
  late RtcEngine _engine;

  Future<void> initializeAgora() async {
    _engine = createAgoraRtcEngine();
    await _engine.initialize(RtcEngineContext(
      appId: 'YOUR_AGORA_APP_ID',
    ));

    _engine.registerEventHandler(RtcEngineEventHandler(
      onJoinChannelSuccess: (connection, elapsed) {
        print('Joined voice channel');
      },
      onUserJoined: (connection, remoteUid, elapsed) {
        print('User $remoteUid joined');
      },
    ));
  }

  Future<void> joinChannel(String channelName, String token) async {
    await _engine.joinChannel(
      token: token,
      channelId: channelName,
      uid: 0,
      options: ChannelMediaOptions(),
    );
  }

  Future<void> leaveChannel() async {
    await _engine.leaveChannel();
  }
}
```

---

## 🎯 Error Handling

### Standard Error Responses

```json
{
  "error": "Authentication failed",
  "detail": "Invalid username or password",
  "code": "AUTH_ERROR"
}
```

### HTTP Status Codes
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `500`: Server Error

---

## 🧪 Testing

### Test API Connectivity

```dart
Future<void> testApiConnection() async {
  try {
    final response = await dio.get('$baseUrl/health/');
    print('API is reachable: ${response.statusCode}');
  } catch (e) {
    print('API connection failed: $e');
  }
}
```

---

## 📊 Rate Limiting

- Authentication endpoints: 5 requests per minute
- Read endpoints: 100 requests per minute
- Write endpoints: 30 requests per minute

---

## 🚀 Production Deployment

### 1. Update Base URL
Replace development URL with production domain in `api_config.dart`

### 2. Enable HTTPS
Ensure all API calls use HTTPS in production

### 3. Implement Logging
Use services like Sentry for error tracking

### 4. Add Analytics
Integrate Firebase Analytics for user tracking

---

## 📞 Support

For issues or questions:
- Check API documentation at `/api/v1/docs/`
- Review Django logs in development
- Contact admin at support@efl-platform.com

---

## 🎮 Happy Coding!

Build an amazing eFootball gaming experience with EFL!
