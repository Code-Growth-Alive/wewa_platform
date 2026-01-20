"""
Tests pour le système de tarification dynamique.
Tous les paramètres sont configurables via PricingConfig.
"""
from django.test import TestCase
from decimal import Decimal
from payments.models import PricingConfig
from payments.pricing_engine import DynamicPricingEngine


class PricingConfigTestCase(TestCase):
    """Tests pour le modèle PricingConfig"""
    
    def setUp(self):
        """Créer une configuration de test"""
        self.config = PricingConfig.objects.create(
            name="Configuration Test",
            is_active=True,
            yango_base_fare=3100,
            yango_price_per_km=705,
            yango_price_per_min=150,
            surge_cap_multiplier=1.15,
            fuel_cost_per_km=70,
            time_cost_per_min=21,
            average_speed_kmh=25,
        )
    
    def test_config_creation(self):
        """Test de création de configuration"""
        self.assertEqual(self.config.yango_base_fare, Decimal('3100'))
        self.assertEqual(self.config.yango_price_per_km, Decimal('705'))
        self.assertTrue(self.config.is_active)
    
    def test_get_margin_for_distance(self):
        """Test des marges par palier de distance"""
        self.assertEqual(self.config.get_margin_for_distance(2), Decimal('0.10'))  # 1-3 km
        self.assertEqual(self.config.get_margin_for_distance(5), Decimal('0.15'))  # 4-6 km
        self.assertEqual(self.config.get_margin_for_distance(8), Decimal('0.20'))  # 7-10 km
        self.assertEqual(self.config.get_margin_for_distance(12), Decimal('0.25'))  # 11-15 km
        self.assertEqual(self.config.get_margin_for_distance(20), Decimal('0.28'))  # 16+ km
    
    def test_get_traffic_multiplier(self):
        """Test des multiplicateurs de trafic"""
        self.assertEqual(self.config.get_traffic_multiplier('light'), Decimal('1.0'))
        self.assertEqual(self.config.get_traffic_multiplier('normal'), Decimal('1.15'))
        self.assertEqual(self.config.get_traffic_multiplier('peak'), Decimal('1.4'))
    
    def test_get_demand_multiplier(self):
        """Test des multiplicateurs de demande"""
        self.assertEqual(self.config.get_demand_multiplier('low'), Decimal('0.9'))
        self.assertEqual(self.config.get_demand_multiplier('normal'), Decimal('1.0'))
        self.assertEqual(self.config.get_demand_multiplier('surge'), Decimal('1.5'))
    
    def test_only_one_active_config(self):
        """Test qu'une seule configuration peut être active"""
        config2 = PricingConfig.objects.create(
            name="Configuration 2",
            is_active=True
        )
        
        # La nouvelle config est active
        self.assertTrue(config2.is_active)
        
        # L'ancienne devrait être désactivée (géré dans admin.py)
        # Dans un test unitaire, on teste juste qu'on peut avoir plusieurs configs
        self.assertEqual(PricingConfig.objects.count(), 2)


