from django.db import models
from ckeditor.fields import RichTextField
from .mixins import AutoSlugMixin

# Create your models here.

class Banner(models.Model):
    title = models.CharField(max_length=100)
    subtitle = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='banners/', blank=True, null=True)
    link = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)  # type: ignore[call-arg]

    def __str__(self):
        return self.title

class Page(AutoSlugMixin):
    title = models.CharField(max_length=100)
    # The slug field is inherited from AutoSlugMixin
    content = RichTextField()
    is_published = models.BooleanField(default=True)  # type: ignore[call-arg]

    slug_source_field = 'title'

    def __str__(self):
        return self.title

class PromoBanner(models.Model):
    title = models.CharField(max_length=100)
    message = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='promo_banners/', blank=True, null=True)
    link = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title

class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.email}) - {self.created_at:%Y-%m-%d %H:%M}"

class Announcement(models.Model):
    message = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message[:50]
