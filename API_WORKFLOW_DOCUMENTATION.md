# 📚 API Documentation - Workflow Complet WEWA

## Architecture VTC Optimisée

### Responsabilités

**Flutter (Mobile App)**
- ✅ Sélection points départ/arrivée via Google Maps
- ✅ Calcul distance et durée via Google Maps API
- ✅ Affichage carte et itinéraire
- ✅ Interface utilisateur
- ❌ Calcul de prix (délégué au backend)

**Django Backend**
- ✅ Calcul du prix officiel
- ✅ Gestion du cycle de vie des courses
- ✅ Matching chauffeur-client
- ✅ Paiements et historique

---

## 🔄 WORKFLOW COMPLET D'UNE COURSE

### Étape 1 : Estimation du Prix

**Ce que fait Flutter :**
1. Utilisateur sélectionne départ et destination
2. Google Maps calcule distance et durée
3. Flutter envoie ces données au backend

**Endpoint :** `POST /api/payments/estimate/`

**Headers :**
```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body :**
```json
{
  "distance_km": 10.5,
  "duration_min": 25,
  "service_type": "standard"
}
```

**Response (200 OK) :**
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

**Codes d'erreur :**
- `400` : Données invalides
- `401` : Non authentifié
- `500` : Erreur serveur

---

### Étape 2 : Création de la Course

**Ce que fait Flutter :**
1. Affiche le prix estimé au client
2. Client confirme et crée la course
3. Envoie toutes les données au backend

**Endpoint :** `POST /api/rides/`

**Request Body :**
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
  "estimated_price": 7500,
  "service_type": "standard"
}
```

**Response (201 CREATED) :**
```json
{
  "id": 123,
  "status": "PENDING",
  "customer": 45,
  "customer_name": "Jean Client",
  "customer_phone": "+243900000001",
  "pickup_location": {
    "id": 67,
    "latitude": "-4.327600",
    "longitude": "15.313600",
    "address": "Gombe, Kinshasa"
  },
  "destination": {
    "id": 68,
    "latitude": "-4.441900",
    "longitude": "15.266300",
    "address": "N'djili, Kinshasa"
  },
  "estimated_price": "7500.00",
  "distance": "10.50",
  "duration_min": "25.00",
  "service_type": "standard",
  "request_time": "2026-03-06T10:00:00Z",
  "created_at": "2026-03-06T10:00:00Z"
}
```

**Que fait le backend :**
- Crée les objets Location
- Crée la course avec status='PENDING'
- Notifie les chauffeurs disponibles (asynchrone)
- Retourne la course créée

---

### Étape 3 : Chauffeurs Voient les Courses Disponibles

**Ce que fait Flutter (App Chauffeur) :**
1. Rafraîchissement périodique (ex: toutes les 5 secondes)
2. Affiche les courses disponibles sur la carte
3. Chauffeur peut voir les détails

**Endpoint :** `GET /api/rides/available/`

**Headers :**
```http
Authorization: Bearer <token_chauffeur>
```

**Response (200 OK) :**
```json
{
  "count": 5,
  "results": [
    {
      "id": 123,
      "status": "PENDING",
      "customer_name": "Jean Client",
      "customer_phone": "+243900000001",
      "customer_rating": "4.50",
      "pickup_location": {
        "latitude": "-4.327600",
        "longitude": "15.313600",
        "address": "Gombe, Kinshasa"
      },
      "destination": {
        "latitude": "-4.441900",
        "longitude": "15.266300",
        "address": "N'djili, Kinshasa"
      },
      "estimated_price": "7500.00",
      "distance": "10.50",
      "duration_min": "25.00",
      "service_type": "standard",
      "request_time": "2026-03-06T10:00:00Z"
    }
  ]
}
```

**Permissions :**
- ✅ DRIVER uniquement
- ❌ CUSTOMER, OWNER, autres : 403 Forbidden

---

### Étape 4 : Chauffeur Accepte la Course

**Ce que fait Flutter (App Chauffeur) :**
1. Chauffeur clique sur "Accepter"
2. Envoie la requête au backend

**Endpoint :** `POST /api/rides/{id}/accept/`

**Headers :**
```http
Authorization: Bearer <token_chauffeur>
Content-Type: application/json
```

**Request Body :** (vide)

