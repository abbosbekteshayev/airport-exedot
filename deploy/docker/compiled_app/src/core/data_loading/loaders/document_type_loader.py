from typing import Dict, Any, List

from .base import BaseReferenceLoader
from apps.crossings.models import DocumentType


class DocumentTypeLoader(BaseReferenceLoader):

    def get_model(self):
        return DocumentType

    def get_unique_fields(self) -> List[str]:
        return ['code']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'code': item['code'],
            'direction': item.get('direction', ''),
            'is_uzb_document': item.get('is_uzb_document', False),
            'is_active': item.get('is_active', True),
            'requires_visa': item.get('requires_visa', False),
            'order': item.get('order', 0),
            'translations': item.get('translations', {})
        }

    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item['code']

    def get_display_name(self, obj: DocumentType) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        uz_flag = " (UZ)" if obj.is_uzb_document else ""
        return f"{obj.code} - {name}{uz_flag}" if name else obj.code
