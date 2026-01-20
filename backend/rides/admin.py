from django.contrib import admin
from .models import Ride, Delivery


@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'customer', 'driver', 'status', 'estimated_price',
        'final_price', 'distance', 'request_time', 'created_at'
    ]
    list_filter = ['status', 'request_time', 'created_at']
    search_fields = ['customer__user__email', 'driver__user__email', 'id']
    readonly_fields = ['request_time', 'accepted_time', 'start_time', 'end_time', 'created_at', 'updated_at']
    date_hierarchy = 'request_time'
    
    fieldsets = (
        ('Participants', {
            'fields': ('customer', 'driver')
        }),
        ('Itinéraire', {
            'fields': ('pickup_location', 'destination', 'distance')
        }),
        ('Prix', {
            'fields': ('estimated_price', 'final_price')
        }),
        ('État', {
            'fields': ('status', 'cancellation_reason')
        }),
        ('Dates', {
            'fields': ('request_time', 'accepted_time', 'start_time', 'end_time', 'created_at', 'updated_at')
        }),
    )


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'customer', 'driver', 'status', 'estimated_price',
        'final_price', 'distance', 'request_time', 'package_type', 'created_at'
    ]
    list_filter = ['status', 'package_type', 'request_time', 'created_at']
    search_fields = ['customer__user__email', 'driver__user__email', 'id', 'recipient_name']
    readonly_fields = ['request_time', 'accepted_time', 'pickup_time', 'delivery_time', 'created_at', 'updated_at']
    date_hierarchy = 'request_time'
    
    fieldsets = (
        ('Participants', {
            'fields': ('customer', 'driver')
        }),
        ('Itinéraire', {
            'fields': ('pickup_point', 'delivery_point', 'distance')
        }),
        ('Colis', {
            'fields': ('package_type', 'package_description', 'package_weight', 'package_value')
        }),
        ('Destinataire', {
            'fields': ('recipient_name', 'recipient_phone')
        }),
        ('Prix', {
            'fields': ('estimated_price', 'final_price')
        }),
        ('État', {
            'fields': ('status', 'cancellation_reason')
        }),
        ('Dates', {
            'fields': ('request_time', 'accepted_time', 'pickup_time', 'delivery_time', 'created_at', 'updated_at')
        }),
    )
