from apps.crossings.dataclasses import TransportInfoCreateDTO
from apps.crossings.validators.base import BaseValidator
from core.exceptions.base import ValidationException


class TransportValidator(BaseValidator):
    """
    Validates transport information.
    Responsibilities:
    - Required fields based on checkpoint type
    """

    def validate(self, dto: TransportInfoCreateDTO) -> None:
        self._validate_required_fields(dto)

    @staticmethod
    def _validate_required_fields(dto: TransportInfoCreateDTO) -> None:
        errors = {}

        if dto.checkpoint.is_airport():
            if not dto.transport_category:
                errors['transport_category_id'] = ["Transport category is required"]
            if not dto.schedule_id:
                errors['schedule_id'] = ["Flight plan (schedule_id) is required"]

        elif dto.checkpoint.is_road():
            if not dto.transport_number:
                errors['transport_number'] = ["Transport number is required"]
            if not dto.transport_category:
                errors['transport_category_id'] = ["Transport category is required"]
            if not (dto.route or dto.schedule_id):
                errors['route_or_schedule'] = ["Either route or schedule_id is required"]

        elif dto.checkpoint.is_river():
            if not dto.transport_category:
                errors['transport_category_id'] = ["Transport category is required"]
            if not dto.route:
                errors['route'] = ["Route is required"]

        elif dto.checkpoint.is_railway():
            if not dto.transport_category:
                errors['transport_category_id'] = ["Transport category is required"]
            if not dto.schedule_id:
                errors['schedule_id'] = ["Schedule ID is required"]

        if errors:
            raise ValidationException(
                message="Missing required transport fields",
                errors=errors
            )
