from django.core.files.uploadedfile import UploadedFile

from apps.crossings.dataclasses import PhotoUploadDTO
from core.validators import validate_image_content_type, validate_file_size


class BorderCrossingPhotoValidator:
    """
    Validates all border crossing photos:
    - File size
    - File content type
    """

    MAX_PHOTO_SIZE = 10 * 1024 * 1024  # 10 MB

    def validate(self, photo_dto: PhotoUploadDTO) -> None:
        """Validate all uploaded photos."""
        for key, photo in photo_dto.get_all_photos().items():
            self._validate_photo(photo, key)

    def _validate_photo(self, photo: UploadedFile, field_name: str) -> None:
        validate_file_size(photo, self.MAX_PHOTO_SIZE, field_name)
        validate_image_content_type(photo)
