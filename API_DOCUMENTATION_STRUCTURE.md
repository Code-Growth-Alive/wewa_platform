# 📚 WEWA Platform - Structure de Documentation API Swagger

## ✅ État d'Avancement

### Complétée
- ✅ **Configuration Swagger complète** (`settings.py` - SPECTACULAR_SETTINGS)
  - Tags professionnels et organisés par domaine
  - Description générale avec structure des réponses
  - Configuration Swagger UI/ReDoc
  - Schéma sécurité JWT Bearer
  
- ✅ **Rides ViewSet** (`backend/rides/views.py`)
  - Create: Créer une course
  - Accept, Start, Complete: Workflow de course
  - Cancel: Annulation
  - Estimate Price: Estimation de prix
  - Available: Courses disponibles pour chauffeurs
  - Tags: `Rides - Management (Web/Admin)`, `Rides - Mobile Operations`, `Pricing & Estimates`

- ✅ **Motorcycles ViewSet** (`backend/motorcycles/views.py`)
  - MotorcycleViewSet: CRUD complet + Assign/Unassign driver + Available
  - FleetManagementViewSet: Stats + Performance
  - MaintenanceViewSet: Create + Complete + Pending
  - Tags: `Motorcycles - CRUD`, `Motorcycles - Fleet Management`, `Motorcycles - Maintenance`

### En Cours
- 🔄 **Payments ViewSet** (`backend/payments/views.py`)
  - À documenter: PricingConfigViewSet, PricingViewSet, PriceEstimateViewSet, PaymentViewSet, RevenueViewSet
  - Tags: `Pricing & Estimates`, `Payments - Transactions`, `Payments - Revenue & Earnings`, `Payments - Configuration`

### À Faire
- ❌ **Notifications ViewSet** (`backend/notifications/views.py`)
  - NotificationViewSet
  - MessageViewSet
  - SOSViewSet
  - RatingViewSet
  - Tags: `Notifications - Core`, `Notifications - Messaging`, `Notifications - SOS & Alerts`, `Notifications - Ratings & Feedback`

- ❌ **Mobile Views** (`backend/users/mobile_views.py`, `backend/rides/mobile_views.py`, etc.)
  - MobileRegisterView
  - MobileLoginView
  - PassengerProfileView, PassengerActivitiesView, etc.
  - MobileRideCreateView, MobileRideDetailView, etc.
  - MobileDriverMeView, MobileDriverRequestsView, etc.
  - Tags: `Authentication - Mobile`, `Mobile - Passenger (Customer)`, `Mobile - Driver`, `Mobile - Admin`

- ❌ **Admin Functions**
  - UserViewSet actions (statistics)
  - Admin specific endpoints
  - Tags: `User Management - Core`, `User Management - Admin Functions`, `User Management - Profile`

## 🎯 Structure des Tags Swagger

### 1. Authentication
- `Authentication - Web/Admin`: Enregistrement, connexion (admin/owner), gestion mot de passe
- `Authentication - Mobile`: Connexion mobile optimisée, OTP, récupération mot de passe

### 2. User Management
- `User Management - Core`: CRUD utilisateurs
- `User Management - Admin Functions`: Vérification admins, statistiques
- `User Management - Profile`: Profil personnel, notifications, paramètres

### 3. Mobile - Rôles Spécifiques
- `Mobile - Passenger (Customer)`: Profil passager, activités, photo, alertes
- `Mobile - Driver`: Profil chauffeur, documents, disponibilité, requêtes
- `Mobile - Admin`: Dashboard admin mobile

### 4. Opérations Métier
- `Rides - Management (Web/Admin)`: CRUD rides (admin/web)
- `Rides - Mobile Operations`: Opérations mobiles (créer, accepter, démarrer, terminer)
- `Deliveries - Management`: Gestion des livraisons
- `Location Services`: Localisation GPS et suivi

### 5. Ressources
- `Motorcycles - CRUD`: Enregistrement et gestion de motos
- `Motorcycles - Fleet Management`: Flotte complète, stats, assignation
- `Motorcycles - Maintenance`: Maintenance préventive

### 6. Paiements & Tarification
- `Pricing & Estimates`: Calcul de prix dynamique
- `Payments - Transactions`: Traitement des paiements
- `Payments - Revenue & Earnings`: Revenus et gagnants
- `Payments - Mobile Finance`: Finance sur mobile
- `Payments - Configuration`: Règles de tarification

### 7. Communications
- `Notifications - Core`: Notifications push/in-app
- `Notifications - Messaging`: Messaging utilisateur-utilisateur
- `Notifications - SOS & Alerts`: Alertes d'urgence
- `Notifications - Ratings & Feedback`: Évaluations

### 8. Système
- `History & Audit Trail`: Historique et audit logs
- `System - Health & Dashboard`: Santé système, analytics

## 🔐 Sécurité

Tous les endpoints (sauf Registration/Login):
- **Authentification**: Bearer JWT Token
- **Format**: `Authorization: Bearer <access_token>`
- **Token Lifetime**: 1 heure (access), 7 jours (refresh)

## 📋 Endpoints - Feuille de Route

### Phase 1: Core Features ✅
- [x] Users / Authentication
- [x] Rides Management
- [x] Motorcycles Management

### Phase 2: Extended Features 🔄
- [ ] Payments & Pricing
- [ ] Notifications
- [ ] Mobile-specific views

### Phase 3: Analytics & Advanced ❌
- [ ] History & Audit
- [ ] Advanced Statistics
- [ ] Admin Controls

## 📍 Adresses - Sans Modification

**Important**: Toutes les adresses de routes originales sont conservées sans modification:
- `/api/users/` → User CRUD
- `/api/rides/` → Ride CRUD
- `/api/motorcycles/` → Motorcycle CRUD
- `/api/payments/` → Payment CRUD
- `/api/notifications/` → Notification CRUD
- `/api/mobile/*` → Mobile-specific endpoints
- `/api/auth/*` → Authentication

## 🚀 Accès à la Documentation

### Web/Admin API
- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`
- **Schema JSON**: `http://localhost:8000/api/schema/`

### Mobile API
- **Swagger UI**: `http://localhost:8000/api/mobile/docs/`
- **ReDoc**: `http://localhost:8000/api/mobile/redoc/`
- **Schema JSON**: `http://localhost:8000/api/mobile/schema/`

## ✨ Prochaines Étapes

1. **Documenter Payments ViewSet** avec tous les calculs de prix
2. **Documenter Notifications ViewSet** avec les messages et alertes
3. **Documenter les vues mobiles** avec exemples de requêtes/réponses
4. **Valider** toute la documentation dans Swagger UI
5. **Ajouter des exemples** pour chaque endpoint
6. **Tests d'intégration** - vérifier que chaque couche (mobile, web, admin) fonctionne

## 📝 Notes de Qualité

- Pagination: 20 items par page (max 100)
- Filtrage: Django-filter backend activé
- Recherche: Search fields configurés
- Tri: Ordering fields configurés
- Réponses: Structure cohérente avec `data` et `message`
- Erreurs: Format cohérent avec `error` et `details`
