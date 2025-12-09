import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Type

from django.db import transaction

from core.data_loading.loaders.base import BaseReferenceLoader
from core.data_loading.loaders.city_loader import CityLoader
from core.data_loading.loaders.country_loader import CountryLoader
from core.data_loading.loaders.document_type_loader import DocumentTypeLoader
from core.data_loading.loaders.gender_loader import GenderLoader
from core.data_loading.loaders.transport_category_loader import TransportCategoryLoader
from core.data_loading.loaders.stay_duration_loader import StayDurationLoader
from core.data_loading.loaders.airplane_type_loader import AirplaneTypeLoader
from core.data_loading.loaders.checkpoint_type_loader import CheckPointTypeLoader
from core.data_loading.loaders.travel_purpose_loader import TravelPurposeLoader
from core.data_loading.loaders.visa_type_loader import VisaTypeLoader

logger = logging.getLogger(__name__)


@dataclass
class LoaderConfig:
    name: str
    loader_class: Type[BaseReferenceLoader]
    file_path: str
    dependencies: List[str] = None

    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


class ReferenceDataManager:
    """
    Usage:
        manager = ReferenceDataManager(data_root='src/apps')
        manager.load_all()

        # Or load specific loaders:
        manager.load_specific(['genders', 'countries'])
    """

    def __init__(self, data_root: str = 'src/apps'):
        """
        Args:
            data_root: Root directory for data files
        """
        self.data_root = Path(data_root)
        self.loaders = {}  # {name: loader_instance}
        self.stats = {}  # {name: stats_dict}
        self.loaded = set()  # Track loaded items

    def get_loader_configs(self) -> List[LoaderConfig]:
        """
        Define all loaders with their dependencies.

        IMPORTANT: Order matters! Loaders are executed in this order.
        A loader can only depend on loaders defined before it.

        Example:
            return [
                LoaderConfig(
                    name='genders',
                    loader_class=GenderLoader,
                    file_path=self.data_root / 'crossings/data/genders.json',
                    dependencies=[]
                )
            ]
        """
        return [
            # 1. Locations reference data
            LoaderConfig(
                name='countries',
                loader_class=CountryLoader,
                file_path=str(self.data_root / 'locations/data/countries.json'),
                dependencies=[]
            ),
            # 2. Cities depend on countries
            LoaderConfig(
                name='cities',
                loader_class=CityLoader,
                file_path=str(self.data_root / 'locations/data/cities.json'),
                dependencies=['countries']
            ),

            # 3. Checkpoints reference data
            LoaderConfig(
                name='checkpoint_types',
                loader_class=CheckPointTypeLoader,
                file_path=str(self.data_root / 'checkpoints/data/checkpoint_types.json'),
                dependencies=[]
            ),

            # 4. Crossings reference data
            LoaderConfig(
                name='genders',
                loader_class=GenderLoader,
                file_path=str(self.data_root / 'crossings/data/genders.json'),
                dependencies=[]
            ),
            # 5. Document types
            LoaderConfig(
                name='document_types',
                loader_class=DocumentTypeLoader,
                file_path=str(self.data_root / 'crossings/data/document_types.json'),
                dependencies=[]
            ),
            # 6. Stay durations
            LoaderConfig(
                name='stay_durations',
                loader_class=StayDurationLoader,
                file_path=str(self.data_root / 'crossings/data/stay_duration.json'),
                dependencies=[]
            ),
            # 7. Travel purposes
            LoaderConfig(
                name='travel_purposes',
                loader_class=TravelPurposeLoader,
                file_path=str(self.data_root / 'crossings/data/travel_purposes.json'),
                dependencies=[]
            ),
            # 8. Transport categories
            LoaderConfig(
                name='transport_categories',
                loader_class=TransportCategoryLoader,
                file_path=str(self.data_root / 'crossings/data/transport_categories.json'),
                dependencies=[]
            ),
            # 9. Airplane types
            LoaderConfig(
                name='airplane_types',
                loader_class=AirplaneTypeLoader,
                file_path=str(self.data_root / 'crossings/data/airplane_types.json'),
                dependencies=[]
            ),
            # 10. Visa types
            LoaderConfig(
                name='visa_types',
                loader_class=VisaTypeLoader,
                file_path=str(self.data_root / 'crossings/data/visa_types.json'),
                dependencies=[]
            )
        ]

    def get_dependency_caches(self, dependencies: List[str]) -> Dict[str, Dict]:
        """
        Get caches from dependency loaders.

        Args:
            dependencies: List of loader names

        Returns:
            Dictionary of {loader_name + '_cache': cache_dict}
        """
        caches = {}
        for dep_name in dependencies:
            if dep_name in self.loaders:
                cache_key = f'{dep_name}_cache'
                caches[cache_key] = self.loaders[dep_name].get_cache()
        return caches

    def load_single(self, config: LoaderConfig) -> Dict[str, int]:
        logger.info(f"\nLoading {config.name}...")

        missing_deps = [
            dep for dep in config.dependencies
            if dep not in self.loaded
        ]
        if missing_deps:
            logger.warning(
                f"Missing dependencies for {config.name}: {missing_deps}"
            )

        # Get dependency caches
        dep_caches = self.get_dependency_caches(config.dependencies)

        # Create loader instance
        loader = config.loader_class(**dep_caches)

        # Load data
        stats = loader.load(config.file_path)

        # Store for future dependencies
        self.loaders[config.name] = loader
        self.stats[config.name] = stats
        self.loaded.add(config.name)

        return stats

    @transaction.atomic
    def load_all(self) -> Dict[str, Dict[str, int]]:
        """
        Load all reference data in correct order.

        Returns:
            Dictionary of {loader_name: stats}
        """
        logger.info("=" * 80)
        logger.info("STARTING REFERENCE DATA LOAD")
        logger.info("=" * 80)

        configs = self.get_loader_configs()

        for idx, config in enumerate(configs, 1):
            logger.info(f"[{idx}/{len(configs)}] {config.name}")

            try:
                self.load_single(config)
            except FileNotFoundError as e:
                logger.error(f"File not found for {config.name}: {e}")
                self.stats[config.name] = {
                    'created': 0,
                    'updated': 0,
                    'failed': 0,
                    'skipped': 0,
                    'error': str(e)
                }
            except Exception as e:
                logger.error(
                    f"Failed to load {config.name}: {e}",
                    exc_info=True
                )
                self.stats[config.name] = {
                    'created': 0,
                    'updated': 0,
                    'failed': 0,
                    'skipped': 0,
                    'error': str(e)
                }

        self.print_summary()
        return self.stats

    def load_specific(
            self,
            loader_names: List[str]
    ) -> Dict[str, Dict[str, int]]:
        """
        Load specific loaders only.

        Args:
            loader_names: List of loader names to load

        Returns:
            Dictionary of {loader_name: stats}
        """
        logger.info("=" * 80)
        logger.info(f"LOADING SPECIFIC LOADERS: {', '.join(loader_names)}")
        logger.info("=" * 80)

        configs = self.get_loader_configs()
        selected_configs = [
            c for c in configs
            if c.name in loader_names
        ]

        if not selected_configs:
            logger.warning(f"No matching loaders found for: {loader_names}")
            return {}

        # Load dependencies first
        for config in selected_configs:
            for dep in config.dependencies:
                if dep not in self.loaded:
                    dep_config = next(
                        (c for c in configs if c.name == dep),
                        None
                    )
                    if dep_config:
                        logger.info(f"Loading dependency: {dep}")
                        self.load_single(dep_config)

        # Load requested loaders
        for idx, config in enumerate(selected_configs, 1):
            logger.info(f"[{idx}/{len(selected_configs)}] {config.name}")
            try:
                self.load_single(config)
            except Exception as e:
                logger.error(f"Failed to load {config.name}: {e}")

        self.print_summary()
        return self.stats

    def print_summary(self):
        """Print loading summary with statistics"""
        logger.info("\n" + "=" * 80)
        logger.info("REFERENCE DATA LOAD SUMMARY")
        logger.info("=" * 80)

        if not self.stats:
            logger.info("No data loaded")
            return

        total = {
            'created': 0,
            'updated': 0,
            'failed': 0,
            'skipped': 0
        }

        for name, stats in self.stats.items():
            status = "✅" if stats.get('failed', 0) == 0 else "⚠️"

            if 'error' in stats:
                logger.info(f"{status} {name:<25} | ERROR: {stats['error']}")
            else:
                logger.info(
                    f"{status} {name:<25} | "
                    f"Created: {stats['created']:>4} | "
                    f"Updated: {stats['updated']:>4} | "
                    f"Failed: {stats['failed']:>4} | "
                    f"Skipped: {stats['skipped']:>4}"
                )

                for key in total:
                    total[key] += stats.get(key, 0)

        logger.info("=" * 80)
        logger.info(
            f"{'TOTAL':<27} | "
            f"Created: {total['created']:>4} | "
            f"Updated: {total['updated']:>4} | "
            f"Failed: {total['failed']:>4} | "
            f"Skipped: {total['skipped']:>4}"
        )
        logger.info("=" * 80)

        if total['failed'] > 0:
            logger.warning(f"⚠️  {total['failed']} operations failed")
        else:
            logger.info("✅ All data loaded successfully!")
