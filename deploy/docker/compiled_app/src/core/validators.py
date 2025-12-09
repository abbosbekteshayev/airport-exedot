import re
from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _

from core.exceptions.base import ValidationException
from core.utils.constants import FileTypes


def phone_number_validator():
    validator = RegexValidator(regex=r'^\+?1?\d{9,15}$',
                               message=_("Phone number must be entered in the format: "
                                         "'+999999999'. Up to 15 digits allowed."))
    return validator


def validate_train_number(value):
    """
    Validate train number format.
    Examples of valid numbers: 8804, 002, 8002, AB-123, T77
    """
    pattern = r'^[A-Z0-9]{2,4}-?[0-9]{1,4}$'
    if not re.match(pattern, value):
        raise ValidationException(
            message="Invalid train number format",
            errors={'train_number': ['Enter a valid train number (e.g., 8804, 002, 8002)']}
        )

def validate_vehicle_number(value):
    pattern = r'^[A-Z0-9]+(?:[-\s][A-Z0-9]+)*$'
    if not re.match(pattern, value):
        raise ValidationException(
            message="Invalid vehicle number format",
            errors={'vehicle_number': ['Enter a valid vehicle number (e.g., 8804, 002, 8002)']}
        )

def validate_birth_date(value):
    """
    Rules:
    - Cannot be in the future
    - Cannot be more than 150 years ago
    """
    if not value:
        return

    today = date.today()

    # Cannot be in the future
    if value > today:
        raise ValidationError(
            _('Birth date cannot be in the future.'),
            code='future_birth_date'
        )

    # Cannot be more than 150 years ago
    max_age_date = today - timedelta(days=150 * 365)  # ~150 years
    if value < max_age_date:
        raise ValidationError(
            _('Birth date cannot be more than 150 years ago.'),
            code='too_old'
        )


def validate_image_content_type(file):
    if file.content_type not in FileTypes.IMAGE_CONTENT_TYPES:
        raise ValidationException(
            message="Invalid photo format",
            errors={'photo': ['Only JPEG, PNG formats are supported']}
        )


def validate_file_size(file, max_size: int, field_name: str):
    if file.size > max_size:
        max_size_mb = max_size / (1024 * 1024)
        raise ValidationException(
            message="Photo size exceeds limit",
            errors={field_name: [f'File size must be less than {max_size_mb}MB']}
        )

def validate_login(value: str):
    """
    Login validator:
    - At least 3 characters long
    - May contain Latin letters and numbers
    - No spaces or special symbols allowed
    """
    if len(value) < 3:
        raise ValidationError(_("Login must be at least 3 characters long."))

    if not re.match(r'^[A-Za-z0-9]+$', value):
        raise ValidationError(_("Login may only contain Latin letters and numbers."))


def validate_password(value: str):
    """
    Password validator:
    - At least 6 characters long
    - Must contain at least one letter and one number
    """
    if len(value) < 6:
        raise ValidationError(_("Password must be at least 6 characters long."))

    if not re.search(r'[A-Za-z]', value):
        raise ValidationError(_("Password must contain at least one letter."))

    if not re.search(r'\d', value):
        raise ValidationError(_("Password must contain at least one number."))