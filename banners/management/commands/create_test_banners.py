from django.core.management.base import BaseCommand
from django.utils import timezone
from banners.models import Banner
from django.core.files.base import ContentFile
import base64

# A simple 1x1 PNG placeholder (red)
PLACEHOLDER_PNG = base64.b64decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII='
)

class Command(BaseCommand):
    help = 'Create test banners with placeholder images.'

    def handle(self, *args, **options):
        for i in range(3):
            banner = Banner(
                title=f'Test Banner {i+1}',
                message=f'This is test banner {i+1}.',
                active=True,
                start_date=timezone.now(),
                end_date=None,
                order=i+1,
            )
            banner.image.save(f'test_banner_{i+1}.png', ContentFile(PLACEHOLDER_PNG), save=False)
            banner.save()
        self.stdout.write(self.style.SUCCESS('Created 3 test banners with placeholder images.')) 