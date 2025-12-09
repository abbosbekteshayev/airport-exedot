from typing import Dict, Any, List

from core.data_loading.loaders.base import BaseReferenceLoader
from apps.crossings.models import VisaType


class VisaTypeLoader(BaseReferenceLoader):
    def get_model(self):
        return VisaType

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to VisaType model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "EV",
                    "translations": {"uz": "Elektron viza", "ru": "Электронная виза"},
                    "order": 1,
                    "is_active": true
                }

        Returns:
            Transformed data for model creation
                {
                    "code": "EV",
                    "is_active": True,
                    "translations": {"uz": "", "ru": ""}
                }
        """
        translations = item.get('translations', {})

        return {
            'code': item['code'],
            'is_active': item.get('is_active', True),
            'translations': translations
        }

    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: VisaType) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        return f"{obj.code} - {name}" if name else obj.code
