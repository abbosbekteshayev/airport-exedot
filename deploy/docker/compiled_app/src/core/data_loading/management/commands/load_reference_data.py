"""
Django management command to load reference data.

Usage:
    python manage.py load_reference_data
    python manage.py load_reference_data --data-root=/custom/path
    python manage.py load_reference_data --loaders=genders,countries
    python manage.py load_reference_data --list
"""
import logging
from django.core.management.base import BaseCommand, CommandError

from core.data_loading import ReferenceDataManager


class Command(BaseCommand):
    help = 'Load reference data from JSON files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--data-root',
            type=str,
            default='src/apps',
            help='Root directory for data files (default: src/apps)'
        )

        parser.add_argument(
            '--loaders',
            type=str,
            help='Comma-separated list of specific loaders to run (e.g., genders,countries)'
        )

        parser.add_argument(
            '--list',
            action='store_true',
            help='List all available loaders and their configuration'
        )

        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose logging'
        )

        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be loaded without actually loading'
        )

    def setup_logging(self, verbose):
        """Setup logging configuration"""
        level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(levelname)s - %(message)s'
        )

    def handle(self, *args, **options):
        """Execute command"""
        # Setup logging
        self.setup_logging(options['verbose'])

        # Create manager
        data_root = options['data_root']
        manager = ReferenceDataManager(data_root=data_root)

        # List loaders if requested
        if options['list']:
            self.list_loaders(manager)
            return

        # Show configuration
        self.stdout.write(
            self.style.WARNING(f"\nLoading reference data from: {data_root}\n")
        )

        # Dry run
        if options['dry_run']:
            self.dry_run(manager, options.get('loaders'))
            return

        # Load data
        try:
            if options['loaders']:
                # Load specific loaders
                loader_names = [
                    name.strip()
                    for name in options['loaders'].split(',')
                ]
                self.stdout.write(
                    self.style.WARNING(
                        f"Loading specific loaders: {', '.join(loader_names)}\n"
                    )
                )
                stats = manager.load_specific(loader_names)
            else:
                # Load all
                stats = manager.load_all()

            # Report results
            self.report_results(stats)

        except FileNotFoundError as e:
            raise CommandError(f"File not found: {e}")
        except Exception as e:
            raise CommandError(f"Error loading data: {e}")

    def list_loaders(self, manager):
        """List all available loaders"""
        self.stdout.write(self.style.SUCCESS("\n📋 Available Loaders:\n"))

        loader_info = manager.get_loader_info()

        if not loader_info:
            self.stdout.write(self.style.WARNING("No loaders configured"))
            return

        for idx, (name, info) in enumerate(loader_info.items(), 1):
            status = "✓" if info['loaded'] else "○"
            self.stdout.write(
                f"\n{status} {idx}. {name}"
            )
            self.stdout.write(f"   Class: {info['loader_class']}")
            self.stdout.write(f"   File:  {info['file_path']}")

            if info['dependencies']:
                deps = ', '.join(info['dependencies'])
                self.stdout.write(f"   Deps:  {deps}")

        self.stdout.write("\n")

    def dry_run(self, manager, loaders_arg):
        """Show what would be loaded without actually loading"""
        self.stdout.write(self.style.WARNING("\n🔍 DRY RUN - No data will be loaded\n"))

        configs = manager.get_loader_configs()

        if loaders_arg:
            loader_names = [name.strip() for name in loaders_arg.split(',')]
            configs = [c for c in configs if c.name in loader_names]

        if not configs:
            self.stdout.write(self.style.WARNING("No loaders to process"))
            return

        self.stdout.write(f"Would load {len(configs)} loader(s):\n")

        for idx, config in enumerate(configs, 1):
            self.stdout.write(f"\n{idx}. {config.name}")
            self.stdout.write(f"   File: {config.file_path}")
            if config.dependencies:
                deps = ', '.join(config.dependencies)
                self.stdout.write(f"   Dependencies: {deps}")

        self.stdout.write("\n")

    def report_results(self, stats):
        """Report loading results"""
        if not stats:
            self.stdout.write(self.style.WARNING("\nNo data was loaded"))
            return

        # Calculate totals
        total_created = sum(s.get('created', 0) for s in stats.values())
        total_updated = sum(s.get('updated', 0) for s in stats.values())
        total_failed = sum(s.get('failed', 0) for s in stats.values())
        total_skipped = sum(s.get('skipped', 0) for s in stats.values())

        # Success or warning
        if total_failed == 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"\n✅ Successfully loaded reference data!"
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"\n⚠️  Loaded with {total_failed} failures"
                )
            )

        # Summary
        self.stdout.write(
            f"\n📊 Summary:\n"
            f"   Created:  {total_created}\n"
            f"   Updated:  {total_updated}\n"
            f"   Failed:   {total_failed}\n"
            f"   Skipped:  {total_skipped}\n"
        )
