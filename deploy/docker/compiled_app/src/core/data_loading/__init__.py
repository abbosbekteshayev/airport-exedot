"""
Data Loading Module for KOGG.

Centralized reference data loading system with:
- Modular loaders for each model
- Dependency management
- Transaction safety
- Professional logging

Usage:
    from core.data_loading import ReferenceDataManager
    from core.data_loading.loaders import GenderLoader

    # Load all reference data
    manager = ReferenceDataManager()
    manager.load_all()

    # Load specific data
    loader = GenderLoader()
    loader.load('apps/crossings/data/genders.json')
"""
from .manager import ReferenceDataManager

__all__ = ['ReferenceDataManager']
