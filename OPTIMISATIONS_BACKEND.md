# 🚀 OPTIMISATIONS BACKEND WEWA - PLATEFORME VTC

## 📋 ANALYSE DE L'EXISTANT

### ✅ Structure Actuelle (Points Forts)

#### Modèles Existants
- **Ride** : Gestion complète des courses avec historique
- **Payment** : Système de paiement multi-méthodes
- **PricingConfig** : Configuration dynamique des prix
- **User/Customer/Driver** : Gestion des rôles et profils

#### Fonctionnalités Présentes
- ✅ Pricing dynamique sophistiqué (trafic, demande)
- ✅ Actions de workflow (accept, start, complete)
- ✅ Historique des modifications (simple-history)
- ✅ Calcul de distance (haversine fallback)
- ✅ Notifications asynchrones (Celery)

### ⚠️ Améliorations Nécessaires

#### 1. **Statuts de Course**
**Problème** : Statuts en anglais (PENDING, ACCEPTED)  
**Solution** : Migrer vers statuts français

```python
# AVANT
STATUS_CHOICES = [
    ('PENDING', 'En attente'),
    ('ACCEPTED', 'Acceptée'),
    ('IN_PROGRESS', 'En cours'),
    ('COMPLETED', 'Terminée'),
    ('CANCELLED', 'Annulée'),
]

# APRÈS
STATUS_CHOICES = [
    ('en_attente', 'En attente'),
    ('acceptee', 'Acceptée'),
    ('en_cours', 'En cours'),
    ('terminee', 'Terminée'),
    ('annulee', 'Annulée'),
]
```

#### 2. **Champ Durée Manquant**
**Problème** : `duration_min` non stocké dans Ride  
**Solution** : Ajouter le champ

```python
duration_min = models.DecimalField(
    max_digits=6, 
    decimal_places=2, 
    null=True, 
    blank=True,
    help_text="Durée estimée/réelle en minutes"
)
```

#### 3. **Types de Service**
**Problème** : Pas de gestion des types de service  
**Solution** : Ajouter le champ service_type

```python
SERVICE_TYPE_CHOICES = [
    ('standard', 'Standard'),
    ('premium', 'Premium'),
    ('economique', 'Économique'),
]
service_type = models.CharField(
    max_length=20, 
    choices=SERVICE_TYPE_CHOICES, 
    default='standard'
)
```

#### 4. **Endpoints Manquants**

##### A. Estimation Simple
```
POST /api/pricing/estimate
Input: {distance_km, duration_min, service_type}
Output: {estimated_price, currency}
```

##### B. Courses Disponibles
```
GET /api/courses/available
Retourne les courses avec status='en_attente'
```

---

## 🔄 WORKFLOW OPTIMISÉ

### 1️⃣ Client Demande Estimation

**Endpoint** : `POST /api/pricing/estimate`

```json
{
  "distance_km": 10.5,
  "duration_min": 25,
  "service_type": "standard"
}
```

**Réponse** :
```json
{
  "estimated_price": "7500",
  "currency": "CDF",
  "breakdown": {
    "base_fare": "2000",
    "distance_cost": "5250",
    "time_cost": "250"
  }
}
```

### 2️⃣ Client Crée la Course

**Endpoint** : `POST /api/rides`

```json
{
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
  "distance": 10.5,
  "duration_min": 25,
  "estimated_price": "7500",
  "service_type": "standard"
}
```

**Réponse** :
```json
{
  "id": 123,
  "status": "en_attente",
  "estimated_price": "7500",
  "request_time": "2026-03-06T10:00:00Z"
}
```

### 3️⃣ Chauffeurs Voient Courses Disponibles

**Endpoint** : `GET /api/rides/available`

**Réponse** :
```json
{
  "count": 5,
  "results": [
    {
      "id": 123,
      "pickup_location": {...},
      "destination": {...},
      "estimated_price": "7500",
      "distance": 10.5,
      "status": "en_attente",
      "request_time": "2026-03-06T10:00:00Z"
    }
  ]
}
```

### 4️⃣ Chauffeur Accepte la Course

**Endpoint** : `PATCH /api/rides/123/accept`

```json
{
  "status": "acceptee",
  "driver": {
    "id": 45,
    "name": "Jean Mukendi",
    "phone": "+243900000001",
    "rating": 4.8
  },
  "accepted_time": "2026-03-06T10:05:00Z"
}
```

### 5️⃣ Chauffeur Démarre la Course

**Endpoint** : `PATCH /api/rides/123/start`

```json
{
  "status": "en_cours",
  "start_time": "2026-03-06T10:15:00Z"
}
```

### 6️⃣ Chauffeur Termine la Course

**Endpoint** : `PATCH /api/rides/123/finish`

```json
{
  "status": "terminee",
  "end_time": "2026-03-06T10:40:00Z",
  "final_price": "7800",
  "actual_duration_min": 27
}
```

### 7️⃣ Client Paie

**Endpoint** : `POST /api/payments`

```json
{
  "ride": 123,
  "amount": "7800",
  "payment_method": "mobile_money",
  "payment_details": {
    "provider": "Orange Money",
    "transaction_id": "TXN123456"
  }
}
```

