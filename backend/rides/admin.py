from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Ride, Delivery


@admin.register(Ride)
class RideAdmin(SimpleHistoryAdmin):
    list_display = [
        'id', 'customer', 'driver', 'status', 'estimated_price',
        'final_price', 'distance', 'request_time', 'created_at'
    ]
    list_filter = ['status', 'request_time', 'created_at']
    search_fields = ['customer__user__email', 'driver__user__email', 'id']
    readonly_fields = ['request_time', 'accepted_time', 'start_time', 'end_time', 'created_at', 'updated_at']
    date_hierarchy = 'request_time'
    history_list_display = ['status', 'estimated_price', 'final_price']
    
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
class DeliveryAdmin(SimpleHistoryAdmin):
    list_display = [
        'id', 'customer', 'driver', 'status', 'cost',
        'distance', 'order_time', 'recipient_name', 'created_at'
    ]
    list_filter = ['status', 'order_time', 'created_at']
    search_fields = ['customer__user__email', 'driver__user__email', 'id', 'recipient_name']
    readonly_fields = ['order_time', 'accepted_time', 'pickup_time', 'delivery_time', 'created_at', 'updated_at']
    date_hierarchy = 'order_time'
    history_list_display = ['status', 'cost']
    
    fieldsets = (
        ('Participants', {
            'fields': ('customer', 'driver')
        }),
        ('Itinéraire', {
            'fields': ('pickup_point', 'delivery_point', 'distance')
        }),
        ('Colis', {
            'fields': ('package_description',)
        }),
        ('Destinataire', {
            'fields': ('recipient_name', 'recipient_phone')
        }),
        ('Prix', {
            'fields': ('cost',)
        }),
        ('État', {
            'fields': ('status',)
        }),
        ('Dates', {
            'fields': ('order_time', 'accepted_time', 'pickup_time', 'delivery_time', 'estimated_delivery_time', 'created_at', 'updated_at')
        }),
    )
