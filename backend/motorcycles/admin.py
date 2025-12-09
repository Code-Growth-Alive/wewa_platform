from django.contrib import admin
from .models import Motorcycle

@admin.register(Motorcycle)
class MotorcycleAdmin(admin.ModelAdmin):
    list_display = ['plate_number', 'brand', 'owner', 'assigned_driver', 'is_active', 'created_at']
    list_filter = ['is_active', 'brand', 'created_at']
    search_fields = ['plate_number', 'brand', 'owner__user__email']
    raw_id_fields = ['owner', 'assigned_driver']