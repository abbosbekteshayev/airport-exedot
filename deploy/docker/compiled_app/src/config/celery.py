import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'cleanup-old-messages': {
        'task': 'apps.chat.tasks.cleanup_old_messages',
        'schedule': crontab(hour='2', minute='0'),  # 2 AM daily
    },
    'cleanup-inactive-presence': {
        'task': 'apps.chat.tasks.cleanup_inactive_presence',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
}