from typing import Dict, Any, List

from .base import BaseReferenceLoader
from apps.locations.models import Country


class CountryLoader(BaseReferenceLoader):

    def get_model(self):
        return Country

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to Country model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "UZB",
                    "translations": {"uz": "O'zbekiston", "ru": "Узбекистан"},
                    "is_active": true,
                    "requires_visa": false,
                    "order": 1
                }

        Returns:
            Transformed data for model creation
        """
        return {
            'code': item['code'],
            'is_active': item.get('is_active', True),
            'requires_visa': item.get('requires_visa', False),
            'order': item.get('order', 0),
            'translations': item.get('translations', {})
        }

    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: Country) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        return f"{obj.code} - {name}" if name else obj.code