**Response (200 OK) :**
```json
{
  "message": "Course acceptée",
  "ride": {
    "id": 123,
    "status": "ACCEPTED",
    "driver": 78,
    "driver_name": "Pierre Chauffeur",
    "driver_phone": "+243900000002",
    "driver_rating": "4.80",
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

**Validations backend :**
- ✅ Vérifie que status='PENDING'
- ✅ Vérifie que chauffeur est disponible
- ✅ Assigne le chauffeur
- ✅ Change status à 'ACCEPTED'
- ✅ Notifie le client (asynchrone)

**Codes d'erreur :**
- `403` : Utilisateur n'est pas chauffeur
- `400` : Course déjà acceptée ou chauffeur indisponible

---

### Étape 5 : Chauffeur Démarre la Course

**Endpoint :** `POST /api/rides/{id}/start/`

**Headers :**
```http
Authorization: Bearer <token_chauffeur>
```

**Response (200 OK) :**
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

**Validations backend :**
- ✅ Vérifie que status='ACCEPTED'
- ✅ Vérifie que le chauffeur est bien assigné
- ✅ Change status à 'IN_PROGRESS'
- ✅ Enregistre l'heure de départ
- ✅ Notifie le client

---

### Étape 6 : Chauffeur Termine la Course

**Endpoint :** `POST /api/rides/{id}/complete/`

**Response (200 OK) :**
```json
{
  "message": "Course terminée",
  "ride": {
    "id": 123,
    "status": "COMPLETED",
    "end_time": "2026-03-06T10:40:00Z",
    "final_price": "7800.00"
  },
  "payment_id": 456,
  "amount": "7800.00"
}
```

**Ce que fait le backend :**
1. Vérifie status='IN_PROGRESS'
2. Change status à 'COMPLETED'
3. Enregistre l'heure de fin
4. Recalcule le prix final (avec durée réelle)
5. Crée un Payment automatiquement avec status='PENDING'
6. Met à jour les statistiques (total_rides)
7. Notifie le client

---

### Étape 7 : Client Paie la Course

**Endpoint :** `POST /api/payments/`

**Request Body :**
```json
{
  "ride": 123,
  "amount": 7800,
  "method": "MOBILE_MONEY",
  "transaction_id": "MM-123456789"
}
```

**Ou bien mettre à jour le payment existant :**

**Endpoint :** `PATCH /api/payments/{payment_id}/`

**Request Body :**
```json
{
  "method": "MOBILE_MONEY",
  "transaction_id": "MM-123456789"
}
```

**Ensuite traiter le paiement :**

**Endpoint :** `POST /api/payments/{payment_id}/process/`

**Response (200 OK) :**
```json
{
  "id": 456,
  "ride_id": 123,
  "amount": "7800.00",
  "method": "MOBILE_MONEY",
  "status": "COMPLETED",
  "transaction_id": "MM-123456789",
  "payment_date": "2026-03-06T10:45:00Z"
}
```

---

### Étape 8 : Client Évalue le Chauffeur

**Endpoint :** `POST /api/notifications/ratings/`

**Request Body :**
```json
{
  "ride": 123,
  "driver": 78,
  "score": 5.0,
  "comment": "Excellent service, chauffeur très professionnel !"
}
```

**Response (201 CREATED) :**
```json
{
  "id": 789,
  "ride": 123,
  "driver": 78,
  "score": "5.00",
  "comment": "Excellent service, chauffeur très professionnel !",
  "created_at": "2026-03-06T10:50:00Z"
}
```

---

## 📊 DIAGRAMME DE STATUTS

```
┌─────────────┐
│   PENDING   │  ← Création de la course
└──────┬──────┘
       │
       │ Chauffeur accepte
       │ POST /api/rides/{id}/accept
       ▼
┌─────────────┐
│  ACCEPTED   │  ← Course assignée au chauffeur
└──────┬──────┘
       │
       │ Chauffeur démarre
       │ POST /api/rides/{id}/start
       ▼
┌─────────────┐
│ IN_PROGRESS │  ← Course en cours
└──────┬──────┘
       │
       │ Chauffeur termine
       │ POST /api/rides/{id}/complete
       ▼
┌─────────────┐
│  COMPLETED  │  ← Course terminée
└──────┬──────┘
       │
       │ Client paie
       │ POST /api/payments/{id}/process
       ▼
┌─────────────┐
│    PAID     │  ← Paiement effectué
└──────┬──────┘
       │
       │ Client évalue
       │ POST /api/ratings
       ▼
┌─────────────┐
│   RATED     │  ← Cycle complet
└─────────────┘

Statut annexe :
┌─────────────┐
│  CANCELLED  │  ← Annulée par client ou chauffeur
└─────────────┘    POST /api/rides/{id}/cancel
```

---

## 🔒 MATRICE DE PERMISSIONS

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

*Client peut annuler sa propre course, Chauffeur peut annuler une course qui lui est assignée

---

## 🧪 EXEMPLES DE TESTS

### Test Complet avec cURL

```bash
# 1. Login Client
curl -X POST http://localhost:8000/api/mobile/token/ \
  -d "phone=+243900000001&password=secret123"

