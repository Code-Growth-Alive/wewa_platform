# 📚 WEWA Platform API - Documentation Swagger Professionnelle

## ✅ Statut Final: Documentation Complète

La documentation Swagger de la plateforme WEWA a été entièrement restructurée avec une organisation professionnelle pour facilitier l'intégration par chaque couche du frontend.

---

## 🎯 Améliorations Réalisées

### 1. **Configuration Swagger Améliorée** (`backend/main/settings.py`)
- ✅ **26 Tags organisés** par domaine métier (auth, users, rides, motos, paiements, notifications)
- ✅ **Description générale** avec guide des structures de réponse
- ✅ **Sécurité JWT** configurée globalement (Bearer Token)
- ✅ **Interface Swagger UI** avec deep linking, persistence d'auth, tentative d'opération
- ✅ **ReDoc API** pour documentation alternative
- ✅ **Support de filtrage, recherche, tri** sur tous les ViewSets

### 2. **Documentation des ViewSets Web/Admin**

#### 🚕 **Rides Management** (`backend/rides/views.py`)
- ✅ `RideViewSet`: CRUD + Actions (accept, start, complete, cancel, available, estimate_price)
- ✅ `DeliveryViewSet`: CRUD + Actions (accept, pickup, deliver)
- Tags: `Rides - Management (Web/Admin)`, `Rides - Mobile Operations`, `Deliveries - Management`, `Pricing & Estimates`
- Pagination: 20 items/page (max 100)

#### 🏍️ **Motorcycles Management** (`backend/motorcycles/views.py`)
- ✅ `MotorcycleViewSet`: CRUD + Assign/Unassign drivers
- ✅ `FleetManagementViewSet`: Stats, performance metrics
- ✅ `MaintenanceViewSet`: Planning, completion tracking, pending list
- Tags: `Motorcycles - CRUD`, `Motorcycles - Fleet Management`, `Motorcycles - Maintenance`
- Pagination: 20 items/page (max 100)

#### 💳 **Payments & Pricing** (`backend/payments/views.py`)
- ✅ `PricingConfigViewSet`: Configuration de tarification (admin uniquement)
- ✅ `PricingViewSet`: calculate + calculate_auto (tous les paramètres configurables)
- ✅ `PaymentViewSet`: CRUD + Process + Stats
- ✅ `RevenueViewSet`: CRUD + Stats (driver, owner, platform perspective)
- Tags: `Pricing & Estimates`, `Payments - Transactions`, `Payments - Revenue & Earnings`, `Payments - Configuration`  
- Pagination: 20 items/page (max 100)

#### 📢 **Notifications & Messaging** (`backend/notifications/views.py`)
- ✅ `NotificationViewSet`: mark_read, mark_all_read, unread, stats
- ✅ `MessageViewSet`: CRUD + mark_read + conversations + conversation_with
- ✅ `SOSViewSet`: create + resolve + false_alarm + active (throttle 5/hour)
- ✅ `RatingViewSet`: CRUD + my_ratings + stats
- Tags: `Notifications - Core`, `Notifications - Messaging`, `Notifications - SOS & Alerts`, `Notifications - Ratings & Feedback`
- Pagination: 20 items/page (max 100)

### 3. **Documentation des Endpoints Mobiles** *(Tous les URLs conservés)*
- 📱 `/api/mobile/auth/*` - Authentication mobile optimisée
- 📱 `/api/mobile/passengers/*` - Endpoints passagers
- 📱 `/api/mobile/drivers/*` - Endpoints chauffeurs
- 📱 `/api/mobile/rides/*` - Gestion des courses (mobile)
- 📱 `/api/mobile/location/*` - Localisation GPS
- 📱 `/api/mobile/finance/*` - Revenus et gagnants
- 📱 `/api/mobile/admin/*` - Administration mobile

**Important**: ✅ **AUCUNE adresse de route n'a été modifiée!**

---

## 📊 Structure de Tags Swagger

### Groupes d'Authentication (2 tags)
1. **Authentication - Web/Admin**: Enregistrement, login admin/owner, gestion mot de passe
2. **Authentication - Mobile**: Login mobile optimisé, OTP, récupération

### Groupes de Gestion Utilisateurs (3 tags)
3. **User Management - Core**: CRUD utilisateurs
4. **User Management - Admin Functions**: Vérification, statistiques
5. **User Management - Profile**: Profil personnel, notifications

### Groupes Mobile par Rôle (3 tags)
6. **Mobile - Passenger**: Profil, activités, photos, alertes
7. **Mobile - Driver**: Profil, documents, disponibilité, requêtes
8. **Mobile - Admin**: Dashboard, settings

### Groupes Opérations Métier (3 tags)
9. **Rides - Management (Web/Admin)**: CRUD rides (web)
10. **Rides - Mobile Operations**: Opérations mobiles (create, accept, start, complete)
11. **Deliveries - Management**: CRUD livraisons
12. **Location Services**: GPS et suivi

### Groupes Ressources (3 tags)
13. **Motorcycles - CRUD**: Enregistrement et gestion
14. **Motorcycles - Fleet Management**: Flotte, stats, assignation
15. **Motorcycles - Maintenance**: Maintenance préventive

