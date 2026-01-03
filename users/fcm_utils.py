"""
Firebase Cloud Messaging (FCM) Utilities for Push Notifications
"""
from firebase_admin import messaging
from fcm_django.models import FCMDevice
import logging

logger = logging.getLogger(__name__)


def send_push_notification(user_id, title, body, data=None, image_url=None):

    """
    Send push notification to a specific user.
    
    Args:
        user_id: User ID to send notification to
        title: Notification title
        body: Notification body
        data: Optional dictionary of custom data
        image_url: Optional image URL for rich notification
    
    Returns:
        bool: True if successful
    """
    try:
        devices = FCMDevice.objects.filter(user_id=user_id, active=True)
        
        if not devices.exists():
            logger.warning(f"No active devices found for user {user_id}")
            return False
        
        # Construct notification
        notification = messaging.Notification(
            title=title,
            body=body,
            image=image_url if image_url else None
        )
        
        # Send to all user devices
        message = messaging.Message(
            notification=notification,
            data=data or {},
        )
        
        success_count = 0
        for device in devices:
            try:
                message.token = device.registration_id
                messaging.send(message)
                success_count += 1
                logger.info(f"Notification sent to device {device.id} for user {user_id}")
            except Exception as e:
                logger.error(f"Failed to send to device {device.id}: {str(e)}")
                # Mark device as inactive if token is invalid
                if "not-found" in str(e).lower() or "invalid" in str(e).lower():
                    device.active = False
                    device.save()
        
        return success_count > 0
        
    except Exception as e:
        logger.error(f"Error sending push notification: {str(e)}")
        return False


def send_bulk_notification(user_ids, title, body, data=None):
    """
    Send push notification to multiple users.
    
    Args:
        user_ids: List of user IDs
        title: Notification title
        body: Notification body
        data: Optional dictionary of custom data
    
    Returns:
        int: Number of successful sends
    """
    try:
        devices = FCMDevice.objects.filter(user_id__in=user_ids, active=True)
        
        if not devices.exists():
            logger.warning(f"No active devices found for users {user_ids}")
            return 0
        
        # Construct notification
        notification = messaging.Notification(title=title, body=body)
        
        # Collect all tokens
        tokens = [device.registration_id for device in devices]
        
        # Send multicast message
        message = messaging.MulticastMessage(
            notification=notification,
            data=data or {},
            tokens=tokens
        )
        
        response = messaging.send_multicast(message)
        logger.info(f"Sent {response.success_count} notifications successfully")
        
        # Handle failed tokens
        if response.failure_count > 0:
            failed_tokens = []
            for idx, resp in enumerate(response.responses):
                if not resp.success:
                    failed_tokens.append(tokens[idx])
                    # Mark failed devices as inactive
                    FCMDevice.objects.filter(registration_id=tokens[idx]).update(active=False)
            
            logger.warning(f"Failed to send to {len(failed_tokens)} devices")
        
        return response.success_count
        
    except Exception as e:
        logger.error(f"Error sending bulk notification: {str(e)}")
        return 0


def send_topic_notification(topic, title, body, data=None):
    """
    Send notification to a topic (all subscribed devices).
    
    Args:
        topic: Topic name (e.g., 'all_users', 'premium_users')
        title: Notification title
        body: Notification body
        data: Optional dictionary of custom data
    
    Returns:
        bool: True if successful
    """
    try:
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data=data or {},
            topic=topic
        )
        
        response = messaging.send(message)
        logger.info(f"Notification sent to topic '{topic}': {response}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending topic notification: {str(e)}")
        return False


def subscribe_to_topic(registration_tokens, topic):
    """
    Subscribe devices to a topic.
    
    Args:
        registration_tokens: List of FCM registration tokens
        topic: Topic name
    
    Returns:
        int: Number of successful subscriptions
    """
    try:
        response = messaging.subscribe_to_topic(registration_tokens, topic)
        logger.info(f"Subscribed {response.success_count} devices to topic '{topic}'")
        return response.success_count
        
    except Exception as e:
        logger.error(f"Error subscribing to topic: {str(e)}")
        return 0


def unsubscribe_from_topic(registration_tokens, topic):
    """
    Unsubscribe devices from a topic.
    
    Args:
        registration_tokens: List of FCM registration tokens
        topic: Topic name
    
    Returns:
        int: Number of successful unsubscriptions
    """
    try:
        response = messaging.unsubscribe_from_topic(registration_tokens, topic)
        logger.info(f"Unsubscribed {response.success_count} devices from topic '{topic}'")
        return response.success_count
        
    except Exception as e:
        logger.error(f"Error unsubscribing from topic: {str(e)}")
        return 0


def send_match_notification(fixture, notification_type='match_reminder'):
    """
    Send match-related notifications to players.
    
    Args:
        fixture: Fixture object
        notification_type: Type of notification (match_reminder, match_started, match_completed)
    
    Returns:
        bool: True if successful
    """
    try:
        if notification_type == 'match_reminder':
            title = "Match Reminder"
            body = f"Your match against {fixture.away_player.username if fixture.home_player else 'opponent'} starts soon!"
            data = {
                'type': 'match_reminder',
                'fixture_id': str(fixture.id),
                'match_id': fixture.match_id,
            }
            
            # Send to both players
            send_push_notification(fixture.home_player.id, title, body, data)
            send_push_notification(fixture.away_player.id, title.replace('against', 'vs'), body, data)
            
        elif notification_type == 'match_started':
            title = "Match Started"
            body = f"Match {fixture.match_id} is now live!"
            data = {
                'type': 'match_started',
                'fixture_id': str(fixture.id),
                'match_id': fixture.match_id,
            }
            
            send_push_notification(fixture.home_player.id, title, body, data)
            send_push_notification(fixture.away_player.id, title, body, data)
            
        elif notification_type == 'match_completed':
            title = "Match Completed"
            result = f"{fixture.home_score} - {fixture.away_score}"
            body = f"Match {fixture.match_id} completed: {result}"
            data = {
                'type': 'match_completed',
                'fixture_id': str(fixture.id),
                'match_id': fixture.match_id,
                'result': result,
            }
            
            send_push_notification(fixture.home_player.id, title, body, data)
            send_push_notification(fixture.away_player.id, title, body, data)
        
        return True
        
    except Exception as e:
        logger.error(f"Error sending match notification: {str(e)}")
        return False
