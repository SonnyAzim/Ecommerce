from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from checkout.models import Order

# Create your models here.

class ContactMessage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)  # type: ignore[call-arg]

    def __str__(self):
        return f"Message from {self.name}"

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    is_active = models.BooleanField(default=True)  # type: ignore[call-arg]

    def __str__(self):
        return self.question

class ReturnRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('refunded', 'Refunded'),
    ]
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reason = models.TextField()
    image = models.ImageField(upload_to='return_photos/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Return for Order {self.order.id}"  # type: ignore[attr-defined]

class OrderTracking(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    tracking_number = models.CharField(max_length=100)
    carrier = models.CharField(max_length=100)
    status = models.CharField(max_length=100)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Tracking {self.tracking_number} for Order {self.order.id}"  # type: ignore[attr-defined]

@receiver(post_save, sender=ReturnRequest)
def send_return_status_email(sender, instance, created, **kwargs):
    if not created:
        # Only send if status changed
        try:
            old = ReturnRequest.objects.get(pk=instance.pk)
        except ReturnRequest.DoesNotExist:
            old = None
        if old and old.status == instance.status:
            return
    subject = f"Your Return Request for Order #{instance.order.id} is now {instance.get_status_display()}"
    message = f"Hello {instance.user.username},\n\nYour return request for Order #{instance.order.id} is now: {instance.get_status_display()}.\n\nReason: {instance.reason}\n\nThank you."
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[instance.user.email],
        fail_silently=True,
    )
