from django.contrib import admin
from .models import Payment, Revenue, PricingConfig


@admin.register(PricingConfig)
class PricingConfigAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'is_active', 'yango_base_fare', 'yango_price_per_km',
        'surge_cap_multiplier', 'created_at', 'updated_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Prix de référence Yango', {
            'fields': ('yango_base_fare', 'yango_price_per_km', 'yango_price_per_min')
        }),
        ('Coûts d\'exploitation', {
            'fields': ('fuel_cost_per_km', 'time_cost_per_min', 'average_speed_kmh')
        }),
        ('Limites de surge', {
            'fields': ('surge_cap_multiplier',)
        }),
        ('Marges de profit par distance', {
            'fields': (
                'margin_tier_1_3_km',
                'margin_tier_4_6_km',
                'margin_tier_7_10_km',
                'margin_tier_11_15_km',
                'margin_tier_16_plus_km'
            )
        }),
        ('Multiplicateurs de trafic', {
            'fields': (
                'traffic_light',
                'traffic_normal',
                'traffic_moderate',
                'traffic_heavy',
                'traffic_peak'
            )
        }),
        ('Multiplicateurs de demande', {
            'fields': (
                'demand_low',
                'demand_normal',
                'demand_medium',
                'demand_high',
                'demand_surge'
            )
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Désactiver les autres configs si celle-ci est active"""
        if obj.is_active:
            PricingConfig.objects.exclude(pk=obj.pk).update(is_active=False)
        super().save_model(request, obj, form, change)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'get_service_type', 'amount', 'method', 'status',
        'payment_date', 'created_at'
    ]
    list_filter = ['status', 'method', 'created_at', 'payment_date']
    search_fields = ['transaction_id', 'id']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Service', {
            'fields': ('ride', 'delivery')
        }),
        ('Paiement', {
            'fields': ('amount', 'method', 'status', 'transaction_id', 'payment_date')
        }),
        ('Promotion', {
            'fields': ('promotion', 'discount_amount')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def get_service_type(self, obj):
        if obj.ride:
            return f"Course #{obj.ride.id}"
        elif obj.delivery:
            return f"Livraison #{obj.delivery.id}"
        return "N/A"
    get_service_type.short_description = "Service"


@admin.register(Revenue)
class RevenueAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'get_recipient', 'amount', 'type', 'period', 'created_at'
    ]
    list_filter = ['type', 'period', 'created_at']
    search_fields = ['id']
    readonly_fields = ['created_at']
    date_hierarchy = 'period'
    
    fieldsets = (
        ('Bénéficiaire', {
            'fields': ('driver', 'owner')
        }),
        ('Revenu', {
            'fields': ('amount', 'type', 'period')
        }),
        ('Service associé', {
            'fields': ('ride', 'delivery')
        }),
        ('Métadonnées', {
            'fields': ('created_at',)
        }),
    )
    
    def get_recipient(self, obj):
        if obj.driver:
            return f"Chauffeur: {obj.driver}"
        elif obj.owner:
            return f"Propriétaire: {obj.owner}"
        return "N/A"
    get_recipient.short_description = "Bénéficiaire"
