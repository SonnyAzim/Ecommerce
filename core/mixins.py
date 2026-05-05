from django.db import models
from django.utils.text import slugify

class AutoSlugMixin(models.Model):
    """
    An abstract base class that automatically generates a unique slug 
    from a specified field when the model is saved.
    
    Subclasses must define a `slug_source_field` attribute pointing to 
    the name of the field to create the slug from (e.g., 'name' or 'title').
    """
    slug = models.SlugField(unique=True, blank=True)

    # Subclasses should override this to specify which field generates the slug
    slug_source_field = 'name' 

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            # Get the value from the specified source field dynamically
            source_value = getattr(self, self.slug_source_field, '')
            base_slug = slugify(source_value)
            slug = base_slug
            counter = 1
            
            # Check for existing objects with the same slug, excluding self
            model_class = self.__class__
            while model_class.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
            
        super().save(*args, **kwargs)
