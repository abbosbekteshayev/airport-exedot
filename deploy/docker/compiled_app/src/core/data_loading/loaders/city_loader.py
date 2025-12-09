from typing import Dict, Any, List

from .base import BaseReferenceLoader
from apps.locations.models import City, Country


class CityLoader(BaseReferenceLoader):
    def __init__(self, countries_cache=None, **kwargs):
        """
        Args:
            countries_cache: Cache of Country objects from CountryLoader
            **kwargs: Additional arguments passed to base class
        """
        super().__init__(**kwargs)
        self.countries_cache = countries_cache or {}

    def get_model(self):
        return City

    def get_unique_fields(self) -> List[str]:
        return ['country']

    def transform_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform raw JSON data to City model format.

        Args:
            item: Raw data from JSON
                {
                    "code": "TAS",
                    "country_code": "UZB",
                    "translations": {"uz": "Toshkent", "ru": "Ташкент"},
                    "is_active": true,
                    "order": 1
                }

        Returns:
            Transformed data for model creation

        Raises:
            ValueError: If country not found
        """
        country_code = item.get('country_code')

        # Try to get country from cache first
        country = self.countries_cache.get(country_code)

        # If not in cache, try to get from database
        if not country:
            try:
                country = Country.objects.get(code=country_code)
                # Add to cache for future use
                self.countries_cache[country_code] = country
            except Country.DoesNotExist:
                raise ValueError(f"Country with code '{country_code}' not found")

        return {
            'country': country,
            'is_active': item.get('is_active', True),
            'order': item.get('order', 0),
            'translations': item.get('translations', {}),
            '_code': item.get('code', ''),  # Store for cache key
        }

    def process_item(self, item: Dict[str, Any]):
        """
        Override process_item to handle composite unique constraint.
        City is unique by country + name combination.
        """
        try:
            # Validate
            if not self.validate_item(item):
                self.stats['skipped'] += 1
                self.logger.debug(f"Skipped (validation failed): {item}")
                return None

            # Transform
            transformed = self.transform_item(item)

            # Extract special fields
            translations = transformed.pop('translations', None)
            code = transformed.pop('_code', '')

            # Get model
            model = self.get_model()
            country = transformed['country']

            # Try to find existing city by country and name
            existing = None
            if translations and 'uz' in translations:
                # Try to find by Uzbek name first
                existing = model.objects.filter(
                    country=country,
                    translations__name=translations['uz'],
                    translations__language_code='uz'
                ).first()

            if existing:
                # Update existing
                obj = existing
                created = False

                # Update fields
                obj.is_active = transformed.get('is_active', True)
                obj.order = transformed.get('order', 0)
                obj.save()
            else:
                # Create new
                obj = model.objects.create(
                    country=country,
                    is_active=transformed.get('is_active', True),
                    order=transformed.get('order', 0)
                )
                created = True

            # Handle translations
            if translations:
                self.set_translations(obj, translations)

            # Post-processing hook
            self.post_process(obj, item, created)

            # Cache for dependencies
            if code:
                self.cache[code] = obj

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

    def get_cache_key(self, item: Dict[str, Any]) -> str:
        return item.get('code', '')

    def get_display_name(self, obj: City) -> str:
        name = obj.safe_translation_getter('name', any_language=True)
        country_code = obj.country.code if obj.country else '?'
        return f"{country_code} - {name}" if name else f"{country_code} - City"
