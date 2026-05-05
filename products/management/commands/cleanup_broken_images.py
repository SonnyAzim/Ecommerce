from django.core.management.base import BaseCommand
from django.core.files.storage import default_storage
from products.models import ProductImage
import os


class Command(BaseCommand):
    help = 'Clean up ProductImage records with broken or missing image files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed information about each broken image',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        verbose = options['verbose']
        
        self.stdout.write(
            self.style.SUCCESS('Starting cleanup of broken product images...')
        )
        
        # Get all ProductImage records
        product_images = ProductImage.objects.all()
        broken_images = []
        total_images = product_images.count()
        
        self.stdout.write(f'Checking {total_images} product images...')
        
        for product_image in product_images:
            image_path = product_image.image.name
            
            # Check if the image file actually exists
            if not default_storage.exists(image_path):
                broken_images.append(product_image)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken image found: ID {product_image.id}, '
                            f'Product: {product_image.product.name}, '
                            f'Path: {image_path}'
                        )
                    )
        
        if not broken_images:
            self.stdout.write(
                self.style.SUCCESS('No broken images found! All images are valid.')
            )
            return
        
        self.stdout.write(
            self.style.WARNING(
                f'Found {len(broken_images)} broken image(s) out of {total_images} total images'
            )
        )
        
        if dry_run:
            self.stdout.write(
                self.style.NOTICE(
                    'DRY RUN: Would delete the following broken image records:'
                )
            )
            for img in broken_images:
                self.stdout.write(
                    f'  - ID {img.id}: {img.product.name} ({img.image.name})'
                )
            self.stdout.write(
                self.style.NOTICE(
                    f'Run without --dry-run to actually delete {len(broken_images)} broken image(s)'
                )
            )
        else:
            # Actually delete the broken images
            self.stdout.write(
                self.style.WARNING(
                    f'Deleting {len(broken_images)} broken image records...'
                )
            )
            
            deleted_count = 0
            for img in broken_images:
                try:
                    product_name = img.product.name
                    img.delete()
                    deleted_count += 1
                    if verbose:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'Deleted broken image: {product_name}'
                            )
                        )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(
                            f'Error deleting image ID {img.id}: {str(e)}'
                        )
                    )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully deleted {deleted_count} broken image records'
                )
            )
            
            # Show remaining images
            remaining = ProductImage.objects.count()
            self.stdout.write(
                f'Remaining product images: {remaining}'
            ) 