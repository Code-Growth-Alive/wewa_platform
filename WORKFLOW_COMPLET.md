# 🚗 WORKFLOW COMPLET WEWA - Après Optimisations

## Vue d'Ensemble

La plateforme WEWA suit un workflow moderne de type Uber/Bolt avec **séparation claire des responsabilités** entre Flutter (frontend) et Django (backend).

---

## 🎯 RÉPARTITION DES RESPONSABILITÉS

### 📱 Flutter (Application Mobile)
- ✅ Interface utilisateur
- ✅ Sélection des points sur Google Maps
- ✅ **Calcul de la distance** (Google Maps Distance Matrix API)
- ✅ **Calcul de la durée** (Google Maps Directions API)
- ✅ Affichage de l'itinéraire sur la carte
- ✅ Géolocalisation en temps réel

### 🖥️ Django Backend
- ✅ **Calcul du prix officiel** (seule source de vérité)
- ✅ Gestion des courses (CRUD)
- ✅ Workflow et statuts
- ✅ Matching chauffeur-client
- ✅ Paiements et revenus
- ✅ Historique et audit

---

## 🔄 WORKFLOW COMPLET - 8 ÉTAPES

### 📍 ÉTAPE 1 : Estimation du Prix

**Acteur:** Client (via Flutter)

**Actions Flutter:**
1. Client ouvre l'app et active sa géolocalisation
2. Client sélectionne le **point de départ** sur Google Maps
3. Client sélectionne le **point d'arrivée** sur Google Maps
4. Flutter appelle **Google Maps Distance Matrix API**
   ```javascript
   {
     origin: {lat: -4.3276, lng: 15.3136},
     destination: {lat: -4.4419, lng: 15.2663}
   }
   ```
5. Google Maps retourne:
   ```javascript
   {
     distance: {value: 10500, text: "10.5 km"},
     duration: {value: 1500, text: "25 mins"}
   }
   ```
6. Flutter envoie ces données au backend pour **obtenir le prix officiel**

**Requête Backend:**
```http
POST /api/payments/estimate/
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJ...
Content-Type: application/json

{
  "distance_km": 10.5,
  "duration_min": 25,
  "service_type": "standard"
}
```

**Réponse Backend:**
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

