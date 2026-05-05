from django.contrib import admin
from .models import ContactMessage, FAQ, ReturnRequest, OrderTracking

admin.site.register(ContactMessage)
admin.site.register(FAQ)
admin.site.register(ReturnRequest)
admin.site.register(OrderTracking)
