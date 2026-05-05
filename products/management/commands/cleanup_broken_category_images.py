from django.core.management.base import BaseCommand
from django.core.files.storage import default_storage
from products.models import Category
import os


class Command(BaseCommand):
    help = 'Clean up Category records with broken or missing image files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be cleaned without actually cleaning',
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
            self.style.SUCCESS('Starting cleanup of broken category images...')
        )
        
        # Get all Category records with images
        categories = Category.objects.filter(image__isnull=False).exclude(image='')
        broken_images = []
        total_categories = categories.count()
        
        self.stdout.write(f'Checking {total_categories} category images...')
        
        for category in categories:
            image_path = category.image.name
            
            # Check if the image file actually exists
            if not default_storage.exists(image_path):
                broken_images.append(category)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken image found: ID {category.id}, '
                            f'Category: {category.name}, '
                            f'Path: {image_path}'
                        )
                    )
        
        if not broken_images:
            self.stdout.write(
                self.style.SUCCESS('No broken category images found! All images are valid.')
            )
            return
        
        self.stdout.write(
            self.style.WARNING(
                f'Found {len(broken_images)} broken image(s) out of {total_categories} total category images'
            )
        )
        
        if dry_run:
            self.stdout.write(
                self.style.NOTICE(
                    'DRY RUN: Would clear the following broken image references:'
                )
            )
            for category in broken_images:
                self.stdout.write(
                    f'  - ID {category.id}: {category.name} ({category.image.name})'
                )
            self.stdout.write(
                self.style.NOTICE(
                    f'Run without --dry-run to actually clear {len(broken_images)} broken image reference(s)'
                )
            )
        else:
            # Actually clear the broken image references (set to None)
            self.stdout.write(
                self.style.WARNING(
                    f'Clearing {len(broken_images)} broken image references...'
                )
            )
            
            cleared_count = 0
            for category in broken_images:
                try:
                    category_name = category.name
                    category.image = None
                    category.save()
                    cleared_count += 1
                    if verbose:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'Cleared broken image: {category_name}'
                            )
                        )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(
                            f'Error clearing image for category ID {category.id}: {str(e)}'
                        )
                    )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully cleared {cleared_count} broken image references'
                )
            )
            
            # Show remaining categories with images
            remaining = Category.objects.filter(image__isnull=False).exclude(image='').count()
            self.stdout.write(
                f'Remaining categories with images: {remaining}'
            ) 