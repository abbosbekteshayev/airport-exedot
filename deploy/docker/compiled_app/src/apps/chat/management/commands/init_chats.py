"""
Management command to initialize all chat rooms
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.checkpoints.models import BorderCheckPoint
from apps.locations.models import City


class Command(BaseCommand):
    help = 'Initialize all chat rooms for checkpoints and regions'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force recreation of existing chats',
        )

    def handle(self, *args, **options):
        from apps.chat.services import ChatService

        force = options['force']

        self.stdout.write(self.style.WARNING('Initializing chat system...'))

        try:
            with transaction.atomic():
                # Create country admin chat
                self.stdout.write('Creating country admin chat...')
                country_chat = ChatService.create_country_admin_chat()
                if country_chat:
                    self.stdout.write(self.style.SUCCESS(f'✓ Created: {country_chat.name}'))

                # Create region admin chats
                self.stdout.write('\nCreating region admin chats...')
                cities = City.objects.all()
                for city in cities:
                    city_name = city.safe_translation_getter('name', any_language=True)
                    chat = ChatService.create_region_admin_chat(city)
                    if chat:
                        self.stdout.write(self.style.SUCCESS(f'✓ Created: {chat.name}'))

                # Create CHP chats
                self.stdout.write('\nCreating checkpoint chats...')
                checkpoints = BorderCheckPoint.objects.all()
                for checkpoint in checkpoints:
                    chat = ChatService.create_chp_chat(checkpoint)
                    if chat:
                        self.stdout.write(self.style.SUCCESS(f'✓ Created: {chat.name}'))

                self.stdout.write(self.style.SUCCESS('\n✓ Chat initialization completed successfully!'))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n✗ Error initializing chats: {str(e)}'))
            raise
