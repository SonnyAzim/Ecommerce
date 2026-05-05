from django.contrib import admin
from .models import Banner
from django.utils.html import format_html
from django.urls import reverse

@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ("title", "active", "start_date", "end_date", "order", "image_preview")
    list_filter = ("active", "start_date", "end_date")
    search_fields = ("title", "message")
    ordering = ("order", "-start_date")
    readonly_fields = ("image_preview",)

    def changelist_view(self, request, extra_context=None):
        if extra_context is None:
            extra_context = {}
        extra_context['custom_upload_link'] = reverse('banner_create')
        return super().changelist_view(request, extra_context=extra_context)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 60px; max-width: 200px;" />', obj.image.url)
        return "-"
    image_preview.short_description = "Image Preview" 