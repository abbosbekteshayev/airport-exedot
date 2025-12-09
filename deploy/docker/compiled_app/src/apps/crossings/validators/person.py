from datetime import date
from typing import Dict, Callable, Optional

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.crossings.dataclasses import (
    PersonInfoDTO
)
from apps.crossings.exceptions import (
    DocumentExpiredException
)
from apps.crossings.validators.base import BaseValidator
from core.exceptions.base import ValidationException
from core.utils.constants import DocumentTypes


class PersonValidator(BaseValidator):
    """
    - Personal data validation
    - Document validation
    - Birth date validation
    """

    def validate(self, person_dto: PersonInfoDTO) -> None:
        self._validate_document(person_dto)
        self._validate_birth_date(person_dto)
        self._validate_pin(person_dto)

    @staticmethod
    def _validate_document(dto: PersonInfoDTO) -> None:
        if dto.document_expiry and dto.document_expiry < date.today():
            raise DocumentExpiredException(
                document_number=dto.document_number,
                expiry_date=dto.document_expiry
            )

    @staticmethod
    def _validate_birth_date(dto: PersonInfoDTO) -> None:
        if dto.birth_date:
            if dto.birth_date > date.today():
                raise ValidationException(
                    message="Invalid birth date",
                    errors={'birth_date': ["Birth date cannot be in the future"]}
                )

    def _validate_pin(self, dto: PersonInfoDTO) -> None:
        # TODO: Implement PIN validation if required
        pass


class DocumentNumberValidator:
    """
    Flexible document number validator that supports different validation rules
    for different document types.
    """

    def __init__(self):
        self.validators = self._get_default_validators()

    def _get_default_validators(self) -> Dict[str, Callable]:
        """
        Define default validation rules for each document type.
        Each validator function should accept a document number and raise
        ValidationError if invalid.
        """
        return {
            DocumentTypes.P: self._validate_passport,
        }

    def validate(self, document_number: str, document_type: str):
        document_number = document_number.strip().upper()

        validator = self.validators.get(document_type)
        if not validator:
            raise ValidationError(
                _('Invalid document type: %(doc_type)s') % {'doc_type': document_type},
                code='invalid_document_type'
            )

        try:
            validator(document_number)
        except ValidationError:
            raise
        except Exception as e:
            raise ValidationError(
                _('Invalid document number format.'),
                code='invalid_format'
            )

    def _validate_passport(self, document_number: str):
        """
        Validate passport number.
        Common format: 2 letters followed by 7-9 digits (e.g., AB1234567)
        """
        return NotImplementedError


document_validator = DocumentNumberValidator()


class BlacklistValidator(BaseValidator):
    """
    Validates if a person is blacklisted.
    """

    def validate(self, person_dto: PersonInfoDTO) -> None:
        pass

    @staticmethod
    def check(person) -> Optional[bool]:
        return False