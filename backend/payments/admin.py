from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count
from .models import Payment, Revenue, PricingConfig


@admin.register(PricingConfig)
class PricingConfigAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'is_active', 'base_fare', 'price_per_km',
        'get_revenue_split', 'surge_cap_multiplier', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['activate_configuration', 'duplicate_configuration']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Prix de base', {
            'fields': ('base_fare', 'price_per_km', 'price_per_min')
        }),
        ('Coûts d\'exploitation', {
            'fields': ('fuel_cost_per_km', 'time_cost_per_min', 'average_speed_kmh')
        }),
        ('Répartition des revenus', {
            'fields': (
                'driver_revenue_percentage',
                'owner_revenue_percentage',
                'platform_revenue_percentage'
            ),
            'description': 'La somme des pourcentages doit être égale à 100%'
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
    
    def get_revenue_split(self, obj):
        """Afficher la répartition des revenus"""
        return f"D:{obj.driver_revenue_percentage}% | O:{obj.owner_revenue_percentage}% | P:{obj.platform_revenue_percentage}%"
    get_revenue_split.short_description = "Répartition revenus"
    
    def save_model(self, request, obj, form, change):
        """Désactiver les autres configs si celle-ci est active"""
        if obj.is_active:
            PricingConfig.objects.exclude(pk=obj.pk).update(is_active=False)
        super().save_model(request, obj, form, change)
    
    def activate_configuration(self, request, queryset):
        """Activer une configuration et désactiver les autres"""
        if queryset.count() != 1:
            self.message_user(request, "Veuillez sélectionner exactement une configuration à activer.", level='warning')
            return
        
        config = queryset.first()
        PricingConfig.objects.exclude(pk=config.pk).update(is_active=False)
        config.is_active = True
        config.save()
        self.message_user(request, f"Configuration '{config.name}' activée avec succès.")
    activate_configuration.short_description = "Activer la configuration sélectionnée"
    
    def duplicate_configuration(self, request, queryset):
        """Dupliquer une configuration"""
        if queryset.count() != 1:
            self.message_user(request, "Veuillez sélectionner exactement une configuration à dupliquer.", level='warning')
            return
        
        config = queryset.first()
        config.pk = None
        config.is_active = False
        config.name = f"{config.name} (Copie)"
        config.save()
        self.message_user(request, f"Configuration dupliquée : '{config.name}'")
    duplicate_configuration.short_description = "Dupliquer la configuration"


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'get_service_type', 'amount', 'method', 'status',
        'has_revenue', 'payment_date', 'created_at'
    ]
    list_filter = ['status', 'method', 'created_at', 'payment_date']
    search_fields = ['transaction_id', 'id']
    readonly_fields = ['created_at', 'updated_at', 'get_revenue_link']
    actions = ['mark_as_completed', 'export_payment_summary']
    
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
        ('Revenu associé', {
            'fields': ('get_revenue_link',),
            'description': 'Le revenu est créé automatiquement lorsque le paiement est marqué comme COMPLETED'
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
    
    def has_revenue(self, obj):
        """Indique si le paiement a un revenu associé"""
        try:
            return obj.revenue is not None
        except Revenue.DoesNotExist:
            return False
    has_revenue.boolean = True
    has_revenue.short_description = "Revenu créé"
    
    def get_revenue_link(self, obj):
        """Lien vers le revenu associé"""
        from django.urls import reverse
        from django.utils.html import format_html
        
        try:
            revenue = obj.revenue
            url = reverse('admin:payments_revenue_change', args=[revenue.id])
            total = revenue.driver_amount + revenue.owner_amount + revenue.platform_amount
            return format_html(
                '<a href="{}">Revenu #{} - {} FC</a>',
                url, revenue.id, total
            )
        except Revenue.DoesNotExist:
            if obj.status == 'COMPLETED':
                return format_html('<span style="color: red;">⚠️ Aucun revenu (devrait être créé)</span>')
            else:
                return format_html('<span style="color: gray;">Aucun revenu (paiement non complété)</span>')
    get_revenue_link.short_description = "Revenu associé"
    
    def mark_as_completed(self, request, queryset):
        """Marquer les paiements comme complétés"""
        from django.utils import timezone
        
        pending_payments = queryset.filter(status='PENDING')
        count = pending_payments.count()
        
        if count == 0:
            self.message_user(request, "Aucun paiement en attente sélectionné.", level='warning')
            return
        
        for payment in pending_payments:
            payment.status = 'COMPLETED'
            payment.payment_date = timezone.now()
            payment.save()  # This triggers the signal to create revenue
        
        self.message_user(request, f"{count} paiement(s) marqué(s) comme complété(s).")
    mark_as_completed.short_description = "Marquer comme complété"
    
    def export_payment_summary(self, request, queryset):
        """Afficher un résumé des paiements sélectionnés"""
        from django.db.models import Sum, Count
        
        stats = queryset.aggregate(
            total_amount=Sum('amount'),
            count=Count('id')
        )
        
        by_status = queryset.values('status').annotate(
            count=Count('id'),
            total=Sum('amount')
        )
        
        summary = f"Total: {stats['count']} paiements, {stats['total_amount']} FC | "
        summary += " | ".join([f"{s['status']}: {s['count']} ({s['total']} FC)" for s in by_status])
        
        self.message_user(request, summary)
    export_payment_summary.short_description = "Afficher le résumé"


@admin.register(Revenue)
class RevenueAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'get_payment_link', 'get_total_amount', 'get_breakdown',
        'get_percentages', 'period', 'created_at'
    ]
    list_filter = ['period', 'type', 'created_at']
    search_fields = ['id', 'payment__id', 'payment__transaction_id']
    readonly_fields = [
        'payment', 'driver', 'owner',
        'driver_amount', 'owner_amount', 'platform_amount',
        'driver_percentage', 'owner_percentage', 'platform_percentage',
        'amount', 'type', 'period', 'created_at', 'updated_at',
        'ride', 'delivery'
    ]
    date_hierarchy = 'period'
    actions = ['calculate_revenue_summary']
    
    fieldsets = (
        ('Paiement source', {
            'fields': ('payment',)
        }),
        ('Bénéficiaires', {
            'fields': ('driver', 'owner')
        }),
        ('Répartition des montants', {
            'fields': (
                'amount',
                'driver_amount',
                'owner_amount',
                'platform_amount'
            )
        }),
        ('Pourcentages appliqués', {
            'fields': (
                'driver_percentage',
                'owner_percentage',
                'platform_percentage'
            ),
            'description': 'Pourcentages de la configuration de tarification au moment de la création'
        }),
        ('Service associé', {
            'fields': ('type', 'ride', 'delivery')
        }),
        ('Métadonnées', {
            'fields': ('period', 'created_at', 'updated_at')
        }),
    )
    
    def has_add_permission(self, request):
        """Les revenus ne peuvent pas être créés manuellement"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Les revenus ne peuvent pas être supprimés manuellement"""
        return False
    
    def get_payment_link(self, obj):
        """Lien vers le paiement"""
        from django.urls import reverse
        from django.utils.html import format_html
        
        if obj.payment:
            url = reverse('admin:payments_payment_change', args=[obj.payment.id])
            return format_html(
                '<a href="{}">Paiement #{}</a>',
                url, obj.payment.id
            )
        return "N/A"
    get_payment_link.short_description = "Paiement"
    
    def get_total_amount(self, obj):
        """Calculer le montant total"""
        total = obj.driver_amount + obj.owner_amount + obj.platform_amount
        return f"{total} FC"
    get_total_amount.short_description = "Montant total"
    
    def get_breakdown(self, obj):
        """Afficher la répartition des montants"""
        return f"D:{obj.driver_amount} | O:{obj.owner_amount} | P:{obj.platform_amount}"
    get_breakdown.short_description = "Répartition (FC)"
    
    def get_percentages(self, obj):
        """Afficher les pourcentages"""
        return f"D:{obj.driver_percentage}% | O:{obj.owner_percentage}% | P:{obj.platform_percentage}%"
    get_percentages.short_description = "Pourcentages"
    
    def calculate_revenue_summary(self, request, queryset):
        """Calculer un résumé des revenus sélectionnés"""
        stats = queryset.aggregate(
            total=Sum('amount'),
            driver_total=Sum('driver_amount'),
            owner_total=Sum('owner_amount'),
            platform_total=Sum('platform_amount'),
            count=Count('id')
        )
        
        summary = (
            f"Résumé de {stats['count']} revenus: "
            f"Total: {stats['total']} FC | "
            f"Chauffeurs: {stats['driver_total']} FC | "
            f"Propriétaires: {stats['owner_total']} FC | "
            f"Plateforme: {stats['platform_total']} FC"
        )
        
        self.message_user(request, summary)
    calculate_revenue_summary.short_description = "Calculer le résumé"
