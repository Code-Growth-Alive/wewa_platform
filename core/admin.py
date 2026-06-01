from django.contrib import admin
from .models import Location, Promotion


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['id', 'latitude', 'longitude', 'address', 'created_at']
    search_fields = ['address']

@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ['code', 'type', 'discount', 'is_active', 'current_uses', 'max_uses']
    search_fields = ['code']


