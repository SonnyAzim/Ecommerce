from django.contrib import admin
from .models import Address, Order, OrderItem

admin.site.register(Address)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'total', 'tracking_number', 'tracking_url', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('id', 'user__username', 'tracking_number')
    readonly_fields = ('created_at', 'updated_at')
    fields = ('user', 'shipping_address', 'billing_address', 'total', 'discount_code', 'status', 'payment_method', 'payment_status', 'tracking_number', 'tracking_url', 'created_at', 'updated_at')

admin.site.register(OrderItem)