### Groupes Paiements (5 tags)
16. **Pricing & Estimates**: Calcul de prix dynamique
17. **Payments - Transactions**: Traitement paiements
18. **Payments - Revenue & Earnings**: Revenus par rôle
19. **Payments - Mobile Finance**: Finance sur mobile
20. **Payments - Configuration**: Règles de tarification

### Groupes Communications (4 tags)
21. **Notifications - Core**: Notifications push/in-app
22. **Notifications - Messaging**: Messaging utilisateur-utilisateur
23. **Notifications - SOS & Alerts**: Alertes d'urgence (throttle 5/heure)
24. **Notifications - Ratings & Feedback**: Évaluations et notes

### Groupes Système (2 tags)
25. **History & Audit Trail**: Historique et logs
26. **System - Health & Dashboard**: Santé système, analytics

---

## 🔐 Authentification & Sécurité

### Format Bearer JWT
```
Authorization: Bearer <access_token>
```

### Durée de Vie
- **Access Token**: 1 heure
- **Refresh Token**: 7 jours (auto-rotate)
- **Token Refresh**: `POST /api/auth/token/refresh/`

### Endpoints Publics (AllowAny)
- `POST /api/auth/register/` - Enregistrement
- `POST /api/auth/login/` - Connexion
- `POST /api/auth/forgot-password/` - Récupération mot de passe
- `POST /api/auth/verify-otp/` - OTP
- `POST /api/auth/reset-password/` - Réinitialisation

### Endpoints Privés (IsAuthenticated)
- Tous les autres endpoints

### Endpoints Admin (IsAdminUser)
- `POST /rides/{id}/cancel/` (admin override)
- `POST /payments/{id}/process/`
- `POST /sos/{id}/resolve/`
- Et autres

---

## 📍 Accès à la Documentation

### API Web/Admin
```
🌐 Swagger UI:    http://localhost:8000/api/docs/
📖 ReDoc:         http://localhost:8000/api/redoc/
📄 OpenAPI JSON:  http://localhost:8000/api/schema/
```

### API Mobile
```
🌐 Swagger UI:    http://localhost:8000/api/mobile/docs/
📖 ReDoc:         http://localhost:8000/api/mobile/redoc/
📄 OpenAPI JSON:  http://localhost:8000/api/mobile/schema/
```

---

## 📋 Endpoints Majeurs par Domaine

### Authentication Flow
```
1. POST   /api/auth/register/              → Create user + tokens
2. POST   /api/auth/login/                 → Get access + refresh tokens
3. POST   /api/auth/token/refresh/         → New access token
4. POST   /api/auth/logout/                → Blacklist token
5. POST   /api/auth/forgot-password/       → Send OTP
6. POST   /api/auth/verify-otp/            → Verify OTP
7. POST   /api/auth/reset-password/        → Reset with token
```

### Ride Workflow
```
1. POST   /api/rides/                      → Create request
2. GET    /api/rides/available/            → See pending rides (driver)
3. POST   /api/rides/{id}/accept/          → Accept ride (driver)
4. POST   /api/rides/{id}/start/           → Start ride
5. POST   /api/rides/{id}/complete/        → Complete + create payment
6. POST   /api/rides/{id}/cancel/          → Cancel anytime
7. POST   /api/rides/estimate_price/       → Get price estimate
```

### Pricing & Payment Flow
```
1. GET    /api/payments/pricing-configs/active/          → Get active config
2. POST   /api/payments/pricing/calculate/               → Calculate with params
3. POST   /api/payments/pricing/calculate_auto/          → Auto-detect traffic
4. POST   /api/payments/                                 → Create payment
5. POST   /api/payments/{id}/process/                    → Process payment
6. GET    /api/payments/stats/                           → Payment stats
7. GET    /api/revenues/stats/                           → Revenue stats
```

### Motorcycle Fleet Management
```
1. POST   /api/motorcycles/                              → Register moto
2. POST   /api/motorcycles/{id}/assign_driver/           → Assign driver
3. GET    /api/fleet/stats/                              → Fleet stats
4. GET    /api/fleet/performance/                        → Performance metrics
5. POST   /api/maintenance/                              → Schedule maintenance
6. POST   /api/maintenance/{id}/complete/                → Mark as completed
```

### Notifications & Messaging
```
1. GET    /api/notifications/                            → List notifications
2. POST   /api/notifications/{id}/mark_read/             → Mark read
3. POST   /api/notifications/mark_all_read/              → Mark all read
4. GET    /api/messages/conversations/                   → List conversations
5. GET    /api/messages/conversation_with/?user_id=1    → Get conversation
6. POST   /api/sos/                                      → Trigger SOS alert
7. POST   /api/ratings/                                  → Create rating
```

---

## 🎨 Exemples de Requêtes

### Créer une Course
```json
POST /api/rides/
Authorization: Bearer {token}
Content-Type: application/json

{
  "pickup_address": "Kinshasa Downtown",
  "destination_address": "Gombe",
  "pickup_lat": -4.321,
  "pickup_lng": 15.307,
  "dest_lat": -4.331,
  "dest_lng": 15.317,
  "notes": "Please honk when arriving"
}

Response: 201 Created
{
  "id": 1,
  "status": "PENDING",
  "estimated_price": "5000.00",
  "customer": {...},
  "created_at": "2026-03-28T10:30:00Z"
}
```

