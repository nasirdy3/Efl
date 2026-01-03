import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone
from .models import ChatRoom, ChatMessage, VoiceSession
from users.models import User


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        
        if not user or not user.is_authenticated:
            await self.close()
            return
        
        self.user = user
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': f'Welcome {self.user.username}!',
            'user_id': self.user.id,
            'username': self.user.username
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        user = self.scope.get('user')
        
        if not user or not user.is_authenticated:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Authentication required'
            }))
            return
        
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type', 'chat_message')
        
        if message_type == 'chat_message':
            content = text_data_json.get('content', '')
            msg_type = text_data_json.get('message_type', 'text')
            
            if not content:
                return
            
            message = await self.save_message(user.id, content, msg_type)
            
            if message:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat_message',
                        'message': content,
                        'username': user.username,
                        'user_id': user.id,
                        'message_type': msg_type,
                        'message_id': message.id,
                        'timestamp': timezone.now().isoformat()
                    }
                )
        
        elif message_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'user_typing',
                    'username': user.username,
                    'user_id': user.id
                }
            )
        
        elif message_type == 'delete_message':
            message_id = text_data_json.get('message_id')
            
            if not message_id:
                return
            
            deleted = await self.delete_message(message_id, user.id)
            
            if deleted:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'message_deleted',
                        'message_id': message_id
                    }
                )
            else:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': 'Permission denied or message not found'
                }))
    
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': event['message'],
            'username': event['username'],
            'user_id': event['user_id'],
            'message_type': event['message_type'],
            'message_id': event.get('message_id'),
            'timestamp': event['timestamp']
        }))
    
    async def user_typing(self, event):
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'username': event['username'],
            'user_id': event['user_id']
        }))
    
    async def message_deleted(self, event):
        await self.send(text_data=json.dumps({
            'type': 'message_deleted',
            'message_id': event['message_id']
        }))
    
    @database_sync_to_async
    def save_message(self, user_id, content, msg_type):
        try:
            room = ChatRoom.objects.get(id=self.room_id)
            user = User.objects.get(id=user_id)
            
            message = ChatMessage.objects.create(
                room=room,
                user=user,
                content=content,
                message_type=msg_type
            )
            return message
        except Exception as e:
            print(f"Error saving message: {e}")
            return None
    
    @database_sync_to_async
    def delete_message(self, message_id, user_id):
        try:
            message = ChatMessage.objects.get(id=message_id)
            user = User.objects.get(id=user_id)
            
            if message.user.id == user_id or user.is_staff:
                message.is_deleted = True
                message.deleted_by = user
                message.save()
                return True
            return False
        except Exception as e:
            print(f"Error deleting message: {e}")
            return False


class MatchLiveConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        
        if not user or not user.is_authenticated:
            await self.close()
            return
        
        self.user = user
        self.fixture_id = self.scope['url_route']['kwargs']['fixture_id']
        self.room_group_name = f'match_{self.fixture_id}'
        
        is_authorized = await self.check_match_authorization(user.id)
        
        if not is_authorized:
            await self.close()
            return
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        fixture_data = await self.get_fixture_data()
        
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'fixture': fixture_data
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        user = self.scope.get('user')
        
        if not user or not user.is_authenticated:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Authentication required'
            }))
            return
        
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type')
        
        if message_type == 'score_update':
            can_update = await self.can_update_match(user.id)
            if not can_update:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': 'Permission denied: Only players in this match can update scores'
                }))
                return
            
            home_score = text_data_json.get('home_score')
            away_score = text_data_json.get('away_score')
            
            if home_score is not None and away_score is not None:
                await self.update_score(home_score, away_score, user.id)
                
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'score_update',
                        'home_score': home_score,
                        'away_score': away_score,
                        'updated_by': user.username
                    }
                )
        
        elif message_type == 'match_event':
            can_update = await self.can_update_match(user.id)
            if not can_update:
                return
            
            event_data = text_data_json.get('event')
            
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'match_event',
                    'event': event_data,
                    'user': user.username
                }
            )
        
        elif message_type == 'status_change':
            can_update = await self.can_update_match(user.id)
            if not can_update:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': 'Permission denied'
                }))
                return
            
            new_status = text_data_json.get('status')
            await self.update_status(new_status, user.id)
            
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'status_change',
                    'status': new_status
                }
            )
    
    async def score_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'score_update',
            'home_score': event['home_score'],
            'away_score': event['away_score'],
            'updated_by': event.get('updated_by')
        }))
    
    async def match_event(self, event):
        await self.send(text_data=json.dumps({
            'type': 'match_event',
            'event': event['event'],
            'user': event.get('user')
        }))
    
    async def status_change(self, event):
        await self.send(text_data=json.dumps({
            'type': 'status_change',
            'status': event['status']
        }))
    
    @database_sync_to_async
    def check_match_authorization(self, user_id):
        from matches.models import Fixture
        try:
            fixture = Fixture.objects.get(id=self.fixture_id)
            return (
                fixture.home_player.id == user_id or
                fixture.away_player.id == user_id or
                User.objects.get(id=user_id).is_staff
            )
        except Exception:
            return False
    
    @database_sync_to_async
    def can_update_match(self, user_id):
        from matches.models import Fixture
        try:
            fixture = Fixture.objects.get(id=self.fixture_id)
            user = User.objects.get(id=user_id)
            return (
                fixture.home_player.id == user_id or
                fixture.away_player.id == user_id or
                user.is_staff
            )
        except Exception:
            return False
    
    @database_sync_to_async
    def get_fixture_data(self):
        from matches.models import Fixture
        try:
            fixture = Fixture.objects.select_related(
                'home_player', 'away_player', 'competition'
            ).get(id=self.fixture_id)
            
            return {
                'id': fixture.id,
                'match_id': fixture.match_id,
                'home_player': fixture.home_player.username,
                'away_player': fixture.away_player.username,
                'home_score': fixture.home_score,
                'away_score': fixture.away_score,
                'status': fixture.status,
                'competition': fixture.competition.name
            }
        except Exception:
            return {}
    
    @database_sync_to_async
    def update_score(self, home_score, away_score, user_id):
        from matches.models import Fixture
        try:
            fixture = Fixture.objects.get(id=self.fixture_id)
            
            if fixture.home_player.id == user_id or fixture.away_player.id == user_id or User.objects.get(id=user_id).is_staff:
                fixture.home_score = home_score
                fixture.away_score = away_score
                fixture.save()
                return True
            return False
        except Exception as e:
            print(f"Error updating score: {e}")
            return False
    
    @database_sync_to_async
    def update_status(self, new_status, user_id):
        from matches.models import Fixture
        try:
            fixture = Fixture.objects.get(id=self.fixture_id)
            user = User.objects.get(id=user_id)
            
            if fixture.home_player.id == user_id or fixture.away_player.id == user_id or user.is_staff:
                fixture.status = new_status
                
                if new_status == 'ongoing' and not fixture.actual_start_time:
                    fixture.actual_start_time = timezone.now()
                elif new_status == 'completed' and not fixture.actual_end_time:
                    fixture.actual_end_time = timezone.now()
                
                fixture.save()
                return True
            return False
        except Exception as e:
            print(f"Error updating status: {e}")
            return False


class VoiceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        
        if not user or not user.is_authenticated:
            await self.close()
            return
        
        self.user = user
        self.session_id = self.scope['url_route']['kwargs']['session_id']
        self.room_group_name = f'voice_{self.session_id}'
        
        is_authorized = await self.check_voice_authorization(user.id)
        
        if not is_authorized:
            await self.close()
            return
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        await self.add_participant(user.id)
        
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'user_id': user.id,
            'username': user.username
        }))
    
    async def disconnect(self, close_code):
        await self.remove_participant(self.user.id)
        
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        user = self.scope.get('user')
        
        if not user or not user.is_authenticated:
            return
        
        text_data_json = json.loads(text_data)
        
        text_data_json['from_user_id'] = user.id
        text_data_json['from_username'] = user.username
        
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'voice_signal',
                'signal': text_data_json,
                'from_user': user.username
            }
        )
    
    async def voice_signal(self, event):
        await self.send(text_data=json.dumps(event['signal']))
    
    @database_sync_to_async
    def check_voice_authorization(self, user_id):
        try:
            session = VoiceSession.objects.select_related('fixture').get(id=self.session_id)
            
            if not session.is_active:
                return False
            
            user = User.objects.get(id=user_id)
            return (
                session.fixture.home_player.id == user_id or
                session.fixture.away_player.id == user_id or
                user.is_staff
            )
        except Exception:
            return False
    
    @database_sync_to_async
    def add_participant(self, user_id):
        try:
            session = VoiceSession.objects.get(id=self.session_id)
            user = User.objects.get(id=user_id)
            session.participants.add(user)
        except Exception as e:
            print(f"Error adding participant: {e}")
    
    @database_sync_to_async
    def remove_participant(self, user_id):
        try:
            session = VoiceSession.objects.get(id=self.session_id)
            user = User.objects.get(id=user_id)
            session.participants.remove(user)
        except Exception as e:
            print(f"Error removing participant: {e}")
