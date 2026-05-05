from django.contrib import admin
from .models import Category, Brand, Product, ProductImage, ProductReview, ProductVariant

admin.site.register(Category)
admin.site.register(Brand)

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'alt_text', 'is_feature')
    show_change_link = True

class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline]

admin.site.register(Product, ProductAdmin)
# Remove standalone ProductImage admin registration
# admin.site.register(ProductImage)
admin.site.register(ProductVariant)

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at', 'rating')
    search_fields = ('product__name', 'user__username', 'comment')
    list_editable = ('is_approved',)
    ordering = ('-created_at',)