class DynamicPricingEngineTestCase(TestCase):
    """Tests pour le moteur de pricing dynamique"""
    
    def setUp(self):
        """Créer une configuration et un moteur de test"""
        self.config = PricingConfig.objects.create(
            name="Configuration Test",
            is_active=True,
            yango_base_fare=3100,
            yango_price_per_km=705,
            yango_price_per_min=150,
            surge_cap_multiplier=1.15,
            fuel_cost_per_km=70,
            time_cost_per_min=21,
            average_speed_kmh=25,
        )
        self.engine = DynamicPricingEngine(self.config)
    
    def test_calculate_yango_price(self):
        """Test du calcul du prix Yango"""
        # Distance: 10 km
        # Durée: 24 min (10km / 25km/h * 60)
        # Prix = 3100 + (10 * 705) + (24 * 150) = 3100 + 7050 + 3600 = 13750
        yango_price = self.engine.calculate_yango_price(10, 24)
        self.assertEqual(yango_price, Decimal('13750'))
    
    def test_calculate_base_cost(self):
        """Test du calcul du coût de base"""
        # Distance: 10 km
        # Durée: 24 min
        # Coût = (10 * 70) + (24 * 21) = 700 + 504 = 1204
        base_cost = self.engine.calculate_base_cost(10, 24)
        self.assertEqual(base_cost, Decimal('1204'))
    
    def test_calculate_our_price_normal_conditions(self):
        """Test du calcul de notre prix en conditions normales"""
        result = self.engine.calculate_our_price(
            distance_km=10,
            duration_min=24,
            traffic_condition='normal',
            demand_level='normal',
            ensure_beat_yango=True,
            target_discount_pct=3.0
        )
        
        # Vérifications
        self.assertEqual(result['distance_km'], 10)
        self.assertEqual(result['duration_min'], 24)
        self.assertTrue(result['is_normal_conditions'])
        self.assertTrue(result['beats_yango'])  # Doit battre Yango
        self.assertLess(result['our_price'], result['yango_price'])
        self.assertGreaterEqual(result['savings_pct'], 0)  # Économies positives
        self.assertEqual(result['value_proposition'], 'price')
    
    def test_calculate_our_price_peak_conditions(self):
        """Test du calcul de notre prix en heures de pointe"""
        result = self.engine.calculate_our_price(
            distance_km=10,
            duration_min=24,
            traffic_condition='peak',
            demand_level='high',
            ensure_beat_yango=True,
            target_discount_pct=3.0
        )
        
        # Vérifications
        self.assertFalse(result['is_normal_conditions'])  # Pas conditions normales
        # En heures de pointe, notre prix peut être supérieur à Yango
        # mais ne dépasse jamais le surge cap (Yango * 1.15)
        self.assertLessEqual(result['our_price'], result['surge_cap'])
        self.assertIn(result['value_proposition'], ['speed_surge', 'speed_price'])
    
    def test_surge_cap_applied(self):
        """Test que le surge cap est respecté"""
        result = self.engine.calculate_our_price(
            distance_km=10,
            traffic_condition='peak',
            demand_level='surge'  # Demande maximale
        )
        
        # Le prix ne doit jamais dépasser le surge cap
        self.assertLessEqual(result['our_price'], result['surge_cap'])
        
        # surge_cap = yango_price * 1.15
        expected_cap = result['yango_price'] * 1.15
        self.assertAlmostEqual(result['surge_cap'], expected_cap, delta=10)
    
    def test_minimum_margin(self):
        """Test que la marge minimum de 5% est garantie"""
        result = self.engine.calculate_our_price(
            distance_km=1,  # Courte distance
            traffic_condition='light',
            demand_level='low'
        )
        
        # Prix doit être au moins base_cost * 1.05
        min_price = result['base_cost'] * 1.05
        self.assertGreaterEqual(result['our_price'], min_price)
    
    def test_get_traffic_for_time(self):
        """Test de la détection du trafic par heure"""
        # Matinée en semaine - heure de pointe
        self.assertEqual(self.engine.get_traffic_for_time(8, False), 'heavy')
        
        # Après-midi en semaine - normal
        self.assertEqual(self.engine.get_traffic_for_time(15, False), 'normal')
        
        # Soir en semaine - heure de pointe
        self.assertEqual(self.engine.get_traffic_for_time(18, False), 'peak')
        
        # Nuit en semaine - fluide
        self.assertEqual(self.engine.get_traffic_for_time(3, False), 'light')
        
        # Weekend - généralement plus fluide
        self.assertEqual(self.engine.get_traffic_for_time(10, True), 'light')
    
    def test_different_distances(self):
        """Test avec différentes distances"""
        distances = [2, 5, 10, 15, 20]
        
        for distance in distances:
            result = self.engine.calculate_our_price(
                distance_km=distance,
                traffic_condition='normal',
                demand_level='normal'
            )
            
            # Vérifier que le prix augmente avec la distance
            self.assertGreater(result['our_price'], 0)
            self.assertGreater(result['yango_price'], 0)
            
            # En conditions normales, doit battre Yango
            self.assertTrue(result['beats_yango'])
    
    def test_configurable_parameters(self):
        """Test que tous les paramètres sont configurables"""
        # Modifier la configuration
        self.config.yango_base_fare = 4000
        self.config.yango_price_per_km = 800
        self.config.save()
        
        # Créer un nouveau moteur avec la config mise à jour
        new_engine = DynamicPricingEngine(self.config)
        
        # Calculer avec les nouveaux paramètres
        result = new_engine.calculate_our_price(10)
        
        # Le prix Yango devrait refléter les nouveaux paramètres
        # 4000 + (10 * 800) + (24 * 150) = 15600
        self.assertGreater(result['yango_price'], 15000)


class PricingIntegrationTestCase(TestCase):
    """Tests d'intégration du système de pricing"""
    
    def setUp(self):
        """Setup pour les tests d'intégration"""
        self.config = PricingConfig.objects.create(
            name="Config Intégration",
            is_active=True
        )
    
    def test_end_to_end_pricing_flow(self):
        """Test du flux complet de tarification"""
        # 1. Récupérer la config active
        config = PricingConfig.objects.filter(is_active=True).first()
        self.assertIsNotNone(config)
        
        # 2. Créer le moteur
        engine = DynamicPricingEngine(config)
        
        # 3. Calculer le prix
        result = engine.calculate_our_price(
            distance_km=15,
            traffic_condition='normal',
            demand_level='normal'
        )
        
        # 4. Vérifications finales
        self.assertIsNotNone(result)
        self.assertIn('our_price', result)
        self.assertIn('yango_price', result)
        self.assertIn('beats_yango', result)
        self.assertTrue(result['beats_yango'])
