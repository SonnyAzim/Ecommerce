from django.core.management.base import BaseCommand
from django.core.files.storage import default_storage
from products.models import ProductImage, Brand, Category, ProductVariant
from core.models import Banner
from accounts.models import UserProfile
import os


class Command(BaseCommand):
    help = 'Clean up all broken image references across all models'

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
            self.style.SUCCESS('Starting comprehensive cleanup of all broken images...')
        )
        
        total_cleaned = 0
        
        # 1. Clean ProductImage records (delete them)
        self.stdout.write('\n=== Cleaning Product Images ===')
        product_images = ProductImage.objects.all()
        broken_product_images = []
        
        for product_image in product_images:
            if not default_storage.exists(product_image.image.name):
                broken_product_images.append(product_image)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken product image: {product_image.product.name} ({product_image.image.name})'
                        )
                    )
        
        if broken_product_images:
            if dry_run:
                self.stdout.write(f'Would delete {len(broken_product_images)} broken product images')
            else:
                for img in broken_product_images:
                    img.delete()
                self.stdout.write(
                    self.style.SUCCESS(f'Deleted {len(broken_product_images)} broken product images')
                )
                total_cleaned += len(broken_product_images)
        else:
            self.stdout.write('No broken product images found')
        
        # 2. Clean Brand logos (set to None)
        self.stdout.write('\n=== Cleaning Brand Logos ===')
        brands = Brand.objects.filter(logo__isnull=False).exclude(logo='')
        broken_brands = []
        
        for brand in brands:
            if not default_storage.exists(brand.logo.name):
                broken_brands.append(brand)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken brand logo: {brand.name} ({brand.logo.name})'
                        )
                    )
        
        if broken_brands:
            if dry_run:
                self.stdout.write(f'Would clear {len(broken_brands)} broken brand logos')
            else:
                for brand in broken_brands:
                    brand.logo = None
                    brand.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Cleared {len(broken_brands)} broken brand logos')
                )
                total_cleaned += len(broken_brands)
        else:
            self.stdout.write('No broken brand logos found')
        
        # 3. Clean Category images (set to None)
        self.stdout.write('\n=== Cleaning Category Images ===')
        categories = Category.objects.filter(image__isnull=False).exclude(image='')
        broken_categories = []
        
        for category in categories:
            if not default_storage.exists(category.image.name):
                broken_categories.append(category)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken category image: {category.name} ({category.image.name})'
                        )
                    )
        
        if broken_categories:
            if dry_run:
                self.stdout.write(f'Would clear {len(broken_categories)} broken category images')
            else:
                for category in broken_categories:
                    category.image = None
                    category.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Cleared {len(broken_categories)} broken category images')
                )
                total_cleaned += len(broken_categories)
        else:
            self.stdout.write('No broken category images found')
        
        # 4. Clean ProductVariant images (set to None)
        self.stdout.write('\n=== Cleaning Product Variant Images ===')
        variants = ProductVariant.objects.filter(image__isnull=False).exclude(image='')
        broken_variants = []
        
        for variant in variants:
            if not default_storage.exists(variant.image.name):
                broken_variants.append(variant)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken variant image: {variant.product.name} - {variant.color} - {variant.size} ({variant.image.name})'
                        )
                    )
        
        if broken_variants:
            if dry_run:
                self.stdout.write(f'Would clear {len(broken_variants)} broken variant images')
            else:
                for variant in broken_variants:
                    variant.image = None
                    variant.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Cleared {len(broken_variants)} broken variant images')
                )
                total_cleaned += len(broken_variants)
        else:
            self.stdout.write('No broken variant images found')
        
        # 5. Clean Banner images (set to None)
        self.stdout.write('\n=== Cleaning Banner Images ===')
        banners = Banner.objects.filter(image__isnull=False).exclude(image='')
        broken_banners = []
        
        for banner in banners:
            if not default_storage.exists(banner.image.name):
                broken_banners.append(banner)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken banner image: {banner.title} ({banner.image.name})'
                        )
                    )
        
        if broken_banners:
            if dry_run:
                self.stdout.write(f'Would clear {len(broken_banners)} broken banner images')
            else:
                for banner in broken_banners:
                    banner.image = None
                    banner.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Cleared {len(broken_banners)} broken banner images')
                )
                total_cleaned += len(broken_banners)
        else:
            self.stdout.write('No broken banner images found')
        
        # 6. Clean UserProfile images (set to None)
        self.stdout.write('\n=== Cleaning User Profile Images ===')
        profiles = UserProfile.objects.filter(profile_image__isnull=False).exclude(profile_image='')
        broken_profiles = []
        
        for profile in profiles:
            if not default_storage.exists(profile.profile_image.name):
                broken_profiles.append(profile)
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Broken profile image: {profile.user.username} ({profile.profile_image.name})'
                        )
                    )
        
        if broken_profiles:
            if dry_run:
                self.stdout.write(f'Would clear {len(broken_profiles)} broken profile images')
            else:
                for profile in broken_profiles:
                    profile.profile_image = None
                    profile.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Cleared {len(broken_profiles)} broken profile images')
                )
                total_cleaned += len(broken_profiles)
        else:
            self.stdout.write('No broken profile images found')
        
        # Summary
        self.stdout.write('\n' + '='*50)
        if dry_run:
            self.stdout.write(
                self.style.NOTICE(f'DRY RUN SUMMARY: Would clean up {total_cleaned} broken image references')
            )
            self.stdout.write(
                self.style.NOTICE('Run without --dry-run to actually perform the cleanup')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'CLEANUP COMPLETE: Cleaned up {total_cleaned} broken image references')
            )
        
        # Show final counts
        self.stdout.write('\n=== Final Counts ===')
        self.stdout.write(f'Product Images: {ProductImage.objects.count()}')
        self.stdout.write(f'Brands with logos: {Brand.objects.filter(logo__isnull=False).exclude(logo="").count()}')
        self.stdout.write(f'Categories with images: {Category.objects.filter(image__isnull=False).exclude(image="").count()}')
        self.stdout.write(f'Variants with images: {ProductVariant.objects.filter(image__isnull=False).exclude(image="").count()}')
        self.stdout.write(f'Banners with images: {Banner.objects.filter(image__isnull=False).exclude(image="").count()}')
        self.stdout.write(f'Profiles with images: {UserProfile.objects.filter(profile_image__isnull=False).exclude(profile_image="").count()}') 