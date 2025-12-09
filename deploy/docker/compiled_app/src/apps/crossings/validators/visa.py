from datetime import date
from typing import Optional

from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _

from apps.crossings.dataclasses import VisaInfoDTO
from apps.crossings.exceptions import VisaInvalidException
from apps.crossings.validators.base import BaseValidator
from core.exceptions.base import ValidationException

VisaNumberValidator = RegexValidator(
    regex=r'^[A-Z0-9-]{3,15}$',
    message=_("Noto‘g‘ri transport raqam formati."),
    code="invalid_transport_number"
)


class VisaValidator(BaseValidator):
    """
    Validates visa information.

    Responsibilities:
    - Visa number format
    - Expiry date validation
    """

    def validate(self, visa_dto: Optional[VisaInfoDTO]) -> None:
        """Validate visa DTO"""
        if not visa_dto:
            return  # Visa not required

        self._validate_expiry(visa_dto)
        self._validate_visa_number_format(visa_dto)

    def _validate_expiry(self, dto: VisaInfoDTO) -> None:
        if dto.visa_expiry_date < date.today():
            raise VisaInvalidException(
                message="Visa has expired",
                errors={
                    'visa_expiry_date': [
                        f"Visa expired on {dto.visa_expiry_date}"
                    ]
                }
            )

    def _validate_visa_number_format(self, dto: VisaInfoDTO) -> None:
        """Validate visa number format"""
        if len(dto.visa_number) < 5:  # TODO: later we can add exact format checks
            raise ValidationException(
                message="Invalid visa number",
                errors={
                    'visa_number': ["Visa number must be at least 5 characters"]
                }
            )
