from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from products.models import Product
from coupons.models import Coupon

# Create your models here.

class Address(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    is_default_shipping = models.BooleanField(default=False)  # type: ignore[call-arg]
    is_default_billing = models.BooleanField(default=False)  # type: ignore[call-arg]

    def __str__(self):
        return f"{self.name}, {self.address_line1}"

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    shipping_address = models.ForeignKey(Address, related_name='shipping_orders', on_delete=models.SET_NULL, null=True)
    billing_address = models.ForeignKey(Address, related_name='billing_orders', on_delete=models.SET_NULL, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    discount_code = models.CharField(max_length=20, blank=True, null=True)
    coupon = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, blank=True)
    payment_status = models.CharField(max_length=50, blank=True)
    tracking_number = models.CharField(max_length=100, blank=True, null=True)
    tracking_url = models.URLField(blank=True, null=True)
    # Cancellation/Return fields
    cancellation_requested = models.BooleanField(default=False)
    cancellation_reason = models.TextField(blank=True, null=True)
    cancellation_status = models.CharField(max_length=20, choices=[('pending','Pending'),('approved','Approved'),('denied','Denied')], blank=True, null=True)
    return_requested = models.BooleanField(default=False)
    return_reason = models.TextField(blank=True, null=True)
    return_status = models.CharField(max_length=20, choices=[('pending','Pending'),('approved','Approved'),('denied','Denied')], blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.id}"  # type: ignore[attr-defined]

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)  # type: ignore[call-arg]
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

@receiver(post_save, sender=Order)
def send_order_status_email(sender, instance, created, **kwargs):
    if created:
        return  # Only send on status change, not creation
    try:
        old = Order.objects.get(pk=instance.pk)
    except Order.DoesNotExist:
        old = None
    if old and old.status == instance.status:
        return
    if instance.status in ['shipped', 'delivered']:
        subject = f"Your Order #{instance.id} is now {instance.status.capitalize()}"
        to_email = instance.user.email if instance.user else None
        if not to_email:
            return
        html_content = render_to_string('checkout/email_order_status_update.html', {'order': instance, 'user': instance.user})
        send_mail(
            subject,
            '',
            settings.DEFAULT_FROM_EMAIL,
            [to_email],
            html_message=html_content,
            fail_silently=True,
        )
