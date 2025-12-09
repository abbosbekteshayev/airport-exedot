from abc import ABC, abstractmethod


class BaseValidator(ABC):
    """Base validator interface"""

    @abstractmethod
    def validate(self, dto) -> None:
        pass