from typing import Dict, Any, List

from core.data_loading.loaders.base import BaseReferenceLoader
from apps.crossings.models import Gender


class GenderLoader(BaseReferenceLoader):
    def get_model(self):
        return Gender

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to Gender model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "M",
                    "translations": {"uz": "Erkak", "ru": "Мужчина"},
                    "is_active": true
                }

        Returns:
            Transformed data for model creation
                {
                    "code": "M",
                    "is_active": True,
                    "translations": {"uz": "Erkak", "ru": "Мужчина"}
                }
        """
        return {
            'code': item['code'],
            'is_active': item.get('is_active', True),
            'translations': item.get('translations', {})
        }


    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: Gender) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        return f"{obj.code} - {name}" if name else obj.code

