from typing import Dict, Any, List

from core.data_loading.loaders.base import BaseReferenceLoader
from apps.crossings.models import TravelPurpose


class TravelPurposeLoader(BaseReferenceLoader):
    def get_model(self):
        return TravelPurpose

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to TravelPurpose model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "1",
                    "order": 1,
                    "direction": "exit",
                    "translations": {"uz": "Tranzit", "ru": "Транзит"},
                    "is_active": true
                }

        Returns:
            Transformed data for model creation
                {
                    "code": "1",
                    "direction": "exit",
                    "is_active": True,
                    "translations": {"uz": "Tranzit", "ru": "Транзит"}
                }
        """
        return {
            'code': item['code'],
            'direction': item.get('direction'),
            'is_active': item.get('is_active', True),
            'translations': item.get('translations', {})
        }


    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: TravelPurpose) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        direction = f" ({obj.direction})" if obj.direction else ""
        return f"{obj.code} - {name}{direction}" if name else obj.code
