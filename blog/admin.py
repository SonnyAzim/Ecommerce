from django.contrib import admin
from .models import BlogPost, Category, Tag, Comment
from ckeditor.widgets import CKEditorWidget
from django import forms
from django.utils.html import format_html

class BlogPostAdminForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = '__all__'
        widgets = {
            'content': CKEditorWidget(),
            'excerpt': forms.Textarea(attrs={'rows': 2}),
        }

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "user", "name", "email", "created_at", "is_approved", "content_preview")
    list_filter = ("is_approved", "created_at", "post")
    search_fields = ("content", "user__username", "name", "email")
    def content_preview(self, obj):
        return obj.content[:40] + ("..." if len(obj.content) > 40 else "")
    content_preview.short_description = "Content Preview"

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    form = BlogPostAdminForm
    list_display = ("title", "slug", "author", "category", "published_at", "is_published", "excerpt_short", "featured_image_tag")
    search_fields = ("title", "slug", "author__username", "excerpt", "meta_title", "meta_description")
    list_filter = ("is_published", "published_at", "category", "tags", "author")
    filter_horizontal = ("tags",)
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("featured_image_tag",)
    def excerpt_short(self, obj):
        return (obj.excerpt or obj.content)[:60] + ("..." if obj.excerpt or obj.content else "")
    excerpt_short.short_description = "Excerpt"
    def featured_image_tag(self, obj):
        if obj.featured_image:
            return format_html('<img src="{}" style="max-height:40px;">', obj.featured_image.url)
        return ""
    featured_image_tag.short_description = "Featured Image"
