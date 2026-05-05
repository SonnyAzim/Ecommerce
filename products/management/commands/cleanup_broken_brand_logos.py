from django.core.management.base import BaseCommand
from django.core.files.storage import default_storage
from products.models import Brand
import os


class Command(BaseCommand):
    help = 'Clean up Brand records with broken or missing logo files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be cleaned without actually cleaning',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed information about each broken logo',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        verbose = options['verbose']
        
        self.stdout.write(
            self.style.SUCCESS('Starting cleanup of broken brand logos...')
        )
        
        # Get all Brand records with logos
        brands = Brand.objects.filter(logo__isnull=False).exclude(logo='')
        broken_logos = []
        total_brands = brands.count()
        
        self.stdout.write(f'Checking {total_brands} brand logos...')
        
        for brand in brands:
            logo_path = brand.logo.name
            
            # Check if the logo file actually exists
            if not default_storage.exists(logo_path):
                broken_logos.append(brand)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken logo found: ID {brand.id}, '
                            f'Brand: {brand.name}, '
                            f'Path: {logo_path}'
                        )
                    )
        
        if not broken_logos:
            self.stdout.write(
                self.style.SUCCESS('No broken brand logos found! All logos are valid.')
            )
            return
        
        self.stdout.write(
            self.style.WARNING(
                f'Found {len(broken_logos)} broken logo(s) out of {total_brands} total brand logos'
            )
        )
        
        if dry_run:
            self.stdout.write(
                self.style.NOTICE(
                    'DRY RUN: Would clear the following broken logo references:'
                )
            )
            for brand in broken_logos:
                self.stdout.write(
                    f'  - ID {brand.id}: {brand.name} ({brand.logo.name})'
                )
            self.stdout.write(
                self.style.NOTICE(
                    f'Run without --dry-run to actually clear {len(broken_logos)} broken logo reference(s)'
                )
            )
        else:
            # Actually clear the broken logo references (set to None)
            self.stdout.write(
                self.style.WARNING(
                    f'Clearing {len(broken_logos)} broken logo references...'
                )
            )
            
            cleared_count = 0
            for brand in broken_logos:
                try:
                    brand_name = brand.name
                    brand.logo = None
                    brand.save()
                    cleared_count += 1
                    if verbose:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'Cleared broken logo: {brand_name}'
                            )
                        )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(
                            f'Error clearing logo for brand ID {brand.id}: {str(e)}'
                        )
                    )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully cleared {cleared_count} broken logo references'
                )
            )
            
            # Show remaining brands with logos
            remaining = Brand.objects.filter(logo__isnull=False).exclude(logo='').count()
            self.stdout.write(
                f'Remaining brands with logos: {remaining}'
            ) 