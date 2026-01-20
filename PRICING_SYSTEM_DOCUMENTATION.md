# Système de Tarification Dynamique Wewa Platform

## Vue d'ensemble

Le système de tarification dynamique est basé sur le modèle de pricing compétitif Yango. **Tous les paramètres sont configurables** - aucun paramètre n'est codé en dur (statique).

## Architecture

### 1. Modèle de Configuration (`PricingConfig`)

Tous les paramètres de tarification sont stockés dans la base de données et peuvent être modifiés par l'administrateur via l'interface Django Admin.

**Paramètres configurables :**

#### Prix de référence Yango (CDF)
- `yango_base_fare`: Prix de base Yango (défaut: 3100 CDF)
- `yango_price_per_km`: Prix Yango par km (défaut: 705 CDF)
- `yango_price_per_min`: Prix Yango par minute (défaut: 150 CDF)

#### Coûts d'exploitation
- `fuel_cost_per_km`: Coût carburant par km (défaut: 70 CDF)
- `time_cost_per_min`: Coût temps par minute (défaut: 21 CDF)
- `average_speed_kmh`: Vitesse moyenne (défaut: 25 km/h)

#### Limites de surge pricing
- `surge_cap_multiplier`: Multiplicateur maximum (défaut: 1.15 = +15% max par rapport à Yango)

#### Marges de profit par palier de distance
- `margin_tier_1_3_km`: Marge pour 1-3 km (défaut: 0.10 = 10%)
- `margin_tier_4_6_km`: Marge pour 4-6 km (défaut: 0.15 = 15%)
- `margin_tier_7_10_km`: Marge pour 7-10 km (défaut: 0.20 = 20%)
- `margin_tier_11_15_km`: Marge pour 11-15 km (défaut: 0.25 = 25%)
- `margin_tier_16_plus_km`: Marge pour 16+ km (défaut: 0.28 = 28%)

#### Multiplicateurs de trafic
- `traffic_light`: Trafic fluide (défaut: 1.0)
- `traffic_normal`: Trafic normal (défaut: 1.15)
- `traffic_moderate`: Trafic modéré (défaut: 1.25)
- `traffic_heavy`: Trafic dense (défaut: 1.35)
- `traffic_peak`: Heures de pointe extrêmes (défaut: 1.4)

#### Multiplicateurs de demande
- `demand_low`: Demande faible (défaut: 0.9)
- `demand_normal`: Demande normale (défaut: 1.0)
- `demand_medium`: Demande moyenne (défaut: 1.15)
- `demand_high`: Demande élevée (défaut: 1.3)
- `demand_surge`: Demande maximale (défaut: 1.5)

### 2. Moteur de Pricing (`DynamicPricingEngine`)

Le moteur de pricing utilise la configuration active pour calculer les prix. Il n'y a **aucun paramètre statique** dans le code.

**Méthode principale :**
```python
engine.calculate_our_price(
    distance_km=10.5,
    duration_min=25,  # Optionnel (calculé automatiquement si non fourni)
    traffic_condition='normal',  # light, normal, moderate, heavy, peak
    demand_level='normal',  # low, normal, medium, high, surge
    ensure_beat_yango=True,
    target_discount_pct=3.0
)
```

## Modèle Business - Dual Value Proposition

### Conditions Normales
- **Stratégie**: Battre Yango sur le PRIX
- **Avantage**: 1-6% moins cher que Yango
- **Quand**: Trafic fluide/normal ET demande faible/normale
- **Proposition de valeur**: "Moins cher que les voitures"

### Heures de Pointe
- **Stratégie**: Battre Yango sur la VITESSE
- **Avantage**: Motos plus rapides dans le trafic
- **Autorisation**: Prix jusqu'à +15% par rapport à Yango
- **Quand**: Trafic modéré/dense/pointe OU demande moyenne/élevée/surge
- **Proposition de valeur**: "Plus rapide que les voitures, prix raisonnables"

## Endpoints API

### 1. Configuration de Tarification

#### Récupérer la configuration active
```http
GET /api/pricing-configs/active/
Authorization: Bearer {token}
```

