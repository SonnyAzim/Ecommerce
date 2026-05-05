from django import template
from banners.models import Banner
from django.utils import timezone
from django.db.models import Q

register = template.Library()

@register.simple_tag
def get_active_banners():
    now = timezone.now()
    return Banner.objects.filter(
        active=True,
        start_date__lte=now
    ).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=now)
    ).order_by('order', '-start_date') 