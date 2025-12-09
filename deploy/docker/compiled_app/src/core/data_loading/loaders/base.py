from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import json
import logging
from pathlib import Path

from django.db import transaction
from django.db.models import Model

logger = logging.getLogger(__name__)


class BaseReferenceLoader(ABC):
    """
    Abstract base class for all reference data loaders.
    """

    def __init__(self, **kwargs):
        """
        Args:
            **kwargs: Dependency caches from other loaders
                     (e.g., country_cache={...})
        """
        self.stats = {
            'created': 0,
            'updated': 0,
            'failed': 0,
            'skipped': 0,
            'total': 0
        }
        self.cache = {}
        self.dependency_caches = kwargs
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    def get_model(self) -> Model:
        """
        Return the Django model class.
        """
        pass

    @abstractmethod
    def get_unique_fields(self) -> List[str]:
        """
        Return field names used for get_or_create lookup.

        Example:
            return ['code']  # Single field
            return ['country', 'external_id']  # Composite key
        """
        pass

    @abstractmethod
    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw data item to model field format.

        Args:
            item: Raw data from JSON

        Returns:
            Dictionary with model fields
            Special key 'translations' for TranslatableModel

        Example:
            return {
                'code': item['code'],
                'is_active': item.get('is_active', True),
                'translations': item.get('translations', {})
            }
        """
        pass

    def validate_item(self, item: Dict[str, Any]) -> bool:
        """
        Validate item before processing.
        Override for custom validation logic.

        Args:
            item: Raw data item

        Returns:
            True if valid, False to skip
        """
        return True

    def get_cache_key(self, item: Dict[str, Any]) -> Optional[str]:
        """
        Return cache key for this item (for dependency resolution).
        Override to enable caching.

        Args:
            item: Raw data item

        Returns:
            Cache key string or None

        Example:
            return item['code']
            return item.get('external_id')
        """
        return None

    def get_display_name(self, obj: Model) -> str:
        """
        Return display name for logging.
        Override for custom display.

        Args:
            obj: Model instance

        Returns:
            Display string
        """
        return str(obj)

    def post_process(self, obj: Model, item: Dict[str, Any], created: bool):
        """
        Hook for post-processing after create/update.
        Override for additional logic (e.g., M2M relationships).

        Args:
            obj: Created/updated model instance
            item: Raw data item
            created: True if created, False if updated
        """
        pass

    # ============================================================================
    # CORE METHODS - Used by all loaders
    # ============================================================================

    def load_data_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Load JSON data file.

        Args:
            file_path: Path to JSON file

        Returns:
            List of data items

        Raises:
            FileNotFoundError: If file doesn't exist
            json.JSONDecodeError: If invalid JSON
        """
        path = Path(file_path)

        if not path.exists():
            self.logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"Data file not found: {file_path}")

        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if not isinstance(data, list):
                raise ValueError("JSON root must be an array")

            self.logger.info(f"Loaded {len(data)} items from {file_path}")
            return data

        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in {file_path}: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Error reading {file_path}: {e}")
            raise

    def set_translations(
        self,
        obj: Model,
        translations: Dict[str, str],
        field: str = 'name'
    ):
        """
        Set translations for TranslatableModel (Parler).

        Args:
            obj: Model instance (must be TranslatableModel)
            translations: Dict of {language_code: value}
            field: Field name to translate
        """
        if not translations:
            return

        for lang_code, value in translations.items():
            try:
                obj.set_current_language(lang_code)
                setattr(obj, field, value)
                obj.save()
            except Exception as e:
                self.logger.warning(
                    f"Translation error for {obj} ({lang_code}): {e}"
                )

    def process_item(self, item: Dict[str, Any]) -> Optional[Model]:
        """
        Process single data item.

        Args:
            item: Raw data item

        Returns:
            Created/updated model instance or None if failed
        """
        try:
            # Validate
            if not self.validate_item(item):
                self.stats['skipped'] += 1
                self.logger.debug(f"Skipped (validation failed): {item}")
                return None

            # Transform
            transformed = self.transform_item(item)

            # Separate translations
            translations = transformed.pop('translations', None)

            model = self.get_model()

            # Build lookup kwargs (unique fields)
            unique_fields = self.get_unique_fields()
            lookup_kwargs = {
                field: transformed[field]
                for field in unique_fields
            }

            # Build defaults (other fields)
            defaults = {
                k: v
                for k, v in transformed.items()
                if k not in unique_fields
            }

            # Create or update
            obj, created = model.objects.get_or_create(
                **lookup_kwargs,
                defaults=defaults
            )

            # Update if exists
            if not created and defaults:
                for key, value in defaults.items():
                    setattr(obj, key, value)
                obj.save()

            # Handle translations
            if translations:
                self.set_translations(obj, translations)

            # Post-processing hook
            self.post_process(obj, item, created)

            # Cache for dependencies
            cache_key = self.get_cache_key(item)
            if cache_key:
                self.cache[cache_key] = obj

            # Update stats
            if created:
                self.stats['created'] += 1
                self.logger.info(f"  ✓ Created: {self.get_display_name(obj)}")
            else:
                self.stats['updated'] += 1
                self.logger.info(f"  ✓ Updated: {self.get_display_name(obj)}")

            return obj

        except Exception as e:
            self.stats['failed'] += 1
            self.logger.error(f"  ✗ Failed: {item} - {e}", exc_info=True)
            return None

    @transaction.atomic
    def load(self, file_path: str) -> Dict[str, int]:
        """
        Main load method with transaction safety.
        Loads all items from file and processes them.

        Args:
            file_path: Path to JSON data file

        Returns:
            Statistics dictionary
        """
        self.logger.info(f"Starting {self.__class__.__name__}...")

        try:
            # Load data
            items = self.load_data_file(file_path)
            self.stats['total'] = len(items)

            # Process each item
            for item in items:
                self.process_item(item)

            # Log summary
            self.logger.info(
                f"Completed {self.__class__.__name__}: "
                f"created={self.stats['created']}, "
                f"updated={self.stats['updated']}, "
                f"failed={self.stats['failed']}, "
                f"skipped={self.stats['skipped']}"
            )

        except Exception as e:
            self.logger.error(f"Fatal error in {self.__class__.__name__}: {e}")
            raise

        return self.stats

    def get_cache(self) -> Dict[str, Model]:
        """
        Get cache for use by dependent loaders.

        Returns:
            Dictionary of cached objects
        """
        return self.cache
