from typing import Dict, Any, List

from core.data_loading.loaders.base import BaseReferenceLoader
from apps.crossings.models import AirplaneType


class AirplaneTypeLoader(BaseReferenceLoader):
    def get_model(self):
        return AirplaneType

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to AirplaneType model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "B-737",
                    "name": "Boeing 737",
                    "order": 1,
                    "is_active": true
                }

        Returns:
            Transformed data for model creation
                {
                    "code": "B-737",
                    "name": "Boeing 737",
                    "order": 1,
                    "is_active": True
                }
        """
        return {
            'code': item['code'],
            'name': item['name'],
            'order': item.get('order', 0),
            'is_active': item.get('is_active', True),
            'description': item.get('description', '')
        }

    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: AirplaneType) -> str:
        return f"{obj.code} - {obj.name}"
