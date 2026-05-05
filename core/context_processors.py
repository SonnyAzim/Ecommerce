from .models import Announcement, Page

def announcement(request):
    ann = Announcement.objects.filter(is_active=True).order_by('-created_at').first()
    return {'announcement': ann}

def nav_pages(request):
    pages = Page.objects.filter(is_published=True).order_by('title')
    return {'nav_pages': pages} 