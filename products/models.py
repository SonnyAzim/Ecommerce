from django.db import models
from django.contrib.auth import get_user_model
from core.mixins import AutoSlugMixin

# Predefined choices for color and size
COLOR_CHOICES = [
    ('red', 'Red'),
    ('blue', 'Blue'),
    ('green', 'Green'),
    ('black', 'Black'),
    ('white', 'White'),
]

SIZE_CHOICES = [
    ('XS', 'Extra Small'),
    ('S', 'Small'),
    ('M', 'Medium'),
    ('L', 'Large'),
    ('XL', 'Extra Large'),
]

class Category(AutoSlugMixin):
    name = models.CharField(max_length=100)
    # slug inherited from AutoSlugMixin
    parent = models.ForeignKey('self', null=True, blank=True, related_name='subcategories', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    description = models.TextField(blank=True)

    slug_source_field = 'name'

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name

class Brand(AutoSlugMixin):
    name = models.CharField(max_length=100)
    # slug inherited from AutoSlugMixin
    logo = models.ImageField(upload_to='brand_logos/', blank=True, null=True)

    slug_source_field = 'name'

    def __str__(self):
        return self.name

class Product(AutoSlugMixin):
    name = models.CharField(max_length=200)
    # slug inherited from AutoSlugMixin
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    brand = models.ForeignKey(Brand, related_name='products', on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    slug_source_field = 'name'

    def get_recommendations(self, limit=4):
        recommendations = list(Product.objects.filter(
            is_active=True,
            category=self.category
        ).exclude(id=self.id)[:limit])
        
        if len(recommendations) < limit and self.brand:
            needed = limit - len(recommendations)
            brand_products = Product.objects.filter(
                is_active=True,
                brand=self.brand
            ).exclude(id__in=[self.id] + [p.id for p in recommendations])[:needed]
            recommendations += list(brand_products)
            
        if len(recommendations) < limit:
            needed = limit - len(recommendations)
            random_products = Product.objects.filter(
                is_active=True
            ).exclude(id__in=[self.id] + [p.id for p in recommendations]).order_by('?')[:needed]
            recommendations += list(random_products)
            
        return recommendations

    def get_variant_data(self):
        variants = self.variants.all()
        variant_dicts = [
            {
                'id': v.id,
                'color': v.color,
                'size': v.size,
                'stock': v.stock,
                'price': str(v.price),
                'discount_price': str(v.discount_price) if v.discount_price is not None else None,
                'image': v.image.url if v.image else None,
            }
            for v in variants
        ]
        variant_images = [v.image.url for v in variants if v.image]
        available_colors = variants.values_list('color', flat=True).distinct()
        available_sizes = variants.values_list('size', flat=True).distinct()
        return variant_dicts, variant_images, available_colors, available_sizes

    def __str__(self):
        return self.name

class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='product_images/')
    alt_text = models.CharField(max_length=255, blank=True)
    is_feature = models.BooleanField(default=False)

    def __str__(self):
        return f"Image for {self.product.name}"

class ProductReview(models.Model):
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    user = models.ForeignKey(get_user_model(), related_name='reviews', on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)

    def __str__(self):
        return f"Review by {self.user} for {self.product.name}"

# ProductVariant model for color/size variants
class ProductVariant(models.Model):
    product = models.ForeignKey(Product, related_name='variants', on_delete=models.CASCADE)
    color = models.CharField(max_length=20, choices=COLOR_CHOICES)
    size = models.CharField(max_length=5, choices=SIZE_CHOICES)
    stock = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    image = models.ImageField(upload_to='product_images/', blank=True, null=True)

    class Meta:
        unique_together = ('product', 'color', 'size')

    def __str__(self):
        return f"{self.product.name} - {self.color} - {self.size}"
