from typing import Optional

from apps.crossings.dataclasses import PersonInfoDTO, VisaInfoDTO, CreateCrossingDTO
from core.exceptions.base import ValidationException


class CrossingBusinessRulesValidator:
    """
    Validates business rules for border crossings.
    """
    def validate(
            self,
            crossing_dto: CreateCrossingDTO,
    ) -> None:
        self.validate_visa_requirement(
            crossing_dto.person_info,
            crossing_dto.visa_info
        )

    @staticmethod
    def validate_visa_requirement(
            person_dto: PersonInfoDTO,
            visa_dto: Optional[VisaInfoDTO],
    ) -> None:
        """
        Business rule: Certain document types require visa for certain destinations.
        """
        if person_dto.document_type.requires_visa and not visa_dto:
            raise ValidationException(
                message="Visa required",
                code='visa_required',
                errors={
                    'visa': [
                        f"Visa is required for {person_dto.document_type.code} "
                        f"traveling to destination country"
                    ]
                }
            )