# Sauvegarde token
TOKEN="eyJ0eXAiOiJKV1QiLCJ..."

# 2. Estimation
curl -X POST http://localhost:8000/api/payments/estimate/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "distance_km": 10.5,
    "duration_min": 25,
    "service_type": "standard"
  }'

# 3. Créer course
curl -X POST http://localhost:8000/api/rides/ \
  -H "Authorization: Bearer $TOKEN" \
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

# 4. Login Chauffeur
curl -X POST http://localhost:8000/api/mobile/token/ \
  -d "phone=+243900000002&password=secret123"

TOKEN_DRIVER="eyJ0eXAiOiJKV1QiLCJ..."

# 5. Voir courses disponibles
curl -X GET http://localhost:8000/api/rides/available/ \
  -H "Authorization: Bearer $TOKEN_DRIVER"

# 6. Accepter course
curl -X POST http://localhost:8000/api/rides/123/accept/ \
  -H "Authorization: Bearer $TOKEN_DRIVER"

# 7. Démarrer course
curl -X POST http://localhost:8000/api/rides/123/start/ \
  -H "Authorization: Bearer $TOKEN_DRIVER"

# 8. Terminer course
curl -X POST http://localhost:8000/api/rides/123/complete/ \
  -H "Authorization: Bearer $TOKEN_DRIVER"

# 9. Payer (Client)
curl -X POST http://localhost:8000/api/payments/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "ride": 123,
    "amount": 7800,
    "method": "MOBILE_MONEY",
    "transaction_id": "MM-123456789"
  }'

# 10. Évaluer (Client)
curl -X POST http://localhost:8000/api/notifications/ratings/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "ride": 123,
    "driver": 78,
    "score": 5.0,
    "comment": "Excellent !"
  }'
```

---

## 📱 INTÉGRATION FLUTTER

### Configuration API Client

```dart
class ApiConfig {
  static const String baseUrl = 'http://your-domain.com/api';
  
  // Endpoints
  static const String estimate = '/payments/estimate/';
  static const String rides = '/rides/';
  static const String ridesAvailable = '/rides/available/';
  static const String payments = '/payments/';
  static const String ratings = '/notifications/ratings/';
}
```

### Modèle Dart pour Course

```dart
class Ride {
  final int id;
  final String status;
  final Location pickupLocation;
  final Location destination;
  final double estimatedPrice;
  final double? finalPrice;
  final double distance;
  final double? durationMin;
  final String serviceType;
  final DateTime requestTime;
  final DateTime? acceptedTime;
  final DateTime? startTime;
  final DateTime? endTime;
  
  Ride({
    required this.id,
    required this.status,
    required this.pickupLocation,
    required this.destination,
    required this.estimatedPrice,
    this.finalPrice,
    required this.distance,
    this.durationMin,
    required this.serviceType,
    required this.requestTime,
    this.acceptedTime,
    this.startTime,
    this.endTime,
  });
  
  factory Ride.fromJson(Map<String, dynamic> json) {
    return Ride(
      id: json['id'],
      status: json['status'],
      pickupLocation: Location.fromJson(json['pickup_location']),
      destination: Location.fromJson(json['destination']),
      estimatedPrice: double.parse(json['estimated_price']),
      finalPrice: json['final_price'] != null 
          ? double.parse(json['final_price']) 
          : null,
      distance: double.parse(json['distance']),
      durationMin: json['duration_min'] != null 
          ? double.parse(json['duration_min']) 
          : null,
      serviceType: json['service_type'],
      requestTime: DateTime.parse(json['request_time']),
      acceptedTime: json['accepted_time'] != null 
          ? DateTime.parse(json['accepted_time']) 
          : null,
      startTime: json['start_time'] != null 
          ? DateTime.parse(json['start_time']) 
          : null,
      endTime: json['end_time'] != null 
          ? DateTime.parse(json['end_time']) 
          : null,
    );
  }
}
```

---

## 🎯 POINTS CLÉS

1. **Flutter calcule la distance** avec Google Maps
2. **Backend calcule le prix** official
3. **Les statuts sont gérés côté backend** uniquement
4. **Notifications asynchrones** via Celery
5. **Historique complet** via simple-history
6. **Permissions strictes** par rôle
7. **Validation robuste** à chaque étape

---

## 📞 SUPPORT

Pour toute question sur l'API :
- Documentation Swagger : `/api/docs/`
- Documentation ReDoc : `/api/redoc/`
