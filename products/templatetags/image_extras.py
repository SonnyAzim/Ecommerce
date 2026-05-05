from django import template
import os
from django.conf import settings

register = template.Library()

@register.filter
def file_exists(image_field):
    """
    Returns True if the image file exists on disk, False otherwise.
    """
    if not image_field:
        return False
    try:
        file_path = image_field.path
    except (ValueError, AttributeError):
        return False
    return os.path.isfile(file_path) 