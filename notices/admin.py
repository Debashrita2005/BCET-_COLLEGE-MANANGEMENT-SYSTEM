from django.contrib import admin
from .models import Notice


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'published_date', 'expiry_date', 'is_active', 'created_by')
    list_filter = ('category', 'is_active', 'published_date')
    search_fields = ('title', 'description')
