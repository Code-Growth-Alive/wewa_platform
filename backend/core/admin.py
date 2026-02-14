from django.contrib import admin
from .models import Location, Rating, Promotion


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['id', 'latitude', 'longitude', 'address', 'created_at']
    search_fields = ['address']


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['id', 'rider', 'driver', 'score', 'created_at']
    search_fields = ['rider__user__email', 'driver__user__email']


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ['code', 'type', 'discount', 'is_active', 'current_uses', 'max_uses']
    search_fields = ['code']