### 8️⃣ Client Évalue le Chauffeur

**Endpoint** : `POST /api/ratings`

```json
{
  "ride": 123,
  "driver": 45,
  "score": 5.0,
  "comment": "Excellent service, chauffeur professionnel"
}
```

---

## 🎯 ARCHITECTURE CIBLE

### Séparation des Responsabilités

#### Flutter (Frontend Mobile)
- ✅ Sélection points départ/arrivée
- ✅ Calcul distance (Google Maps)
- ✅ Calcul durée estimée
- ✅ Affichage carte et itinéraire
- ✅ UI/UX
- ❌ Calcul de prix (délégué au backend)

#### Django Backend
- ✅ Calcul du prix officiel
- ✅ Création et gestion des courses
- ✅ Matching chauffeur
- ✅ Workflow des statuts
- ✅ Paiements
- ✅ Historique et statistiques

---

## 📊 DIAGRAMME DE FLUX

```
┌─────────────┐
│   CLIENT    │
│  (Flutter)  │
└──────┬──────┘
       │
       │ 1. POST /api/pricing/estimate
       │    {distance_km, duration_min}
       ▼
┌──────────────────────┐
│   PRICING SERVICE    │
│  (Django Backend)    │
│                      │
│ • Calcule prix base  │
│ • Applique facteurs  │
│ • Retourne prix      │
└──────────┬───────────┘
           │
           │ estimated_price
           ▼
       ┌────────┐
       │ CLIENT │ 2. Valide et crée course
       └────┬───┘    POST /api/rides
            │
            │ {pickup, destination, price}
            ▼
     ┌──────────────┐
     │  RIDE MODEL  │
     │ status:      │
     │ en_attente   │
     └──────┬───────┘
            │
            │ 3. Notifie chauffeurs disponibles
            ▼
  ┌──────────────────────┐
  │ CHAUFFEURS PROCHES   │
  │ GET /api/rides/      │
  │     available        │
  └──────┬───────────────┘
         │
         │ 4. Chauffeur accepte
         │    PATCH /api/rides/{id}/accept
         ▼
   ┌──────────────┐
   │  RIDE MODEL  │
   │ status:      │
   │ acceptee     │
   │ driver: X    │
   └──────┬───────┘
          │
          │ 5. PATCH /api/rides/{id}/start
          ▼
    ┌──────────────┐
    │  RIDE MODEL  │
    │ status:      │
    │ en_cours     │
    └──────┬───────┘
           │
           │ 6. PATCH /api/rides/{id}/finish
           ▼
     ┌──────────────┐
     │  RIDE MODEL  │
     │ status:      │
     │ terminee     │
     │ final_price  │
     └──────┬───────┘
            │
            │ 7. POST /api/payments
            ▼
      ┌──────────────┐
      │   PAYMENT    │
      │   CREATED    │
      └──────┬───────┘
             │
             │ 8. POST /api/ratings
             ▼
       ┌──────────────┐
       │   RATING     │
       │   CREATED    │
       └──────────────┘
```

---

## 🔐 PERMISSIONS

### Client
- ✅ Créer course
- ✅ Voir ses courses
- ✅ Annuler course (si en_attente)
- ✅ Évaluer chauffeur (après terminee)
- ✅ Voir historique

### Chauffeur
- ✅ Voir courses disponibles (en_attente)
- ✅ Accepter course
- ✅ Démarrer course
- ✅ Terminer course
- ✅ Voir ses courses
- ❌ Annuler course acceptée

### Admin
- ✅ Tout gérer
- ✅ Modifier configuration pricing
- ✅ Voir statistiques
- ✅ Gérer utilisateurs

---

## 📦 FICHIERS À CRÉER/MODIFIER

### À Créer
1. ✅ `/backend/payments/views.py` - Ajouter `PricingEstimateViewSet`
2. ✅ `/backend/rides/serializers.py` - Ajouter serializers optimisés
3. ✅ Documentation `/OPTIMISATIONS_BACKEND.md`

### À Modifier
1. ✅ `/backend/rides/models.py` - Ajouter `duration_min`, `service_type`, changer statuts
2. ✅ `/backend/rides/views.py` - Ajouter action `available`
3. ✅ `/backend/rides/serializers.py` - Adapter aux nouveaux champs
4. ✅ `/backend/payments/urls.py` - Ajouter routes estimation

---

## 🚀 PROCHAINES ÉTAPES

1. ✅ Créer migration pour nouveaux champs Ride
2. ✅ Implémenter endpoint `/api/pricing/estimate`
3. ✅ Ajouter action `available` au RideViewSet
4. ✅ Adapter serializers
5. ✅ Tester workflow complet
6. ✅ Mettre à jour documentation API

---

## 📝 NOTES IMPORTANTES

- **Ne pas casser l'existant** : Toutes les modifications sont additives
- **Migrations** : Créer migrations Django pour changements de modèles
- **Tests** : Tester chaque endpoint individuellement
- **Documentation** : Mettre à jour la doc API après chaque changement
- **Performances** : Utiliser `select_related` et `prefetch_related`
- **Sécurité** : Valider toutes les entrées utilisateur
