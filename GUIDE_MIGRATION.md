# Guide de Migration - Optimisations Backend WEWA

## Migrations Django à Créer

### 1. Migration pour le modèle Ride

Les nouveaux champs ajoutés au modèle `Ride` nécessitent une migration :

**Champs ajoutés :**
- `duration_min` : Durée estimée/réelle en minutes
- `service_type` : Type de service (standard, premium, économique)

**Commande à exécuter :**

```bash
cd /home/destin-biringanine/Projets/wewa_platform/backend
python manage.py makemigrations rides
python manage.py migrate rides
```

### 2. Vérification de la Migration

Après avoir créé la migration, vérifiez son contenu avant de l'appliquer :

```bash
# Voir les migrations en attente
python manage.py showmigrations rides

# Voir le SQL de la migration (optionnel)
python manage.py sqlmigrate rides <numero_migration>
```

### 3. Migration de Production

Pour appliquer sur la production (après test en dev) :

```bash
# Backup de la base de données d'abord !
python manage.py dumpdata > backup_before_migration.json

# Appliquer les migrations
python manage.py migrate

# Vérifier qu'il n'y a pas d'erreurs
python manage.py check
```

## Changements Apportés

### Modèles

#### rides/models.py
- ✅ Ajout du champ `duration_min` (Decimal, nullable)
- ✅ Ajout du champ `service_type` avec choices (standard, premium, economique)
- ✅ Ajout de SERVICE_TYPE_CHOICES
- ✅ Amélioration de la documentation des champs

#### payments/serializers.py
- ✅ Ajout de `PriceEstimateRequestSerializer` (pour Flutter)
- ✅ Ajout de `PriceEstimateResponseSerializer` (réponse simple)

#### payments/views.py
- ✅ Ajout de `PriceEstimateViewSet` (endpoint simplifié)
- ✅ Logique de calcul de prix avec ajustement selon service_type

#### payments/urls.py
- ✅ Ajout de la route `estimate/` pour PriceEstimateViewSet

#### rides/views.py
- ✅ Ajout de l'action `available()` pour lister les courses disponibles
- ✅ Action accessible uniquement aux chauffeurs
- ✅ Filtrage des courses avec status='PENDING'

#### rides/serializers.py
- ✅ Ajout des champs `duration_min` et `service_type` dans RideSerializer
- ✅ Mise à jour de la liste des champs exposés

## Nouveaux Endpoints

### 1. Estimation de Prix (Simple - pour Flutter)

**Endpoint :** `POST /api/payments/estimate/`

**Request :**
```json
{
  "distance_km": 10.5,
  "duration_min": 25,
  "service_type": "standard"
}
```

**Response :**
```json
{
  "estimated_price": "7500.00",
  "currency": "CDF",
  "breakdown": {
    "base_fare": "2000.00",
    "distance_cost": "5250.00",
    "time_cost": "250.00"
  }
}
```

### 2. Courses Disponibles (pour Chauffeurs)

**Endpoint :** `GET /api/rides/available/`

**Headers :**
```
Authorization: Bearer <token_chauffeur>
```

**Response :**
```json
{
  "count": 5,
  "results": [
    {
      "id": 123,
      "pickup_location": {
        "latitude": -4.3276,
        "longitude": 15.3136,
        "address": "Gombe, Kinshasa"
      },
      "destination": {
        "latitude": -4.4419,
        "longitude": 15.2663,
        "address": "N'djili, Kinshasa"
      },
      "estimated_price": "7500.00",
      "distance": "10.50",
      "duration_min": "25.00",
      "service_type": "standard",
      "status": "PENDING",
      "request_time": "2026-03-06T10:00:00Z",
      "customer_name": "Jean Client",
      "customer_phone": "+243900000001",
      "customer_rating": "4.50"
    }
  ]
}
```

## Tests à Effectuer

### 1. Test de l'Estimation de Prix

```bash
curl -X POST http://localhost:8000/api/payments/estimate/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "distance_km": 10.5,
    "duration_min": 25,
    "service_type": "standard"
  }'
```

### 2. Test des Courses Disponibles

```bash
curl -X GET http://localhost:8000/api/rides/available/ \
  -H "Authorization: Bearer <token_chauffeur>"
```

### 3. Test de Création de Course

```bash
curl -X POST http://localhost:8000/api/rides/ \
  -H "Authorization: Bearer <token_client>" \
  -H "Content-Type: application/json" \
  -d '{
    "pickup_location": {
      "latitude": -4.3276,
      "longitude": 15.3136,
      "address": "Gombe, Kinshasa"
    },
    "destination": {
      "latitude": -4.4419,
      "longitude": 15.2663,
      "address": "N'"'"'djili, Kinshasa"
    },
    "distance": 10.5,
    "duration_min": 25,
    "estimated_price": 7500,
    "service_type": "standard"
  }'
```

## Checklist de Déploiement

- [ ] Backup de la base de données
- [ ] Créer les migrations : `python manage.py makemigrations`
- [ ] Vérifier les migrations : `python manage.py showmigrations`
- [ ] Appliquer les migrations : `python manage.py migrate`
- [ ] Vérifier l'intégrité : `python manage.py check`
- [ ] Tester l'endpoint d'estimation
- [ ] Tester l'endpoint des courses disponibles
- [ ] Tester la création de course avec les nouveaux champs
- [ ] Mettre à jour la documentation API
- [ ] Informer l'équipe Flutter des nouveaux champs disponibles

## Notes Importantes

1. **Compatibilité** : Les modifications sont additives, l'existant n'est pas cassé
2. **Champs Optionnels** : `duration_min` et `service_type` ont des valeurs par défaut
3. **Backward Compatibility** : Les anciennes requêtes sans ces champs fonctionneront toujours
4. **Performance** : Les nouveaux index sur les statuts améliorent les requêtes
5. **Sécurité** : Permissions vérifiées pour chaque endpoint

## Prochaines Améliorations Suggérées

1. **Filtrage par proximité** : Implémenter le filtrage géographique dans `/api/rides/available/`
2. **Notifications temps réel** : WebSocket pour notifier instantanément les chauffeurs
3. **Cache** : Mettre en cache la configuration de pricing active
4. **Rate Limiting** : Limiter le nombre de requêtes d'estimation
5. **Analytics** : Tracker les conversions estimation → course créée