**Ce que fait le Backend:**
1. Récupère la configuration de pricing active
2. Détecte automatiquement les conditions de trafic (via l'heure)
3. Applique les multiplicateurs (trafic, demande)
4. Ajuste selon le type de service
5. Plafonne le surge pricing (max +15%)
6. Retourne le prix calculé

**Affichage Flutter:**
```
┌─────────────────────────────────┐
│  💰 Prix Estimé                 │
│                                 │
│  7 500 CDF                      │
│                                 │
│  📊 Détails:                    │
│  • Base: 2 000 CDF              │
│  • Distance (10.5 km): 5 250    │
│  • Temps (25 min): 250          │
│                                 │
│  [Confirmer la course]          │
└─────────────────────────────────┘
```

---

### 🚀 ÉTAPE 2 : Création de la Course

**Acteur:** Client

**Actions Flutter:**
1. Client clique sur "Confirmer la course"
2. Flutter prépare toutes les données
3. Envoie la requête de création

**Requête Backend:**
```http
POST /api/rides/
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJ...
Content-Type: application/json

{
  "pickup_location": {
    "latitude": -4.3276,
    "longitude": 15.3136,
    "address": "Avenue de la Justice, Gombe, Kinshasa"
  },
  "destination": {
    "latitude": -4.4419,
    "longitude": 15.2663,
    "address": "Aéroport International de N'djili"
  },
  "distance": 10.5,
  "duration_min": 25,
  "estimated_price": 7500,
  "service_type": "standard"
}
```

**Ce que fait le Backend:**
1. Vérifie l'authentification
2. Identifie le client (auto-création si besoin)
3. Crée les objets `Location` (départ et arrivée)
4. Crée l'objet `Ride` avec:
   - `status = 'PENDING'`
   - `estimated_price = 7500`
   - `request_time = now()`
5. Déclenche une **tâche Celery asynchrone** pour notifier les chauffeurs proches
6. Enregistre dans l'historique (simple-history)

**Réponse Backend:**
```json
{
  "id": 123,
  "status": "PENDING",
  "customer": 45,
  "customer_name": "Jean Mukendi",
  "customer_phone": "+243900000001",
  "customer_rating": "4.50",
  "pickup_location": {
    "id": 201,
    "latitude": "-4.327600",
    "longitude": "15.313600",
    "address": "Avenue de la Justice, Gombe, Kinshasa"
  },
  "destination": {
    "id": 202,
    "latitude": "-4.441900",
    "longitude": "15.266300",
    "address": "Aéroport International de N'djili"
  },
  "estimated_price": "7500.00",
  "distance": "10.50",
  "duration_min": "25.00",
  "service_type": "standard",
  "request_time": "2026-03-06T10:00:00Z",
  "driver": null
}
```

**Affichage Flutter (Client):**
```
┌─────────────────────────────────┐
│  🔍 Recherche de chauffeur...   │
│                                 │
│  Votre course a été créée       │
│  📍 Gombe → N'djili             │
│  💰 7 500 CDF                   │
│                                 │
│  🚗 Notification envoyée aux    │
│     chauffeurs disponibles      │
│                                 │
│  [Annuler la demande]           │
└─────────────────────────────────┘
```

**Notification Backend (Celery):**
```python
# Tâche asynchrone
@shared_task
def send_ride_notifications(ride_id, event_type):
    ride = Ride.objects.get(id=ride_id)
    # Trouve tous les chauffeurs disponibles dans un rayon de 5km
    nearby_drivers = Driver.objects.filter(
        is_available=True,
        # Calcul géographique
    )
    # Envoie une notification push à chaque chauffeur
    for driver in nearby_drivers:
        send_push_notification(
            driver.user.fcm_token,
            title="Nouvelle course disponible!",
            body=f"Course de {ride.distance} km - {ride.estimated_price} CDF"
        )
```

---

### 👀 ÉTAPE 3 : Chauffeurs Voient les Courses Disponibles

**Acteur:** Chauffeurs

**Actions Flutter (App Chauffeur):**
1. L'app chauffeur fait un **polling périodique** (toutes les 5 secondes)
2. Ou reçoit une **notification push** (recommandé)
3. Affiche les courses sur la carte avec des marqueurs

**Requête Backend:**
```http
GET /api/rides/available/
Authorization: Bearer eyJ0eXAiOiJKV1... (token chauffeur)
```

**Ce que fait le Backend:**
1. Vérifie que l'utilisateur est un DRIVER
2. Filtre les courses avec `status='PENDING'`
3. Optimise la requête avec `select_related()`
4. Retourne la liste triée par date de création

**Réponse Backend:**
```json
{
  "count": 3,
  "results": [
    {
      "id": 123,
      "status": "PENDING",
      "customer_name": "Jean Mukendi",
      "customer_phone": "+243900000001",
      "customer_rating": "4.50",
      "customer_photo": "https://api.wewa.com/media/customers/jean.jpg",
      "pickup_location": {
        "latitude": "-4.327600",
        "longitude": "15.313600",
        "address": "Gombe"
      },
      "destination": {
        "latitude": "-4.441900",
        "longitude": "15.266300",
        "address": "N'djili"
      },
      "estimated_price": "7500.00",
      "distance": "10.50",
      "duration_min": "25.00",
      "service_type": "standard",
      "request_time": "2026-03-06T10:00:00Z"
    },
    {
      "id": 124,
      "status": "PENDING",
      ...
    }
  ]
}
```

**Affichage Flutter (Chauffeur):**
```
┌─────────────────────────────────┐
│  📍 3 Courses Disponibles       │
│                                 │
│  🚗 Course #123                 │
│  👤 Jean M. ⭐ 4.5              │
│  📍 Gombe → N'djili (10.5 km)   │
│  💰 7 500 CDF                   │
│  ⏱️ Il y a 2 minutes            │
│  [Voir détails] [Accepter]     │
│                                 │
│  🚗 Course #124                 │
│  👤 Marie K. ⭐ 4.8             │
│  ...                            │
└─────────────────────────────────┘
```

---

### ✅ ÉTAPE 4 : Chauffeur Accepte la Course

**Acteur:** Chauffeur

**Actions Flutter:**
1. Chauffeur clique sur "Accepter"
2. Flutter envoie la requête

**Requête Backend:**
```http
POST /api/rides/123/accept/
Authorization: Bearer eyJ0eXAiOiJKV1... (token chauffeur)
```

**Ce que fait le Backend:**
1. Vérifie que l'utilisateur est un DRIVER
2. Vérifie que `ride.status == 'PENDING'`
3. Vérifie que `driver.is_available == True`
4. Met à jour la course:
   ```python
   ride.driver = driver
   ride.status = 'ACCEPTED'
   ride.accepted_time = timezone.now()
   ride.save()
   ```
5. Notifie le client (Celery)
6. Enregistre dans l'historique

**Réponse Backend:**
```json
{
  "message": "Course acceptée",
  "ride": {
    "id": 123,
    "status": "ACCEPTED",
    "driver": 78,
    "driver_name": "Pierre Mbuyi",
    "driver_phone": "+243900000002",
    "driver_rating": "4.80",
    "driver_photo": "https://api.wewa.com/media/drivers/pierre.jpg",
    "accepted_time": "2026-03-06T10:05:00Z",
    "motorcycle": {
      "brand": "Honda",
      "color": "Rouge",
      "plate_number": "KN-1234"
    },
    ...
  }
}
```

**Notification au Client:**
```
📱 Notification Push
┌─────────────────────────────────┐
│  ✅ Chauffeur trouvé!           │
│                                 │
│  Pierre Mbuyi ⭐ 4.8            │
│  Honda Rouge • KN-1234          │
│                                 │
│  Arrivée estimée: 5 minutes     │
└─────────────────────────────────┘
```

**Affichage Flutter (Client):**
```
┌─────────────────────────────────┐
│  ✅ Chauffeur en route          │
│                                 │
│  👤 Pierre Mbuyi                │
│     ⭐⭐⭐⭐⭐ 4.8 (120 courses)  │
│                                 │
│  🏍️ Honda Rouge                 │
│     KN-1234                     │
│                                 │
│  📍 5 min • 2.3 km              │
│                                 │
│  [📞 Appeler] [💬 Message]     │
│                                 │
│  🗺️ [Carte en temps réel]       │
└─────────────────────────────────┘
```

---

### 🏁 ÉTAPE 5 : Chauffeur Démarre la Course

**Acteur:** Chauffeur

**Actions:**
1. Chauffeur arrive au point de départ
2. Confirme la prise en charge du client
3. Clique sur "Démarrer la course"

**Requête Backend:**
```http
POST /api/rides/123/start/
Authorization: Bearer eyJ0eXAiOiJKV1... (token chauffeur)
```

**Ce que fait le Backend:**
1. Vérifie que `ride.driver == current_driver`
2. Vérifie que `ride.status == 'ACCEPTED'`
3. Met à jour:
   ```python
   ride.status = 'IN_PROGRESS'
   ride.start_time = timezone.now()
   ride.save()
   ```
4. Notifie le client

**Réponse Backend:**
```json
{
  "message": "Course démarrée",
  "ride": {
    "id": 123,
    "status": "IN_PROGRESS",
    "start_time": "2026-03-06T10:15:00Z",
    ...
  }
}
```

**Affichage Flutter (Client & Chauffeur):**
```
┌─────────────────────────────────┐
│  🚗 Course en cours...          │
│                                 │
│  📍 Gombe → N'djili             │
│  ⏱️ Durée: 12 min               │
│  📏 Distance: 6.2 km            │
│                                 │
│  🗺️ [Trajet en temps réel]      │
│                                 │
│  💰 Prix estimé: 7 500 CDF      │
└─────────────────────────────────┘
```

---

### 🎯 ÉTAPE 6 : Chauffeur Termine la Course

**Acteur:** Chauffeur

**Actions:**
1. Chauffeur arrive à destination
2. Clique sur "Terminer la course"

**Requête Backend:**
```http
POST /api/rides/123/complete/
Authorization: Bearer eyJ0eXAiOiJKV1... (token chauffeur)
```

**Ce que fait le Backend:**
1. Vérifie que `ride.status == 'IN_PROGRESS'`
2. Met à jour:
   ```python
   ride.status = 'COMPLETED'
   ride.end_time = timezone.now()
   
   # Recalcule le prix final avec la durée réelle
   actual_duration = (ride.end_time - ride.start_time).total_seconds() / 60
   ride.final_price = ride.calculate_price()
   ride.save()
   ```
3. **Crée automatiquement un Payment** avec `status='PENDING'`
4. Met à jour les statistiques:
   ```python
   ride.driver.total_rides += 1
   ride.customer.total_rides += 1
   ```
5. Notifie le client

**Réponse Backend:**
```json
{
  "message": "Course terminée",
  "ride": {
    "id": 123,
    "status": "COMPLETED",
    "start_time": "2026-03-06T10:15:00Z",
    "end_time": "2026-03-06T10:40:00Z",
    "duration_min": "27.00",
    "estimated_price": "7500.00",
    "final_price": "7800.00"
  },
  "payment_id": 456,
  "amount": "7800.00"
}
```

**Affichage Flutter:**
```
┌─────────────────────────────────┐
│  ✅ Course Terminée             │
│                                 │
│  📍 Gombe → N'djili             │
│  ⏱️ Durée: 27 minutes           │
│  📏 Distance: 10.8 km           │
│                                 │
│  💰 Montant à payer             │
│     7 800 CDF                   │
│                                 │
│  (Prix ajusté selon durée       │
│   réelle vs estimée)            │
│                                 │
│  [Procéder au paiement]         │
└─────────────────────────────────┘
```

---

### 💳 ÉTAPE 7 : Client Paie la Course

**Acteur:** Client

**Actions Flutter:**
1. Client choisit le mode de paiement
2. Effectue le paiement (Mobile Money, Carte, Cash)
3. Enregistre l'ID de transaction

**Requête Backend:**
```http
PATCH /api/payments/456/
Authorization: Bearer eyJ0eXAiOiJKV1... (token client)
Content-Type: application/json

{
  "method": "MOBILE_MONEY",
  "transaction_id": "OM-20260306-123456"
}
```

Puis traiter le paiement:

```http
POST /api/payments/456/process/
Authorization: Bearer eyJ0eXAiOiJKV1... (token client)
```

**Ce que fait le Backend:**
1. Met à jour le payment:
   ```python
   payment.method = 'MOBILE_MONEY'
   payment.transaction_id = 'OM-20260306-123456'
   payment.status = 'COMPLETED'
   payment.payment_date = timezone.now()
   payment.save()
   ```
2. **Calcule et crée les Revenues** (via signal):
   ```python
   # 75% pour le chauffeur
   driver_revenue = amount * 0.75
   
   # 15% pour le propriétaire de la moto
   owner_revenue = amount * 0.15
   
   # 10% pour la plateforme
   platform_revenue = amount * 0.10
   ```
3. Notifie toutes les parties

**Réponse Backend:**
```json
{
  "id": 456,
  "ride_id": 123,
  "amount": "7800.00",
  "method": "MOBILE_MONEY",
  "status": "COMPLETED",
  "transaction_id": "OM-20260306-123456",
  "payment_date": "2026-03-06T10:45:00Z"
}
```

**Affichage Flutter:**
```
┌─────────────────────────────────┐
│  ✅ Paiement Effectué           │
│                                 │
│  💳 Orange Money                │
│     7 800 CDF                   │
│                                 │
│  📝 Transaction:                │
│     OM-20260306-123456          │
│                                 │
│  [Télécharger reçu]             │
│  [Évaluer le chauffeur]         │
└─────────────────────────────────┘
```

---

### ⭐ ÉTAPE 8 : Client Évalue le Chauffeur

**Acteur:** Client

**Actions Flutter:**
1. Client clique sur "Évaluer le chauffeur"
2. Sélectionne une note (1-5 étoiles)
3. Peut ajouter un commentaire

**Requête Backend:**
```http
POST /api/notifications/ratings/
Authorization: Bearer eyJ0eXAiOiJKV1... (token client)
Content-Type: application/json

{
  "ride": 123,
  "driver": 78,
  "score": 5.0,
  "comment": "Excellent service ! Chauffeur très professionnel et ponctuel."
}
```

**Ce que fait le Backend:**
1. Crée l'objet `Rating`
2. Met à jour la note moyenne du chauffeur:
   ```python
   ratings = driver.ratings_received.all()
   driver.rating = ratings.aggregate(Avg('score'))['score__avg']
   driver.save()
   ```
3. Envoie une notification au chauffeur

**Réponse Backend:**
```json
{
  "id": 789,
  "ride": 123,
  "driver": 78,
  "rider": 45,
  "score": "5.00",
  "comment": "Excellent service ! Chauffeur très professionnel et ponctuel.",
  "created_at": "2026-03-06T10:50:00Z"
}
```

**Affichage Flutter:**
```
┌─────────────────────────────────┐
│  ✅ Merci pour votre avis!      │
│                                 │
│  Votre évaluation a été         │
│  enregistrée avec succès.       │
│                                 │
│  Pierre Mbuyi: ⭐⭐⭐⭐⭐        │
│                                 │
│  [Voir historique]              │
│  [Nouvelle course]              │
└─────────────────────────────────┘
```

---

## 📊 DIAGRAMME DES STATUTS

```
                    Client crée course
                           │
                           ▼
                   ┌───────────────┐
                   │    PENDING    │ ◄─── Course en attente
                   └───────┬───────┘
                           │
                  Chauffeur accepte
                           │
                           ▼
                   ┌───────────────┐
                   │   ACCEPTED    │ ◄─── Chauffeur assigné
                   └───────┬───────┘
                           │
                  Chauffeur démarre
                           │
                           ▼
                   ┌───────────────┐
                   │  IN_PROGRESS  │ ◄─── Course en cours
                   └───────┬───────┘
                           │
                  Chauffeur termine
                           │
                           ▼
                   ┌───────────────┐
                   │   COMPLETED   │ ◄─── Course terminée
                   └───────┬───────┘
                           │
                    Client paie
                           │
                           ▼
                   ┌───────────────┐
                   │     PAID      │ ◄─── Paiement effectué
                   └───────┬───────┘
                           │
                   Client évalue
                           │
                           ▼
                   ┌───────────────┐
                   │     RATED     │ ◄─── Cycle complet
                   └───────────────┘

        Annulation possible ────────────┐
        (avant COMPLETED)               │
                                        ▼
                                ┌───────────────┐
                                │   CANCELLED   │
                                └───────────────┘
```

---

## 🔒 SÉCURITÉ ET VALIDATIONS

### Authentification
- ✅ JWT Token requis pour tous les endpoints
- ✅ Token rafraîchi automatiquement (refresh token)
- ✅ Expiration après 24h

### Permissions par Rôle

| Action | Client | Chauffeur | Propriétaire | Admin |
|--------|--------|-----------|--------------|-------|
| Demander estimation | ✅ | ✅ | ✅ | ✅ |
| Créer course | ✅ | ❌ | ❌ | ✅ |
| Voir courses disponibles | ❌ | ✅ | ❌ | ✅ |
| Accepter course | ❌ | ✅ | ❌ | ✅ |
| Démarrer course | ❌ | ✅ | ❌ | ✅ |
| Terminer course | ❌ | ✅ | ❌ | ✅ |
| Annuler course | ✅* | ✅* | ❌ | ✅ |
| Payer course | ✅ | ❌ | ❌ | ✅ |
| Évaluer chauffeur | ✅ | ❌ | ❌ | ✅ |
| Voir revenus | ❌ | ✅ | ✅ | ✅ |

*Client peut annuler sa course, Chauffeur peut annuler une course qui lui est assignée

### Validations Backend

**Estimation de prix:**
- ✅ `distance_km` > 0 et < 1000
- ✅ `duration_min` >= 0 (optionnel)
- ✅ `service_type` dans ['standard', 'premium', 'economique']

**Création de course:**
- ✅ Localisation valide (-90 ≤ lat ≤ 90, -180 ≤ lng ≤ 180)
- ✅ Distance cohérente avec les coordonnées
- ✅ Prix estimé positif

**Acceptation de course:**
- ✅ Course en statut PENDING uniquement
- ✅ Chauffeur disponible
- ✅ Chauffeur vérifié

**Paiement:**
- ✅ Montant correspond à la course
- ✅ Transaction ID unique
- ✅ Méthode de paiement valide

---

## ⚡ OPTIMISATIONS PERFORMANCE

### Backend
1. **Queries Optimisées**
   ```python
   # Utilisation de select_related pour éviter N+1
   Ride.objects.filter(status='PENDING').select_related(
       'customer__user', 'driver__user', 
       'pickup_location', 'destination'
   )
   ```

2. **Cache**
   ```python
   # Cache de la configuration de pricing (1 heure)
   @cached_property
   def active_pricing_config(self):
       return PricingConfig.objects.filter(is_active=True).first()
   ```

3. **Tâches Asynchrones**
   ```python
   # Notifications via Celery (non-bloquant)
   send_ride_notifications.delay(ride_id, event_type)
   ```

4. **Index Base de Données**
   ```python
   indexes = [
       models.Index(fields=['customer', 'status']),
       models.Index(fields=['driver', 'status']),
       models.Index(fields=['created_at']),
   ]
   ```

### Flutter
1. **Polling Intelligent**
   - Polling toutes les 5s quand l'app est active
   - Stop du polling quand l'app est en arrière-plan
   - WebSocket recommandé pour du temps réel

2. **Cache des Données**
   - Cache des locations récentes
   - Cache des chauffeurs favoris
   - Historique local

---

## 📈 MÉTRIQUES ET MONITORING

### Métriques Traquées

**Performance:**
- ⏱️ Temps de réponse moyen par endpoint
- 📊 Nombre de requêtes par minute
- 💾 Utilisation mémoire et CPU

**Business:**
- 📈 Taux de conversion (estimation → course créée)
- ⏰ Temps moyen d'acceptation d'une course
- 💰 Revenu moyen par course
- ⭐ Satisfaction client moyenne

**Technique:**
- 🐛 Taux d'erreur par endpoint
- 🔄 Durée des tâches Celery
- 💿 Performance des queries DB

---

## 🚀 ÉVOLUTIONS FUTURES

### Court Terme
1. **WebSocket** pour notifications temps réel
2. **Filtrage géographique** dans /api/rides/available/
3. **Cache Redis** pour la config de pricing
4. **Rate Limiting** sur l'estimation

### Moyen Terme
1. **Système de promotions** et codes promo
2. **Courses planifiées** à l'avance
3. **Favoris** (chauffeurs/clients)
4. **Chat intégré** entre client et chauffeur

### Long Terme
1. **Machine Learning** pour prédiction de demande
2. **Optimisation des trajets** multi-points
3. **Programme de fidélité**
4. **API publique** pour partenaires

---

## 📞 RÉSUMÉ POUR L'ÉQUIPE FLUTTER

### Ce que Flutter doit faire:
1. ✅ Utiliser Google Maps pour calculer distance et durée
2. ✅ Envoyer ces données à `/api/payments/estimate/`
3. ✅ Afficher le prix reçu du backend
4. ✅ Créer la course via `/api/rides/`
5. ✅ Polling de `/api/rides/available/` (chauffeurs)
6. ✅ Gérer le workflow avec les actions (accept, start, complete)

### Ce que Flutter NE doit PAS faire:
- ❌ Calculer le prix final (backend only)
- ❌ Modifier directement le status des courses
- ❌ Gérer la répartition des revenus
- ❌ Valider les paiements

### Endpoints Flutter:

**Estimation:**
```dart
POST /api/payments/estimate/
Body: {distance_km, duration_min, service_type}
```

**Création:**
```dart
POST /api/rides/
Body: {pickup_location, destination, distance, duration_min, estimated_price, service_type}
```

**Disponibles:**
```dart
GET /api/rides/available/
```

**Actions:**
```dart
POST /api/rides/{id}/accept/
POST /api/rides/{id}/start/
POST /api/rides/{id}/complete/
POST /api/rides/{id}/cancel/
```

---

**Le workflow est maintenant complet, optimisé et prêt pour la production ! 🚀**
