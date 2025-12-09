from typing import Dict, Any, List

from core.data_loading.loaders.base import BaseReferenceLoader
from apps.crossings.models import StayDuration


class StayDurationLoader(BaseReferenceLoader):
    def get_model(self):
        return StayDuration

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to StayDuration model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "1",
                    "translations": {"uz": "1 oygacha", "ru": "до 1-го месяца"},
                    "is_active": true
                }

        Returns:
            Transformed data for model creation
                {
                    "code": "1",
                    "is_active": True,
                    "translations": {"uz": "1 oygacha", "ru": "до 1-го месяца"}
                }
        """
        return {
            'code': item['code'],
            'is_active': item.get('is_active', True),
            'translations': item.get('translations', {})
        }


    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: StayDuration) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        return f"{obj.code} - {name}" if name else obj.code
