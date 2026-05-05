from django.contrib import admin
from .models import Cart, CartItem, DiscountCode

admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(DiscountCode)
