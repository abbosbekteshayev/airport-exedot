from typing import Dict, Any, List

from core.data_loading.loaders.base import BaseReferenceLoader
from apps.checkpoints.models import CheckPointType


class CheckPointTypeLoader(BaseReferenceLoader):
    def get_model(self):
        return CheckPointType

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to CheckPointType model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "AIR",
                    "trip_type_code": "AIR",
                    "translations": {"uz": "Havo", "ru": "Авиационный"},
                    "is_active": true
                }

        Returns:
            Transformed data for model creation
                {
                    "code": "AIR",
                    "trip_type_code": "AIR",
                    "is_active": True,
                    "translations": {"uz": "Havo", "ru": "Авиационный"}
                }
        """
        return {
            'code': item['code'],
            'trip_type_code': item.get('trip_type_code', item['code']),
            'is_active': item.get('is_active', True),
            'translations': item.get('translations', {})
        }


    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: CheckPointType) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        return f"{obj.code} - {name}" if name else obj.code
