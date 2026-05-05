from django.contrib import admin
from .models import UserProfile, Wishlist, PaymentMethod

admin.site.register(UserProfile)
admin.site.register(Wishlist)
admin.site.register(PaymentMethod)
