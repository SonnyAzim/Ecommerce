from django.db import models
from django.conf import settings
from django.contrib.auth.models import Group
from products.models import Product, Category

# Create your models here.

class Coupon(models.Model):
    DISCOUNT_TYPE_CHOICES = [
        ('percent', 'Percentage'),
        ('amount', 'Fixed Amount'),
    ]

    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    active = models.BooleanField(default=True)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(null=True, blank=True, help_text="Max uses (leave blank for unlimited)")
    used_count = models.PositiveIntegerField(default=0)
    minimum_order_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    allowed_users = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, help_text="Users allowed to use this coupon")
    allowed_groups = models.ManyToManyField(Group, blank=True, help_text="Groups allowed to use this coupon")
    allowed_products = models.ManyToManyField(Product, blank=True, help_text="Products eligible for this coupon")
    allowed_categories = models.ManyToManyField(Category, blank=True, help_text="Categories eligible for this coupon")

    def __str__(self):
        return self.code

class CouponUsage(models.Model):
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('coupon', 'user')

    def __str__(self):
        return f"{self.user} used {self.coupon.code}"
