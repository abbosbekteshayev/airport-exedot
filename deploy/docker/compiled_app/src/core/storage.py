from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage


class MinIOMediaStorage(S3Boto3Storage):
    """
    Storage for general media files (avatars, profile images, etc.)
    Use case: User uploads, general media
    """
    bucket_name = settings.MINIO_MEDIA_BUCKET
    file_overwrite = False  # Don't overwrite existing files
    custom_domain = False  # Use presigned URLs, not direct URLs


class MinIOPassportStorage(S3Boto3Storage):
    """
    Storage for passport scanned images (SENSITIVE DATA!)
    Use case: Border crossing passport scans

    Why separate bucket?
    - Enhanced security for sensitive documents
    - Shorter URL expiry (10 min vs 1 hour)
    - Easier to set strict access policies
    - Compliance with data protection regulations
    """
    bucket_name = settings.MINIO_PASSPORT_IMAGES_BUCKET
    file_overwrite = False
    custom_domain = False
    querystring_expire = 600


class MinIODocumentStorage(S3Boto3Storage):
    """
    Storage for documents (PDFs, Word, Excel files)
    Use case: Reports, forms, official documents
    """
    bucket_name = settings.MINIO_DOCUMENTS_BUCKET
    file_overwrite = False
    custom_domain = False


class MinIOPrivateStorage(S3Boto3Storage):
    """
    Storage for internal/private files (backups, logs, etc.)
    Use case: System files, backups, internal data
    """
    bucket_name = settings.MINIO_PRIVATE_BUCKET
    file_overwrite = False
    custom_domain = False
    querystring_expire = 300  # 5 minutes only!


def get_storage_by_category(category: str):
    """
    Returns appropriate storage class based on file category.
    Returns:
        Storage instance for the appropriate bucket
    Example:
        storage = get_storage_by_category(FileCategories.PASSPORT_IMAGE)
    """
    from core.utils.constants import FileCategories

    storage_map = {
        FileCategories.PASSPORT_IMAGE: MinIOPassportStorage(),
        FileCategories.DOCUMENT: MinIOMediaStorage(),
        FileCategories.PRIVATE: MinIOMediaStorage(),
        FileCategories.MEDIA: MinIOMediaStorage(),
    }

    return storage_map.get(category, MinIOMediaStorage())