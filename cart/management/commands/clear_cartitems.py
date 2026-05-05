from django.core.management.base import BaseCommand
from cart.models import CartItem

class Command(BaseCommand):
    help = 'Delete all CartItem objects from the database.'
 
    def handle(self, *args, **options):
        count, _ = CartItem.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'Deleted {count} CartItem objects.')) 