#### Lister toutes les configurations
```http
GET /api/pricing-configs/
Authorization: Bearer {token}
```

#### Créer/Modifier une configuration (Admin uniquement)
```http
POST /api/pricing-configs/
Authorization: Bearer {admin_token}
Content-Type: application/json

{
    "name": "Configuration haute saison",
    "is_active": true,
    "yango_base_fare": 3500,
    "yango_price_per_km": 750,
    "surge_cap_multiplier": 1.20,
    ...
}
```

### 2. Calcul de Prix

#### Calcul manuel avec tous les paramètres
```http
POST /api/pricing/calculate/
Authorization: Bearer {token}
Content-Type: application/json

{
    "distance_km": 10.5,
    "duration_min": 25,
    "traffic_condition": "normal",
    "demand_level": "normal",
    "ensure_beat_yango": true,
    "target_discount_pct": 3.0
}
```

**Réponse :**
```json
{
    "distance_km": 10.5,
    "duration_min": 25.0,
    "base_cost": 1260.0,
    "target_margin_pct": 20.0,
    "traffic_condition": "normal",
    "traffic_multiplier": 1.15,
    "demand_level": "normal",
    "demand_multiplier": 1.0,
    "combined_multiplier": 1.075,
    "is_normal_conditions": true,
    "uncapped_price": 7840.0,
    "surge_cap": 8390.0,
    "cap_applied": false,
    "surge_applied": false,
    "our_price": 7090.0,
    "yango_price": 7310.0,
    "savings_cdf": 220.0,
    "savings_pct": 3.01,
    "actual_margin_cdf": 5830.0,
    "actual_margin_pct": 82.23,
    "beats_yango": true,
    "business_model_explanation": "Battement sur le PRIX: Moins cher que Yango",
    "value_proposition": "price"
}
```

#### Calcul automatique (détection conditions actuelles)
```http
POST /api/pricing/calculate_auto/
Authorization: Bearer {token}
Content-Type: application/json

{
    "distance_km": 10.5,
    "duration_min": 25
}
```

Le système détecte automatiquement :
- Les conditions de trafic basées sur l'heure actuelle
- Le jour de la semaine (semaine vs weekend)
- Utilise des valeurs par défaut pour la demande

#### Comparaison avec Yango
```http
GET /api/pricing/yango_comparison/?max_distance=25
Authorization: Bearer {token}
```

Retourne une comparaison détaillée pour toutes les distances de 1 à 25 km.

### 3. Paiements

#### Créer un paiement
```http
POST /api/payments/
Authorization: Bearer {token}
Content-Type: application/json

{
    "ride": 123,
    "amount": 7090.00,
    "method": "MOBILE_MONEY",
    "promotion": null
}
```

#### Traiter un paiement
```http
POST /api/payments/{id}/process/
Authorization: Bearer {token}
```

#### Statistiques de paiements
```http
GET /api/payments/stats/
Authorization: Bearer {token}
```

### 4. Revenus

#### Lister les revenus
```http
GET /api/revenues/
Authorization: Bearer {token}
```

#### Statistiques de revenus
```http
GET /api/revenues/stats/
Authorization: Bearer {token}
```

## Intégration avec le Modèle Ride

Le modèle `Ride` utilise automatiquement le moteur de pricing dynamique :

```python
ride = Ride.objects.get(id=123)
ride.distance = 10.5  # km

# Calcul automatique avec détection des conditions
estimated_price = ride.calculate_price()

# Ou avec paramètres spécifiques
estimated_price = ride.calculate_price(
    traffic_condition='peak',
    demand_level='high'
)
```

## Administration Django

Tous les paramètres peuvent être modifiés via l'interface Django Admin :

1. Accéder à `/admin/`
2. Aller dans **Payments** → **Pricing configs**
3. Modifier la configuration active ou créer une nouvelle configuration
4. Les changements sont appliqués immédiatement

**Important :** Une seule configuration peut être active à la fois. Lorsqu'une nouvelle configuration est activée, les autres sont automatiquement désactivées.

## Patterns de Trafic

Le système détecte automatiquement les conditions de trafic basées sur l'heure :

