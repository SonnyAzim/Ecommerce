from django.contrib import admin
from .models import Banner, Page, PromoBanner, ContactMessage, Announcement
from ckeditor.widgets import CKEditorWidget
from django import forms

admin.site.register(Banner)
admin.site.register(PromoBanner)

class PageAdminForm(forms.ModelForm):
    class Meta:
        model = Page
        fields = '__all__'
        widgets = {
            'content': CKEditorWidget(),
        }

@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    form = PageAdminForm
    list_display = ('title', 'slug', 'is_published')
    search_fields = ('title', 'slug')
    list_filter = ('is_published',)

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    search_fields = ('name', 'email', 'message')
    list_filter = ('created_at',)

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('message', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('message',)
