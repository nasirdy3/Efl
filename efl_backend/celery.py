import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'efl_backend.settings')

app = Celery('efl_backend')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

# Define periodic tasks schedule
app.conf.beat_schedule = {
    # Cleanup expired chat rooms every hour
    'cleanup-chat-rooms': {
        'task': 'chat.tasks.cleanup_expired_chat_rooms',
        'schedule': crontab(minute=0),  # Every hour at minute 0
    },
    # Delete old chat messages daily at 2 AM
    'delete-old-messages': {
        'task': 'chat.tasks.delete_old_chat_messages',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2:00 AM
    },
    # Close inactive voice sessions every 30 minutes
    'close-inactive-voice-sessions': {
        'task': 'chat.tasks.close_inactive_voice_sessions',
        'schedule': crontab(minute='*/30'),  # Every 30 minutes
    },
    # Cleanup old recordings every week
    'cleanup-old-recordings': {
        'task': 'matches.tasks.cleanup_old_recordings',
        'schedule': crontab(hour=3, minute=0, day_of_week=0),  # Sunday at 3:00 AM
    },
}


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
