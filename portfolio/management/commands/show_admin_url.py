from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Display the configured non-guessable Django Super Admin URL path.'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS(f'Secret Django Admin URL: /{settings.ADMIN_URL_PATH}')
        )