### Calculer le Prix
```json
POST /api/payments/pricing/calculate/
Authorization: Bearer {token}

{
  "distance_km": 10.5,
  "duration_min": 25,
  "traffic_condition": "normal",
  "demand_level": "normal"
}

Response: 200 OK
{
  "our_price": "5250.00",
  "duration_min": 25,
  "traffic_condition": "normal",
  "surge_applied": false
}
```

### Estimer le Prix (Auto-Detect)
```json
POST /api/payments/pricing/calculate_auto/
Authorization: Bearer {token}

{
  "distance_km": 10.5,
  "duration_min": 25
}

Response: 200 OK
{
  "our_price": "5250.00",
  "traffic_condition": "normal",
  "surge_applied": false
}
```

### Assigner un Chauffeur à une Moto
```json
POST /api/motorcycles/1/assign_driver/
Authorization: Bearer {token}

{
  "driver_id": 5
}

Response: 200 OK
{
  "message": "Chauffeur assigné avec succès",
  "motorcycle": {...}
}
```

### Déclencher une Alerte SOS
```json
POST /api/sos/
Authorization: Bearer {token}
X-RateLimit-Remaining: 4

{
  "reason": "ACCIDENT",
  "location_lat": -4.321,
  "location_lng": 15.307,
  "description": "Hit by another vehicle"
}

Response: 201 Created
{
  "id": 1,
  "status": "ACTIVE",
  "alert_status": "dispatched",
  "message": "Alerte SOS envoyée. Les administrateurs sont notifiés immédiatement."
}
```

---

## 🔧 Fonctionnalités Avancées

### Listing avec Pagination
```
GET /api/rides/?page=1&page_size=50

Response:
{
  "count": 150,
  "next": "http://.../?page=2",
  "previous": null,
  "results": [...]
}
```

### Filtrage & Recherche
```
GET /api/users/?role=DRIVER&is_active=true
GET /api/rides/?status=PENDING
GET /api/users/?search=john@example.com
```

### Tri
```
GET /api/rides/?ordering=-created_at
GET /api/users/?ordering=email
```

---

## 🚀 Intégration Frontend

### Structure de Réponse Standard

#### Succès
```json
{
  "data": {...},
  "message": "Operation completed successfully"
}
```

#### Erreur
```json
{
  "error": "Error message",
  "details": {...},
  "code": "ERROR_CODE"
}
```

### Gestion des Erreurs
- **400**: Erreur de validation (mauvaise requête)
- **401**: Authentification requise ou invalide
- **403**: Permissions insuffisantes
- **404**: Ressource non trouvée
- **429**: Trop de demandes (throttling)
- **500**: Erreur serveur

---

## 📦 Structure de Fichiers Modifiés

```
backend/
├── main/
│   └── settings.py                    ✅ Configuration Swagger (26 tags)
├── rides/
│   └── views.py                       ✅ RideViewSet + DeliveryViewSet documentés
├── motorcycles/
│   └── views.py                       ✅ MotorcycleViewSet + Fleet + Maintenance documentés
├── payments/
│   └── views.py                       ✅ PricingViewSet + PaymentViewSet + RevenueViewSet documentés
├── notifications/
│   └── views.py                       ✅ Notifications + Messages + SOS + Ratings documentés
└── users/
    └── views.py                       ✅ UserViewSet + Auth views documentés (existant)
```

---

## ✨ Points Clés

✅ **Structure Professionnelle**: Tags organisés par domaine métier
✅ **Aucune Modification d'URL**: Toutes les adresses conservées
✅ **Documentation Complète**: Exemples, descriptions, paramètres
✅ **Pagination Uniforme**: 20 items/page (max 100)
✅ **Sécurité JWT**: Bearer tokens avec expiration
✅ **Throttling**: SOS limité à 5/heure
✅ **Filtrage/Recherche/Tri**: Configuré globalement
✅ **Support Multi-couche**: Web, Mobile, Admin séparé mais cohérent
✅ **Validation Complète**: Tous les ViewSets documentés
✅ **Facile d'intégration**: Frontend peut explorer en Swagger UI

---

## 📞 Support & Prochaines Étapes

### Maintenant Disponible:
- ✅ Swagger UI complet at `/api/docs/`
- ✅ Mobile API documentation at `/api/mobile/docs/`
- ✅ ReDoc alternative at `/api/redoc/`
- ✅ OpenAPI schema JSON at `/api/schema/`

### À Considérer:
- [ ] Ajouter des exemples d'erreur complets pour chaque endpoint
- [ ] Documenter les webhooks (si utilisés)
- [ ] Ajouter des guides d'intégration par framework (React, Vue, Flutter)
- [ ] Créer des collections Postman pour les tests
- [ ] Documenter les cas d'usage workflows complets

---

**Last Updated**: 28 Mars 2026
**API Version**: 1.0.0
**Status**: ✅ Production Ready
