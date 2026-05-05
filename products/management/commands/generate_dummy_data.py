from django.core.management.base import BaseCommand
from products.models import Product, Category, Brand
from core.models import Banner
from django.core.files.base import ContentFile
from faker import Faker
import random
import io
from PIL import Image

fake = Faker()

# Helper to create a dummy image
def get_dummy_image(name='image.jpg'):
    file = io.BytesIO()
    image = Image.new('RGB', (300, 300), color=(random.randint(0,255), random.randint(0,255), random.randint(0,255)))
    image.save(file, 'JPEG')
    file.seek(0)
    return ContentFile(file.read(), name)

class Command(BaseCommand):
    help = 'Generate dummy data for products, categories, brands, banners, and featured products.'

    def handle(self, *args, **kwargs):
        # Create Brands
        brands = []
        for _ in range(5):
            brand = Brand.objects.create(
                name=fake.company(),
                logo=get_dummy_image(f"brand_{fake.uuid4()[:8]}.jpg")
            )
            brands.append(brand)
        self.stdout.write(self.style.SUCCESS(f'Created {len(brands)} brands.'))

        # Create Categories
        categories = []
        for _ in range(5):
            category = Category.objects.create(
                name=fake.word().capitalize(),
                image=get_dummy_image(f"cat_{fake.uuid4()[:8]}.jpg"),
                description=fake.sentence()
            )
            categories.append(category)
        self.stdout.write(self.style.SUCCESS(f'Created {len(categories)} categories.'))

        # Create Products
        products = []
        for _ in range(50):
            product = Product.objects.create(
                name=fake.unique.sentence(nb_words=3),
                category=random.choice(categories),
                brand=random.choice(brands),
                description=fake.text(),
                price=round(random.uniform(10, 500), 2),
                discount_price=round(random.uniform(5, 400), 2) if random.choice([True, False]) else None,
                stock=random.randint(1, 100),
                is_active=True
            )
            # Save the product first, then add and save the image
            product.save()
            img = get_dummy_image(f"prod_{fake.uuid4()[:8]}.jpg")
            product_image = product.images.create(
                image=img,
                alt_text=product.name,
                is_feature=True
            )
            product_image.save()
            products.append(product)
        self.stdout.write(self.style.SUCCESS(f'Created {len(products)} products.'))

        # Create Banners
        banners = []
        for _ in range(3):
            banner = Banner.objects.create(
                title=fake.catch_phrase(),
                image=get_dummy_image(f"banner_{fake.uuid4()[:8]}.jpg"),
                link=fake.url(),
                is_active=True
            )
            banners.append(banner)
        self.stdout.write(self.style.SUCCESS(f'Created {len(banners)} banners.'))

        self.stdout.write(self.style.SUCCESS('Dummy data generation complete!')) 