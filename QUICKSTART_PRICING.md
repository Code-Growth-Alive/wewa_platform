# Guide de Démarrage Rapide - Système de Tarification Dynamique

## Installation

### 1. Appliquer les migrations
```bash
# Activer l'environnement virtuel
source env/bin/activate

# Se déplacer dans le dossier backend
cd backend

# Appliquer les migrations
python manage.py migrate payments
```

### 2. Créer la configuration par défaut

```bash
python manage.py shell
```

Puis dans le shell Python :

```python
from payments.models import PricingConfig

# Créer la configuration par défaut basée sur Yango Kinshasa
config = PricingConfig.objects.create(
    name="Configuration Kinshasa - Janvier 2026",
    description="Configuration basée sur les prix Yango actuels à Kinshasa",
    is_active=True,
    
    # Prix Yango de référence (CDF)
    yango_base_fare=3100,
    yango_price_per_km=705,
    yango_price_per_min=150,
    
    # Coûts d'exploitation
    fuel_cost_per_km=70,
    time_cost_per_min=21,
    average_speed_kmh=25,
    
    # Surge cap (max +15% par rapport à Yango)
    surge_cap_multiplier=1.15,
    
    # Marges par distance
    margin_tier_1_3_km=0.10,
    margin_tier_4_6_km=0.15,
    margin_tier_7_10_km=0.20,
    margin_tier_11_15_km=0.25,
    margin_tier_16_plus_km=0.28,
    
    # Multiplicateurs trafic
    traffic_light=1.0,
    traffic_normal=1.15,
    traffic_moderate=1.25,
    traffic_heavy=1.35,
    traffic_peak=1.4,
    
    # Multiplicateurs demande
    demand_low=0.9,
    demand_normal=1.0,
    demand_medium=1.15,
    demand_high=1.3,
    demand_surge=1.5,
)

print(f"✅ Configuration créée: {config.name}")
print(f"   Prix de base Yango: {config.yango_base_fare} CDF")
print(f"   Prix/km Yango: {config.yango_price_per_km} CDF")
print(f"   Active: {config.is_active}")
```

### 3. Tester le système

Toujours dans le shell Python :

```python
from payments.models import PricingConfig
from payments.pricing_engine import DynamicPricingEngine

# Récupérer la configuration active
config = PricingConfig.objects.filter(is_active=True).first()
print(f"\n📊 Configuration active: {config.name}")

# Créer le moteur de pricing
engine = DynamicPricingEngine(config)

# Test 1: Course normale de 10 km
print("\n=== Test 1: Course normale (10 km) ===")
result = engine.calculate_our_price(
    distance_km=10,
    traffic_condition='normal',
    demand_level='normal'
)
print(f"Prix Yango: {result['yango_price']} CDF")
print(f"Notre prix: {result['our_price']} CDF")
print(f"Économie client: {result['savings_cdf']} CDF ({result['savings_pct']}%)")
print(f"Stratégie: {result['business_model_explanation']}")
print(f"Bat Yango? {result['beats_yango']}")

# Test 2: Course en heure de pointe
print("\n=== Test 2: Heure de pointe (10 km) ===")
result = engine.calculate_our_price(
    distance_km=10,
    traffic_condition='peak',
    demand_level='high'
)
print(f"Prix Yango: {result['yango_price']} CDF")
print(f"Notre prix: {result['our_price']} CDF")
print(f"Différence: {result['savings_cdf']} CDF")
print(f"Surge appliqué? {result['surge_applied']}")
print(f"Stratégie: {result['business_model_explanation']}")

# Test 3: Courte distance (3 km)
print("\n=== Test 3: Courte distance (3 km) ===")
result = engine.calculate_our_price(
    distance_km=3,
    traffic_condition='normal',
    demand_level='normal'
)
print(f"Prix Yango: {result['yango_price']} CDF")
print(f"Notre prix: {result['our_price']} CDF")
print(f"Économie: {result['savings_cdf']} CDF ({result['savings_pct']}%)")
print(f"Marge: {result['actual_margin_pct']}%")

# Test 4: Longue distance (25 km)
print("\n=== Test 4: Longue distance (25 km) ===")
result = engine.calculate_our_price(
    distance_km=25,
    traffic_condition='normal',
    demand_level='normal'
)
print(f"Prix Yango: {result['yango_price']} CDF")
print(f"Notre prix: {result['our_price']} CDF")
print(f"Économie: {result['savings_cdf']} CDF ({result['savings_pct']}%)")
print(f"Marge: {result['actual_margin_pct']}%")

print("\n✅ Tous les tests terminés!")
```

### 4. Tester via l'API (optionnel)

Si le serveur est démarré :

```bash
# Démarrer le serveur
python manage.py runserver
```

Puis dans un autre terminal :

