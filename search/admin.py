from django.contrib import admin
from .models import SearchHistory

@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('query', 'ip_address', 'created_at', 'is_suggestion')
    search_fields = ('query', 'ip_address')
    list_filter = ('created_at', 'is_suggestion')
