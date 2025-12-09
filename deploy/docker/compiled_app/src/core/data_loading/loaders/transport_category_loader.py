from typing import Dict, Any, List

from core.data_loading.loaders.base import BaseReferenceLoader
from apps.crossings.models import TransportCategory


class TransportCategoryLoader(BaseReferenceLoader):
    def get_model(self):
        return TransportCategory

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to TransportCategory model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "101",
                    "translations": {
                        "uz": "Fuqaro aviatsiyasining yo'lovchi samolyotlari",
                        "ru": "Пассажирские воздушные суда гражданской авиации"
                    },
                    "order": 1,
                    "is_active": true
                }

        Returns:
            Transformed data for model creation
                {
                    "code": "101",
                    "order": 1,
                    "is_active": True,
                    "translations": {
                        "uz": ""
                        "ru": ""
                    }
                }
        """
        translations = item.get('translations', {})

        return {
            'code': item['code'],
            'order': item.get('order', 0),
            'is_active': item.get('is_active', True),
            'translations': translations
        }

    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: TransportCategory) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        return f"{obj.code} - {name}" if name else obj.code