```bash
# Test 1: Récupérer la configuration active
curl -X GET http://localhost:8000/api/pricing-configs/active/ \
  -H "Authorization: Bearer YOUR_TOKEN"

# Test 2: Calculer un prix
curl -X POST http://localhost:8000/api/pricing/calculate/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "distance_km": 10.5,
    "traffic_condition": "normal",
    "demand_level": "normal",
    "ensure_beat_yango": true,
    "target_discount_pct": 3.0
  }'

# Test 3: Calcul automatique (détection conditions actuelles)
curl -X POST http://localhost:8000/api/pricing/calculate_auto/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "distance_km": 10.5
  }'

# Test 4: Comparaison avec Yango
curl -X GET "http://localhost:8000/api/pricing/yango_comparison/?max_distance=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Utilisation dans le code

### Calculer le prix d'une course

```python
from rides.models import Ride

# Créer ou récupérer une course
ride = Ride.objects.get(id=123)
ride.distance = 10.5  # km

# Méthode 1: Calcul automatique (détection conditions actuelles)
estimated_price = ride.calculate_price()

# Méthode 2: Calcul avec paramètres spécifiques
estimated_price = ride.calculate_price(
    traffic_condition='peak',
    demand_level='high'
)

ride.estimated_price = estimated_price
ride.save()

print(f"Prix estimé: {estimated_price} CDF")
```

### Utiliser directement le moteur de pricing

```python
from payments.models import PricingConfig
from payments.pricing_engine import DynamicPricingEngine

# Récupérer la config active
config = PricingConfig.objects.filter(is_active=True).first()

# Créer le moteur
engine = DynamicPricingEngine(config)

# Calculer le prix
result = engine.calculate_our_price(
    distance_km=15.5,
    duration_min=30,  # Optionnel
    traffic_condition='normal',
    demand_level='normal'
)

print(f"Notre prix: {result['our_price']} CDF")
print(f"Prix Yango: {result['yango_price']} CDF")
print(f"Bat Yango? {result['beats_yango']}")
```

## Administration

### Modifier la configuration via Django Admin

1. Accéder à `http://localhost:8000/admin/`
2. Se connecter avec les identifiants admin
3. Aller dans **Payments** → **Pricing configs**
4. Cliquer sur la configuration active
5. Modifier les paramètres souhaités
6. Sauvegarder

**Les changements sont appliqués immédiatement** pour tous les nouveaux calculs.

### Créer une nouvelle configuration

```python
from payments.models import PricingConfig

# Créer une config pour haute saison
high_season_config = PricingConfig.objects.create(
    name="Haute Saison",
    description="Configuration pour période de forte demande",
    is_active=False,  # Pas encore active
    
    yango_base_fare=3500,  # Prix augmenté
    yango_price_per_km=750,
    surge_cap_multiplier=1.20,  # Autoriser +20%
    
    # ... autres paramètres
)

# Activer la nouvelle configuration
high_season_config.is_active = True
high_season_config.save()
# Cela désactive automatiquement l'ancienne config
```

## Tests Unitaires

```bash
# Lancer tous les tests de pricing
python manage.py test payments.test_pricing

# Lancer un test spécifique
python manage.py test payments.test_pricing.DynamicPricingEngineTestCase.test_calculate_our_price_normal_conditions

# Lancer avec verbosité
python manage.py test payments.test_pricing -v 2
```

## Résolution de Problèmes

### Problème: "Aucune configuration active"

```python
from payments.models import PricingConfig

# Vérifier les configs
configs = PricingConfig.objects.all()
print(f"Nombre de configs: {configs.count()}")

# Activer une config existante
if configs.exists():
    config = configs.first()
    config.is_active = True
    config.save()
else:
    # Créer une nouvelle config (voir étape 2)
    pass
```

### Problème: Prix incohérents

```python
# Vérifier la config active
config = PricingConfig.objects.filter(is_active=True).first()
print(f"Config active: {config.name}")
print(f"Yango base: {config.yango_base_fare}")
print(f"Yango/km: {config.yango_price_per_km}")

# Recalculer avec debug
engine = DynamicPricingEngine(config)
result = engine.calculate_our_price(10)
print(result)  # Voir tous les détails
```

## Points Importants

✅ **Tous les paramètres sont configurables** - Aucune valeur statique dans le code
✅ **Une seule configuration active** - Les autres sont conservées pour l'historique
✅ **Calculs en temps réel** - Pas de cache, toujours les valeurs actuelles
✅ **Dual value proposition** - Prix en normal, vitesse en heures de pointe
✅ **Plafond de surge** - Ne dépasse jamais Yango de plus que le multiplicateur configuré
✅ **Marge garantie** - Minimum 5% sur chaque course

## Documentation Complète

Voir [PRICING_SYSTEM_DOCUMENTATION.md](PRICING_SYSTEM_DOCUMENTATION.md) pour :
- Architecture détaillée
- Tous les endpoints API
- Exemples avancés
- Patterns de trafic
- Modèle business
