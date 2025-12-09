from .base import *  # noqa
import os

# Use SQLite for testing
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Disable password hashing for faster tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Disable logging
import logging
logging.disable(logging.CRITICAL)

# Disable cache for tests
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}

# Use simple file system storage for tests
DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'
MEDIA_ROOT = os.path.join(BASE_DIR, 'test_media')

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}

# Mock S3 settings to avoid boto3 dependency
MINIO_MEDIA_BUCKET = 'test-media'
MINIO_PASSPORT_IMAGES_BUCKET = 'test-passport-images'
MINIO_DOCUMENTS_BUCKET = 'test-documents'
MINIO_PRIVATE_BUCKET = 'test-private'
