"""
Management command to initialize default pricing configuration.
This creates a default PricingConfig if none exists.
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from payments.models import PricingConfig
from decimal import Decimal


class Command(BaseCommand):
    help = 'Initialize default pricing configuration for the platform'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset pricing configuration (deletes existing and creates new)',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        reset = options.get('reset', False)
        
        if reset:
            # Delete all existing configurations
            deleted_count = PricingConfig.objects.all().count()
            PricingConfig.objects.all().delete()
            self.stdout.write(
                self.style.WARNING(f'Deleted {deleted_count} existing pricing configuration(s)')
            )
        
        # Check if any active configuration exists
        existing_config = PricingConfig.objects.filter(is_active=True).first()
        
        if existing_config and not reset:
            self.stdout.write(
                self.style.WARNING(
                    f'Active pricing configuration already exists: {existing_config.name}'
                )
            )
            self.stdout.write(
                self.style.NOTICE('Use --reset flag to delete and recreate')
            )
            return
        
        # Create default pricing configuration
        config = PricingConfig.objects.create(
            name="Configuration Standard WEWA",
            description="Configuration de tarification par défaut pour la plateforme WEWA",
            
            # Prix de base
            base_fare=Decimal('2000.00'),      # 2000 CDF de base
            price_per_km=Decimal('500.00'),    # 500 CDF par km
            price_per_min=Decimal('100.00'),   # 100 CDF par minute
            
            # Limite de surge pricing (max +15%)
            surge_cap_multiplier=Decimal('1.15'),
            
            # Coûts d'exploitation
            fuel_cost_per_km=Decimal('70.00'),    # 70 CDF par km
            time_cost_per_min=Decimal('21.00'),   # 21 CDF par minute
            
            # Vitesse moyenne
            average_speed_kmh=Decimal('25.00'),   # 25 km/h en ville
            
            # Marges de profit par palier de distance
            margin_tier_1_3_km=Decimal('0.10'),    # 10% pour 1-3 km
            margin_tier_4_6_km=Decimal('0.15'),    # 15% pour 4-6 km
            margin_tier_7_10_km=Decimal('0.20'),   # 20% pour 7-10 km
            margin_tier_11_15_km=Decimal('0.25'),  # 25% pour 11-15 km
            margin_tier_16_plus_km=Decimal('0.28'), # 28% pour 16+ km
            
            # Multiplicateurs de trafic
            traffic_light=Decimal('1.0'),      # Pas de majoration
            traffic_normal=Decimal('1.15'),    # +15%
            traffic_moderate=Decimal('1.25'),  # +25%
            traffic_heavy=Decimal('1.35'),     # +35%
            traffic_peak=Decimal('1.40'),      # +40%
            
            # Multiplicateurs de demande
            demand_low=Decimal('0.90'),        # -10%
            demand_normal=Decimal('1.0'),      # Standard
            demand_medium=Decimal('1.15'),     # +15%
            demand_high=Decimal('1.30'),       # +30%
            demand_surge=Decimal('1.50'),      # +50%
            
            # Répartition des revenus (total = 100%)
            driver_revenue_percentage=Decimal('75.00'),    # 75% pour le chauffeur
            owner_revenue_percentage=Decimal('15.00'),     # 15% pour le propriétaire
            platform_revenue_percentage=Decimal('10.00'),  # 10% pour la plateforme
            
            is_active=True
        )
        
        self.stdout.write(
            self.style.SUCCESS(f'✓ Pricing configuration created successfully: {config.name}')
        )
        
        # Display configuration summary
        self.stdout.write('\n' + '=' * 70)
        self.stdout.write(self.style.SUCCESS('PRICING CONFIGURATION SUMMARY'))
        self.stdout.write('=' * 70)
        
        self.stdout.write('\nBase Pricing:')
        self.stdout.write(f'  • Base Fare: {config.base_fare} CDF')
        self.stdout.write(f'  • Price per KM: {config.price_per_km} CDF')
        self.stdout.write(f'  • Price per Minute: {config.price_per_min} CDF')
        
        self.stdout.write('\nSurge Pricing:')
        self.stdout.write(f'  • Maximum Surge Multiplier: {config.surge_cap_multiplier}x (max +{(float(config.surge_cap_multiplier) - 1) * 100}%)')
        
        self.stdout.write('\nOperating Costs:')
        self.stdout.write(f'  • Fuel Cost per KM: {config.fuel_cost_per_km} CDF')
        self.stdout.write(f'  • Time Cost per Minute: {config.time_cost_per_min} CDF')
        self.stdout.write(f'  • Average Speed: {config.average_speed_kmh} km/h')
        
        self.stdout.write('\nRevenue Split:')
        self.stdout.write(f'  • Driver: {config.driver_revenue_percentage}%')
        self.stdout.write(f'  • Owner: {config.owner_revenue_percentage}%')
        self.stdout.write(f'  • Platform: {config.platform_revenue_percentage}%')
        
        self.stdout.write('\n' + '=' * 70)
        self.stdout.write(
            self.style.SUCCESS('\n✓ Pricing system is ready to use!')
        )
        self.stdout.write(
            self.style.NOTICE('\nNote: You can modify these values via Django Admin.')
        )