### En semaine :
- **5h-7h** : Trafic fluide (early_morning)
- **7h-9h30** : Heures de pointe du matin (morning_rush)
- **9h30-12h** : Trafic modéré (mid_morning)
- **12h-14h** : Heures de pointe du déjeuner (lunch)
- **14h-17h** : Trafic normal (afternoon)
- **17h-20h** : Heures de pointe du soir (evening_rush)
- **20h-23h** : Trafic modéré (evening)
- **23h-5h** : Trafic fluide (night)

### Weekend :
- **6h-12h** : Trafic fluide
- **12h-18h** : Trafic normal
- **18h-6h** : Trafic fluide

## Exemples d'Utilisation

### Exemple 1 : Course normale de 10 km
```python
from payments.models import PricingConfig
from payments.pricing_engine import DynamicPricingEngine

config = PricingConfig.objects.filter(is_active=True).first()
engine = DynamicPricingEngine(config)

result = engine.calculate_our_price(
    distance_km=10,
    traffic_condition='normal',
    demand_level='normal'
)

print(f"Notre prix: {result['our_price']} CDF")
print(f"Prix Yango: {result['yango_price']} CDF")
print(f"Économie client: {result['savings_cdf']} CDF ({result['savings_pct']}%)")
print(f"Stratégie: {result['business_model_explanation']}")
```

### Exemple 2 : Course en heure de pointe
```python
result = engine.calculate_our_price(
    distance_km=10,
    traffic_condition='peak',
    demand_level='high'
)

# En heures de pointe, notre prix peut être jusqu'à 15% plus élevé que Yango
# Car les motos sont plus rapides dans le trafic
```

### Exemple 3 : Modifier la configuration
```python
config = PricingConfig.objects.filter(is_active=True).first()
config.yango_base_fare = 3500  # Augmenter le prix de base de référence
config.surge_cap_multiplier = 1.20  # Autoriser +20% au lieu de +15%
config.save()

# Les nouveaux calculs utilisent automatiquement ces valeurs
```

## Migration et Déploiement

### 1. Appliquer les migrations
```bash
source env/bin/activate
cd backend
python manage.py migrate payments
```

### 2. Créer une configuration par défaut
```bash
python manage.py shell
```

```python
from payments.models import PricingConfig

config = PricingConfig.objects.create(
    name="Configuration par défaut Kinshasa",
    is_active=True,
    yango_base_fare=3100,
    yango_price_per_km=705,
    yango_price_per_min=150,
    surge_cap_multiplier=1.15,
    fuel_cost_per_km=70,
    time_cost_per_min=21,
    average_speed_kmh=25,
)
print(f"Configuration créée: {config}")
```

### 3. Tester le système
```bash
python manage.py shell
```

```python
from payments.models import PricingConfig
from payments.pricing_engine import DynamicPricingEngine

config = PricingConfig.objects.filter(is_active=True).first()
engine = DynamicPricingEngine(config)

# Test 1: Course normale
result = engine.calculate_our_price(10, traffic_condition='normal', demand_level='normal')
print(f"Test 1 - Notre prix: {result['our_price']} CDF, Yango: {result['yango_price']} CDF")

# Test 2: Heure de pointe
result = engine.calculate_our_price(10, traffic_condition='peak', demand_level='high')
print(f"Test 2 - Notre prix: {result['our_price']} CDF, Yango: {result['yango_price']} CDF")
```

## Notes Importantes

1. **Tous les paramètres sont configurables** - Aucune valeur n'est codée en dur
2. **Une seule configuration active** - Le système utilise toujours la configuration marquée comme active
3. **Calculs en temps réel** - Les prix sont calculés à la demande avec les paramètres actuels
4. **Historique des configurations** - Toutes les configurations sont conservées pour l'audit
5. **Flexible et évolutif** - Nouveaux paramètres peuvent être ajoutés facilement

## Support et Maintenance

Pour toute question ou problème :
- Vérifier les logs Django Admin pour les configurations actives
- Tester les calculs via l'API `/api/pricing/calculate/`
- Comparer avec Yango via `/api/pricing/yango_comparison/`
- Modifier les paramètres via Django Admin si nécessaire
