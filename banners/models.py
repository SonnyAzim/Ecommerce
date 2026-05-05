from django.db import models
from django.utils import timezone
from versatileimagefield.fields import VersatileImageField

class Banner(models.Model):
    title = models.CharField(max_length=100, blank=True, help_text="Optional title for admin use.")
    message = models.TextField(help_text="Banner message or HTML content.")
    image = VersatileImageField(upload_to='banners/', blank=True, null=True, help_text="Optional banner image.")
    link = models.URLField(blank=True, null=True, help_text="Optional link for clickable banners.")
    active = models.BooleanField(help_text="Should this banner be shown?")
    start_date = models.DateTimeField(default=timezone.now, help_text="Banner becomes visible at this time.")
    end_date = models.DateTimeField(blank=True, null=True, help_text="Banner is hidden after this time.")
    order = models.PositiveIntegerField(help_text="Display order (lower = first).")
    
    class Meta:
        ordering = ['order', '-start_date']

    def is_visible(self):
        now = timezone.now()
        if not self.active:
            return False
        if self.start_date and self.start_date > now:
            return False
        if self.end_date and self.end_date < now:
            return False
        return True

    def __str__(self):
        msg = self.message if isinstance(self.message, str) else str(self.message)
        return self.title or msg[:30] 