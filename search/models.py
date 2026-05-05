from django.db import models

class SearchHistory(models.Model):
    query = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_suggestion = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.query} ({self.created_at})"
