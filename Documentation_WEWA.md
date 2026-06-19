# Documentation technique - WEWA Frontend

Dernière mise à jour documentaire : 11 juin 2026.

## 1. Vue d'ensemble

WEWA Frontend est une application web construite avec Next.js App Router. Elle sert trois périmètres principaux :

- un site public de présentation de WEWA GO ;
- un espace d'authentification pour les comptes administrateur et propriétaire ;
- deux back-offices protégés : administration globale et espace propriétaire de flotte.

Le projet consomme une API REST externe via Axios. L'URL de base de l'API est fournie par `NEXT_PUBLIC_API_URL`. Les données métier manipulées concernent les utilisateurs, chauffeurs, courses, livraisons, paiements, motos, configurations tarifaires, notifications, messages, analytics et alertes SOS.

## 2. Stack technique

- Framework : Next.js 16 avec App Router.
- Langage : TypeScript.
- UI : React 19, Tailwind CSS, composants Radix UI et composants locaux dans `components/ui`.
- Icônes : `lucide-react`.
- HTTP : `axios`.
- Auth côté navigateur : `localStorage`, cookies via `js-cookie`, middleware Next.js.
- Emails : `nodemailer`.
- Graphiques : `recharts` et composants graphiques maison.
- PDF : `jspdf` et `jspdf-autotable`.
- Analytics : `@vercel/analytics`.

## 3. Scripts disponibles

Les scripts sont définis dans `package.json`.

```bash
npm run dev
npm run build
npm run start
npm run lint
```

Notes :

- `npm run dev` lance le serveur de développement Next.js.
- `npm run build` lance `next build`.
- `npm run lint` appelle `eslint .`.
- Au moment de l'inspection, le projet contient un `package-lock.json` et un `pnpm-lock.yaml`. Il faut choisir un gestionnaire de paquets principal pour éviter les divergences. Nous, nous avons utiliser `npm` pour garder le package 

## 4. Structure des dossiers

```text
actions/                 Fonctions d'accès à l'API REST et actions métier
app/                     Routes Next.js App Router
components/admin/        Composants de l'interface administrateur
components/landing/      Sections du site public
components/owner/        Composants de l'espace propriétaire
components/ui/           Bibliothèque UI locale basée sur Radix/shadcn
hooks/                   Hooks React transverses
lib/                     Clients, helpers, emails, PDF, utilitaires
public/                  Assets statiques
styles/                  Styles globaux historiques
types/                   Types TypeScript métier
middleware.ts            Protection middleware des routes admin/owner
next.config.mjs          Configuration Next.js
tsconfig.json            Configuration TypeScript
```

Le dossier `.next/` est généré par Next.js et ne doit pas être documenté comme source applicative.

## 5. Routage applicatif

### 5.1 Routes publiques

- `/` : landing page composée de `Header`, `HeroSection`, `FeaturesSection`, `HowItWorks`, `DriverSection`, `StatsSection`, `FAQSection`, `CTASection` et `Footer`.
- `/about` : page d'information.

### 5.2 Authentification

- `/auth/login` : connexion des utilisateurs.
- `/auth/forgot-password` : demande de réinitialisation par email.
- `/auth/verify-otp` : saisie du `reset_token` reçu par email. Le nom de route garde l'ancien vocabulaire OTP.
- `/auth/reset-password` : saisie du nouveau mot de passe et confirmation.

Le layout `app/auth/layout.tsx` enveloppe les pages d'authentification.

### 5.3 Administration

Le segment `/admin` est protégé par `app/admin/layout.tsx`, qui utilise `ProtectedRoute` avec le rôle `ADMIN`.

- `/admin` : redirection ou point d'entrée admin.
- `/admin/dashboard` : indicateurs globaux, courses récentes et carte des chauffeurs actifs.
- `/admin/analytics` : statistiques par période, revenus, courses, zones populaires, top chauffeurs.
- `/admin/deliveries` : gestion des livraisons.
- `/admin/notifications` : notifications.
- `/admin/payments` : paiements, statistiques, détails, traitement et export PDF.
- `/admin/rides` : gestion des courses.
- `/admin/settings` : paramètres.
- `/admin/support` : support et alertes/tickets.
- `/admin/users` : gestion des utilisateurs et activation/désactivation.

### 5.4 Propriétaire

Le segment `/owner` est protégé par `app/owner/layout.tsx`, qui utilise `ProtectedRoute` avec le rôle `OWNER`.

- `/owner` : redirection ou point d'entrée owner.
- `/owner/dashboard` : synthèse de flotte, chauffeurs, courses et revenus.
- `/owner/drivers` : gestion des chauffeurs liés au propriétaire.
- `/owner/motorcycles` : gestion CRUD des motos du propriétaire.
- `/owner/rides` : courses liées à l'espace propriétaire.

## 6. Authentification et autorisation

### 6.1 Connexion

La connexion est gérée dans `actions/auth.ts` par `connexion(data)`.

Flux :

1. POST `/api/auth/login/`.
2. Stockage de `tokens.access`, `tokens.refresh` et `user` dans `localStorage`.
3. Création du cookie `accessToken`.
4. Redirection selon le rôle :
   - `ADMIN` vers `/admin/dashboard` ;
   - `OWNER` vers `/owner/dashboard` ;
   - autres rôles refusés côté interface.

### 6.2 Protection des routes

Deux niveaux coexistent :

- `middleware.ts` vérifie la présence du cookie `accessToken` pour les routes `/admin/*` et `/owner/*`.
- `components/ProtectedRoute.tsx` vérifie côté client la présence du token, appelle `/api/profile/`, contrôle le rôle autorisé, tente un refresh token, puis redirige vers `/auth/login` si nécessaire.

### 6.3 Client API Axios

`lib/axios.ts` crée une instance Axios :

- `baseURL: process.env.NEXT_PUBLIC_API_URL` ;
- `withCredentials: true` ;
- header JSON par défaut ;
- intercepteur request qui ajoute `Authorization: Bearer <accessToken>` depuis `localStorage` ;
- intercepteur response qui tente de rafraîchir le token lors d'un `401`.

Attention : le refresh token utilise deux endpoints différents selon les fichiers :

- `lib/axios.ts` appelle `/api/auth/refresh/` ;
- `ProtectedRoute.tsx` et `hooks/useAuth.ts` appellent `/api/auth/token/refresh/`.

Cette divergence doit être clarifiée avec le backend.

### 6.4 Helpers auth

`lib/auth.ts` expose :

- `getAuthHeaders()` : retourne le header `Authorization`.
- `getAuthUser()` : lit `user` depuis `localStorage`.
- `getUserRole()` : retourne le rôle utilisateur.
- `logout()` : nettoie `localStorage`, cookies et redirige vers login.
- `isAuthenticated()` : actuellement compare `accessToken === "true"`, ce qui ne correspond pas à un JWT. Ce comportement est identifié comme un bug dans `dev.md`.

## 7. Flux de mot de passe oublié

Le flux actuel utilise un `reset_token`.

1. `/auth/forgot-password` envoie l'email à `/api/auth/forgot-password/`.
2. La réponse attendue contient `user_id`, `expires_in`, `reset_token` et `token_expires_in`.
3. `actions/auth.ts` envoie le `reset_token` par email via `sendPasswordResetTokenEmail`.
4. La page `/auth/verify-otp` affiche un champ unique pour saisir le token.
5. Le token saisi est stocké en session dans `sessionStorage.resetToken`.
6. `/auth/reset-password` poste vers `/api/auth/reset-password/` avec :

```json
{
  "user_id": 23,
  "reset_token": "...",
  "new_password": "...",
  "confirm_password": "..."
}
```

7. Après succès, un email de confirmation est envoyé via `sendPasswordChangedEmail`, puis l'utilisateur est redirigé vers `/auth/login`.

## 8. Actions API

Les fonctions d'accès API sont centralisées dans `actions/`.

### 8.1 Authentification et profil

Fichier : `actions/auth.ts`

- `connexion` : POST `/api/auth/login/`.
- `register` : POST `/api/auth/register/`.
- `updateProfile` : PATCH `/api/auth/profile/`.
- `forgotPassword` : POST `/api/auth/forgot-password/`.
- `resetPassword` : POST `/api/auth/reset-password/`.
- `verifyToken` : GET `/api/auth/profile/`.
- `logout` : POST `/api/auth/logout/`.

Fichier : `actions/profile.ts`

- `getMyProfile` : GET `/api/profile/`.
- `updateMyProfile` : PATCH `/api/profile/`.

Fichier : `actions/security.ts`

- `changePassword` : POST `/api/auth/change-password/`.

### 8.2 Dashboard et analytics

- `actions/dashboard.ts` : `getDashboard` appelle GET `/api/dashboard/`.
- `actions/analytic.ts` : `getAnalytics` appelle GET `/api/analytics/` avec paramètres de période.

### 8.3 Utilisateurs et chauffeurs

Fichier : `actions/users.ts`

- `getAllUsers` : GET `/api/users/`.
- `getProfile` : GET `/api/profile/`.
- `verifyUser` : POST `/api/admin/verify-account/`.
- `getDriversFromUsers` : filtre les utilisateurs au rôle `DRIVER`.
- `createUser` : POST `/api/auth/register/` avec mot de passe par défaut, puis email de bienvenue.

Fichier : `actions/driver.ts`

- `createDriver` : POST `/api/auth/register/` avec rôle chauffeur et email de bienvenue.

### 8.4 Motos

Fichier : `actions/owner.ts`

- `getAllMotorcycles` : GET `/api/motorcycles/`.
- `getOwnerMotorcycles` : filtre les motos selon l'email du propriétaire connecté.
- `getSingleMotorcycle` : GET `/api/motorcycles/{id}/`.
- `createMotorcycle` : POST `/api/motorcycles/`.
- `updateMotorcycle` : PATCH `/api/motorcycles/{id}/`.
- `deleteMotorcycle` : DELETE `/api/motorcycles/{id}/`.

### 8.5 Courses

Fichier : `actions/ride.ts`

- `getAllRides` : GET `/api/rides/`.
- `getSingleRide` : GET `/api/rides/{rideId}/`.
- `getUserRides` : filtre les courses selon l'utilisateur connecté.
- `createRide` : POST `/api/rides/`.
- `updateRide` : PATCH `/api/rides/{rideId}/`.
- `deleteRide` : DELETE `/api/rides/{rideId}/`.

### 8.6 Livraisons

Fichier : `actions/deliveries.ts`

- `getDeliveries` : GET `/api/deliveries/`.
- `getDeliveryById` : GET `/api/deliveries/{id}/`.
- `createDelivery` : POST `/api/deliveries/`.

### 8.7 Paiements

Fichier : `actions/payments.ts`

- `getPayments` : GET `/api/payments/`.
- `getPaymentById` : GET `/api/payments/{id}/`.
- `createPayment` : POST `/api/payments/`.
- `getPaymentStats` : GET `/api/payments/stats/`.
- `processPayment` : POST `/api/payments/{id}/process_payment/`.

### 8.8 Pricing

Fichier : `actions/pricing.ts`

- `getPricingConfigs` : GET `/api/pricing-configs/`.
- `getPricingConfigById` : GET `/api/pricing-configs/{id}/`.
- `getActivePricingConfig` : GET `/api/pricing-configs/active/`.
- `createPricingConfig` : POST `/api/pricing-configs/`.
- `updatePricingConfig` : PATCH `/api/pricing-configs/{id}/`.
- `deletePricingConfig` : DELETE `/api/pricing-configs/{id}/`.

### 8.9 Notifications, messages et SOS

Fichier : `actions/notification.ts`

- `getNotifications` : GET `/api/notifications/`.
- `getNotification` : GET `/api/notifications/{id}/`.
- `getUnreadNotifications` : GET `/api/notifications/unread/`.
- `getNotificationStats` : GET `/api/notifications/stats/`.
- `markAllRead` : POST `/api/notifications/mark_all_read/`.
- `markRead` : POST `/api/notifications/{id}/mark_read/`.

Fichier : `actions/message.ts`

- `getMessages` : GET `/api/messages/`.
- `getMessageById` : GET `/api/messages/{id}/`.
- `markMessageAsRead` : POST `/api/messages/`.

Fichier : `actions/sos.ts`

- `getSOSList` : GET `/api/sos/`.
- `getSOSById` : GET `/api/sos/{id}/`.
- `resolveSOS` : POST `/api/sos/{id}/resolve/`.
- `updateSOS` : PATCH `/api/sos/{id}/`.

## 9. Modèles de données

Les types métier principaux sont dans `types/type.ts`.

### 9.1 Énumérations principales

- `RoleEnum` : `CUSTOMER`, `DRIVER`, `OWNER`, `ADMIN`.
- `RideStatus` : `PENDING`, `ACCEPTED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`.
- `DeliveryStatus` : `PENDING`, `ACCEPTED`, `PICKED_UP`, `IN_TRANSIT`, `DELIVERED`, `CANCELLED`.
- `PaymentMethod` : `CASH`, `MOBILE_MONEY`, `CARD`.
- `PaymentStatus` : `PENDING`, `COMPLETED`, `FAILED`, `REFUNDED`.

### 9.2 Entités principales

- `User` : utilisateur avec email, téléphone, rôle et statut de vérification.
- `Auth` : réponse de connexion avec utilisateur, access token et refresh token.
- `Motorcycle` : moto, propriétaire, chauffeur assigné, plaque, marque, couleur et statut.
- `Ride` : course avec client, chauffeur, lieux, prix, distance, statut et timestamps.
- `Delivery` : livraison avec points de retrait/livraison, colis, destinataire et statut.
- `Payment` : paiement lié à une course ou livraison, montant, méthode, statut et transaction.
- `PricingConfig` : configuration tarifaire complète.
- `Message`, `NotificationItem`, `SOSItem` : support, notifications et alertes.
- `OwnerProfileResponse` : profil enrichi propriétaire avec statistiques de flotte.
- `AnalyticsResponse` : synthèse, graphiques et classements analytics.

Les réponses paginées utilisent `PaginatedResponse<T>` avec `count`, `next`, `previous` et `results`.

## 10. Interface utilisateur

### 10.1 Design system local

Le projet utilise une collection de composants dans `components/ui`, typique d'une base shadcn/Radix :

- `button`, `input`, `label`, `card`, `dialog`, `sheet`, `table`, `select`, `tabs`, `badge`, `alert`, `toast`, etc.
- Les composants métier importent ces primitives pour conserver une cohérence visuelle.

Les styles globaux sont dans `app/globals.css` et `styles/globals.css`. Les polices sont configurées dans `app/layout.tsx` avec `Inter` et `Montserrat`.

### 10.2 Landing page

Les composants de `components/landing` construisent la page publique :

- `Header` : navigation publique.
- `HeroSection` : proposition de valeur.
- `FeaturesSection` : fonctionnalités.
- `HowItWorks` : étapes d'utilisation.
- `DriverSection` : section chauffeurs avec CTA de téléchargement.
- `StatsSection` : statistiques dynamiques basées sur courses/utilisateurs.
- `FAQSection` : questions fréquentes.
- `CTASection` : CTA principal.
- `DownloadAppDialog` : modal partagé de téléchargement Google Play / App Store.
- `Footer` : pied de page.

### 10.3 Administration

Les composants `components/admin` fournissent :

- navigation : `AdminSidebar`, `AdminHeader` ;
- cartes KPI : `StatsCard` ;
- visualisations : `RevenueChart`, `RidesChart`, `ActiveDriversMap`, `RecentRides` ;
- gestion utilisateurs/chauffeurs : `UsersTable`, `DriversManagement`, dialogs CRUD ;
- courses/livraisons : `RidesManagement`, `ViewRideDialog`, `ViewDeliveryDialog` ;
- paiements : `PaymentDetailsModal`, `ProcessPaymentModal` ;
- pricing : `PricingFormModal`, `PricingPreviewModal`, `ActivatePricingModal` ;
- support : `TicketDialog` et intégration SOS/messages.

### 10.4 Propriétaire

Les composants `components/owner` fournissent :

- navigation : `OwnerSidebar`, `OwnerHeader` ;
- dashboard : `OwnerStatsCard`, `OwnerMotorcyclesOverview`, `OwnerRecentRides` ;
- motos : dialogs d'ajout, édition, suppression, assignation et visualisation ;
- chauffeurs owner : dialogs d'ajout, édition, suppression et visualisation ;
- courses owner : `ViewRideDialog`.

## 11. Emails

Les emails sont envoyés côté serveur via `lib/email-actions.ts`, qui utilise `lib/nodemailer.ts`.

Fonctions disponibles :

- `sendPasswordResetTokenEmail` : envoie le token de réinitialisation.
- `sendPasswordChangedEmail` : confirme une modification de mot de passe.
- `sendUserWelcomeEmail` : email de bienvenue utilisateur avec mot de passe par défaut.
- `sendDriverWelcomeEmail` : email de bienvenue chauffeur.

Les templates HTML sont dans `lib/email-templates.ts`.

Le transport SMTP utilise :

- `EMAIL_HOST`
- `EMAIL`
- `EMAIL_PASSWORD`

Ne jamais documenter ni commiter les valeurs réelles des secrets.

## 12. PDF et exports

`lib/pdf/export-payments-pdf.ts` génère un export PDF de la liste des paiements affichés dans `/admin/payments`.

Technologies utilisées :

- `jspdf`
- `jspdf-autotable`

Le bouton `Exporter` de la page paiements appelle `exportPaymentsToPDF(filteredPayments)`.

## 13. Variables d'environnement

Variables détectées dans le projet :

```text
NEXT_PUBLIC_API_URL
EMAIL_HOST
EMAIL
EMAIL_PASSWORD
DEFAULT_PASSWD
NEXT_PUBLIC_DEFAULT_PASSWD
```

Recommandations :

- créer un fichier `.env.example` sans secrets ;
- ne jamais exposer les valeurs réelles dans la documentation ;
- faire pivoter les credentials si un fichier `.env` a été partagé ou versionné ;
- éviter d'exposer un mot de passe par défaut via une variable `NEXT_PUBLIC_*` si ce mot de passe ne doit pas être public.

Exemple de `.env.example` :

```env
NEXT_PUBLIC_API_URL=
EMAIL_HOST=
EMAIL=
EMAIL_PASSWORD=
DEFAULT_PASSWD=
NEXT_PUBLIC_DEFAULT_PASSWD=
```

## 14. Configuration Next.js et TypeScript

`next.config.mjs` :

- `typescript.ignoreBuildErrors: true` est activé ;
- `images.unoptimized: true` est activé.

`tsconfig.json` :

- `strict: true` ;
- alias `@/*` vers la racine du projet ;
- `moduleResolution: "bundler"` ;
- `jsx: "react-jsx"` ;
- `allowJs: true`.

Point d'attention : `ignoreBuildErrors: true` masque les erreurs TypeScript au build. Il faut le retirer avant un déploiement de production fiable.

## 15. Middleware et sécurité

`middleware.ts` protège les routes :

- `/admin/:path*`
- `/owner/:path*`

Le middleware vérifie uniquement la présence du cookie `accessToken`. La validation du rôle se fait côté client via `ProtectedRoute`.

Points à renforcer :

- vérifier réellement la validité et l'expiration du JWT ;
- éviter de dépendre seulement de `localStorage` pour les décisions de sécurité ;
- harmoniser les endpoints de refresh token ;
- ajouter une protection CSRF si l'API utilise des cookies ;
- ajouter du rate limiting côté backend sur login, reset password et emails ;
- retirer les secrets du dépôt et mettre en place une rotation des identifiants compromis.

## 16. Guide de contribution technique

### 16.1 Ajouter une nouvelle page

1. Créer un dossier dans `app/`.
2. Ajouter `page.tsx`.
3. Si la page est protégée, la placer sous `admin` ou `owner` pour bénéficier du layout protégé.
4. Ajouter une entrée dans la sidebar correspondante si nécessaire.
5. Créer ou réutiliser les actions API dans `actions/`.

### 16.2 Ajouter un appel API

1. Ajouter une fonction dans le fichier `actions/` du domaine concerné.
2. Utiliser l'instance `api` de `lib/axios.ts`.
3. Typer la réponse avec les interfaces de `types/type.ts` ou créer un type dédié.
4. Renvoyer `res.data`.
5. Transformer les erreurs Axios en messages exploitables par l'UI.

### 16.3 Ajouter un composant métier

1. Placer le composant dans `components/admin`, `components/owner` ou `components/landing`.
2. Utiliser les primitives de `components/ui`.
3. Garder les états de chargement, erreur et vide dans le composant ou dans la page qui l'utilise.
4. Éviter les données mockées si une action API existe déjà.

### 16.4 Ajouter un modèle

1. Ajouter l'interface dans `types/type.ts` ou dans un fichier dédié si le domaine grossit.
2. Réutiliser `PaginatedResponse<T>` si l'API renvoie une pagination.
3. Vérifier les champs réellement renvoyés par le backend.

## 17. Déploiement

Le projet est compatible avec un déploiement Next.js classique.

Avant production :

1. Créer les variables d'environnement dans la plateforme d'hébergement.
2. Ne pas déployer avec des secrets locaux committés.
3. Choisir `npm` ou `pnpm` et supprimer le lockfile non utilisé.
4. Retirer `typescript.ignoreBuildErrors`.
5. Corriger les erreurs TypeScript.
6. Exécuter `npm run build`.
7. Tester les flux login, reset password, admin dashboard, owner dashboard et export PDF.

## 18. Résumé des responsabilités par dossier

| Dossier/Fichier | Responsabilité |
| --- | --- |
| `app/` | Routage, layouts et pages Next.js |
| `actions/` | Couche d'accès API et actions métier |
| `components/ui/` | Primitives UI réutilisables |
| `components/landing/` | Site public |
| `components/admin/` | Back-office administrateur |
| `components/owner/` | Back-office propriétaire |
| `hooks/` | Hooks React transverses |
| `lib/axios.ts` | Client HTTP et refresh token |
| `lib/auth.ts` | Helpers auth côté client |
| `lib/email-*` | Envoi et templates emails |
| `lib/pdf/` | Exports PDF |
| `types/` | Types métier TypeScript |
| `middleware.ts` | Protection initiale des routes privées |

## 19. Checklist de reprise projet

- Installer les dépendances avec le gestionnaire choisi.
- Créer `.env` à partir d'un `.env.example`.
- Vérifier que `NEXT_PUBLIC_API_URL` pointe vers l'API correcte.
- Tester la connexion admin et owner.
- Vérifier le reset password avec `reset_token`.
- Vérifier les dashboards admin/owner.
- Vérifier les CRUD utilisateurs, chauffeurs et motos.
- Vérifier les paiements et l'export PDF.
- Retirer `ignoreBuildErrors`.


# WEWA Platform - Backend Complete Documentation

**Project:** wewa_platform  
**Last Updated:** 2024-05-29  
**Status:** Production Ready

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Installation & Setup](#installation--setup)
3. [Architecture](#architecture)
4. [Database Models](#database-models)
5. [API Endpoints](#api-endpoints)
6. [Authentication & OTP](#authentication--otp)
7. [Payment Integration (FlexPay)](#payment-integration-flexpay)
8. [Task Queue (Django-Q)](#task-queue-django-q)
9. [Celery Operations](#celery-operations)
10. [Environment Variables](#environment-variables)
11. [cPanel Deployment](#cpanel-deployment)
12. [Testing](#testing)
13. [Troubleshooting](#troubleshooting)

---

## Project Overview

### What is WEWA?

WEWA is a ride-hailing and package delivery platform with three main user roles:
- **Customers**: Request rides and deliveries
- **Drivers**: Provide ride and delivery services
- **Owners**: Manage motorcycles and affiliated drivers
- **Admins**: Monitor system, manage content, generate reports

### Core Features

- ✅ Phone-based authentication with OTP verification
- ✅ Driver-Owner affiliation management
- ✅ Real-time ride and delivery tracking
- ✅ FlexPay payment gateway integration (Mobile Money & Card)
- ✅ Asynchronous task processing (Django-Q)
- ✅ Push notifications
- ✅ Revenue reporting and analytics
- ✅ Data archiving and export (CSV/PDF)

---

## Installation & Setup

### Prerequisites

- Python 3.8+
- Redis 4.0+
- SQLite (development) or PostgreSQL (production)
- pip or conda

### 1. Clone and Setup Environment

```bash
git clone <repository-url>
cd wewa_platform
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Create .env File

```bash
cp .env.example .env
```

Edit `.env` with your configuration (see [Environment Variables](#environment-variables))

### 4. Database Setup

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
python manage.py runserver
```

Access at `http://localhost:8000`

---

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────┐
│         Client Applications                 │
│  (Mobile App, Web Console, Admin Dashboard) │
└─────────────┬───────────────────────────────┘
              │ HTTPS/REST API
              ▼
┌─────────────────────────────────────────────┐
│      Django REST API (main/urls.py)         │
├─────────────────────────────────────────────┤
│  • Authentication (JWT + OTP)               │
│  • Ride Management                          │
│  • Payment Processing                       │
│  • Notifications                            │
│  • User Management                          │
└─────────────┬───────────────────────────────┘
              │
    ┌─────────┴──────────┐
    ▼                    ▼
┌──────────────┐   ┌─────────────────────┐
│  SQLite/PG   │   │  Django-Q + Redis   │
│  (Database)  │   │  (Task Queue)       │
└──────────────┘   └─────────────────────┘
                         │
                         ▼
                   ┌──────────────────┐
                   │ Background Tasks │
                   │  (async_task)    │
                   └──────────────────┘
```

### URL Structure

- **Admin**: `http://localhost:8000/admin/`
- **API Schema**: `http://localhost:8000/api/schema/`
- **Mobile API**: `/api/mobile/`
- **Web API**: `/api/`

---

## Database Models

### User Model

```python
class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('CUSTOMER', 'Client'),
        ('DRIVER', 'Chauffeur'),
        ('OWNER', 'Propriétaire'),
        ('ADMIN', 'Administrateur'),
    ]
    
    username = CharField(unique=True)
    email = EmailField(unique=True)
    phone = CharField(unique=True)  # Phone number in format: +243... or 0...
    role = CharField(choices=ROLE_CHOICES)
    is_verified = BooleanField(default=False)
    created_at = DateTimeField(auto_now_add=True)
```

### Customer Model

```python
class Customer(models.Model):
    user = OneToOneField(User, on_delete=CASCADE)
    national_id = CharField(unique=True)
    photo = ImageField(upload_to='customers/photos/')
    rating = DecimalField(default=0.00)
    total_rides = IntegerField(default=0)
```

### Driver Model

```python
class Driver(models.Model):
    user = OneToOneField(User, on_delete=CASCADE)
    national_id = CharField(unique=True)
    license_number = CharField()
    is_available = BooleanField(default=False)
    current_location = PointField()  # GeometryField
    rating = DecimalField(default=0.00)
```

### Motorcycle Model

```python
class Motorcycle(models.Model):
    owner = ForeignKey(User, on_delete=CASCADE)
    license_plate = CharField(unique=True)
    color = CharField()
    brand = CharField()
    is_active = BooleanField(default=True)
    mileage = IntegerField(default=0)
```

### Affiliation Model

```python
class OwnerDriverAffiliation(models.Model):
    owner = ForeignKey(User, on_delete=CASCADE)
    driver = ForeignKey(User, on_delete=CASCADE)
    motorcycle = ForeignKey(Motorcycle, on_delete=SET_NULL, null=True)
    accepted = BooleanField(default=False)
    created_at = DateTimeField(auto_now_add=True)
```

### Ride Model

```python
class Ride(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('ACCEPTED', 'Acceptée'),
        ('IN_PROGRESS', 'En cours'),
        ('COMPLETED', 'Complétée'),
        ('CANCELLED', 'Annulée'),
    ]
    
    customer = ForeignKey(Customer, on_delete=CASCADE)
    driver = ForeignKey(Driver, on_delete=SET_NULL, null=True)
    pickup_location = PointField()
    dropoff_location = PointField()
    status = CharField(choices=STATUS_CHOICES)
    distance = FloatField()
    fare = DecimalField()
    created_at = DateTimeField(auto_now_add=True)
```

### Payment Model

```python
class Payment(models.Model):
    METHOD_CHOICES = [
        ('CASH', 'Espèces'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('CARD', 'Carte'),
    ]
    
    ride = ForeignKey(Ride, on_delete=CASCADE)
    amount = DecimalField()
    method = CharField(choices=METHOD_CHOICES)
    status = CharField()
    flexpay_order_id = CharField(null=True, blank=True)
    created_at = DateTimeField(auto_now_add=True)
```

---

## API Endpoints

### Authentication

#### 1. Login with OTP

```
POST /api/mobile/auth/login
Content-Type: application/json

{
    "phone": "243901234567",
    "password": "your_password"
}

Response 200:
{
    "otp_sent": true,
    "message": "OTP sent to your phone",
    "debug_otp": "123456"  // Only when DEBUG=True
}
```

#### 2. Verify OTP

```
POST /api/mobile/auth/verify-otp
Content-Type: application/json

{
    "phone": "243901234567",
    "otp": "123456"
}

Response 200:
{
    "refresh": "eyJ0...",
    "access": "eyJ0...",
    "user": {
        "id": 1,
        "phone": "243901234567",
        "role": "DRIVER"
    }
}
```

#### 3. Password Reset

```
POST /api/mobile/auth/forgot-password
{
    "phone": "243901234567"
}

Response:
{
    "reset_token": "signed_token_...",
    "expires_in": 900  // 15 minutes
}

POST /api/mobile/auth/reset-password
{
    "reset_token": "signed_token_...",
    "new_password": "new_pass123"
}
```

### Driver Management

#### 1. Search Owner by Phone

```
GET /api/drivers/owners/search?phone=243901234567
Authorization: Bearer <token>

Response 200:
{
    "results": [
        {
            "id": 1,
            "name": "John Doe",
            "phone": "243901234567",
            "motorcycles_count": 3
        }
    ]
}
```

#### 2. Request Affiliation

```
POST /api/drivers/affiliations
Authorization: Bearer <token>
Content-Type: application/json

{
    "owner_id": 1
}

Response 201:
{
    "id": 5,
    "driver_id": 2,
    "owner_id": 1,
    "accepted": false,
    "created_at": "2024-05-29T10:00:00Z"
}
```

#### 3. Respond to Affiliation

```
PATCH /api/drivers/affiliations/5/respond
Authorization: Bearer <token>
Content-Type: application/json

{
    "accepted": true  // or false
}

Response 200:
{
    "id": 5,
    "accepted": true,
    "message": "Affiliation accepted"
}
```

#### 4. Assign Motorcycle

```
PATCH /api/drivers/affiliations/5/assign-motorcycle
Authorization: Bearer <token>
Content-Type: application/json

{
    "motorcycle_id": 12
}

Response 200:
{
    "id": 5,
    "motorcycle_id": 12,
    "message": "Motorcycle assigned successfully"
}
```

### Ride Management

#### 1. Create Ride

```
POST /api/mobile/rides/create
Authorization: Bearer <token>
Content-Type: application/json

{
    "pickup_latitude": -4.3215,
    "pickup_longitude": 15.3136,
    "dropoff_latitude": -4.3400,
    "dropoff_longitude": 15.3300,
    "ride_type": "MOTO"  // MOTO or DELIVERY
}

Response 201:
{
    "id": 15,
    "status": "PENDING",
    "fare": 5000.00,
    "distance": 2.5
}
```

#### 2. Get Nearby Drivers

```
GET /api/mobile/rides/nearby-drivers?latitude=-4.3215&longitude=15.3136&radius=500
Authorization: Bearer <token>

Response 200:
{
    "results": [
        {
            "id": 1,
            "driver_name": "Jean",
            "distance": 250,  // in meters
            "rating": 4.5
        }
    ]
}
```

#### 3. Accept Ride (Driver)

```
PATCH /api/mobile/rides/15/accept
Authorization: Bearer <token>

Response 200:
{
    "id": 15,
    "status": "ACCEPTED",
    "driver": "Jean"
}
```

#### 4. Complete Ride

```
PATCH /api/mobile/rides/15/complete
Authorization: Bearer <token>

Response 200:
{
    "id": 15,
    "status": "COMPLETED",
    "payment_required": true
}
```

#### 5. Cancel Ride

```
DELETE /api/mobile/rides/15
Authorization: Bearer <token>

Response 204: No Content
```

### Payment

#### 1. Create Payment

Creates a payment record. For MOBILE_MONEY, use `/payments/pay` afterwards to execute.

```
POST /api/mobile/payments/create
Authorization: Bearer <token>
Content-Type: application/json

{
    "ride_id": 15,
    "method": "MOBILE_MONEY"  // CASH or MOBILE_MONEY
}

Response 201:
{
    "message": "Payment created. Use /payments/pay to complete mobile money or driver to confirm cash.",
    "payment": {
        "payment_id": 20,
        "amount": "5000.00",
        "method": "MOBILE_MONEY",
        "status": "PENDING",
        "payment_gateway": "flexpay",
        "flexpay_status": null,
        "flexpay_order_id": null
    }
}
```

#### 2. Pay with FlexPay (Mobile Money)

Executes a FlexPay mobile money payment for a previously created MOBILE_MONEY payment.

```
POST /api/mobile/payments/pay
Authorization: Bearer <token>
Content-Type: application/json

{
    "payment_id": 20,
    "phone_number": "243901234567"
}

Response 200:
{
    "message": "Mobile Money payment completed successfully.",
    "receipt": {
        "payment_id": 20,
        "amount": "5000.00",
        "method": "MOBILE_MONEY",
        "status": "COMPLETED",
        "payment_gateway": "flexpay",
        "flexpay_order_id": "FP202405291200",
        "flexpay_status": "completed",
        "paid_at": "2026-06-18T12:00:00Z"
    }
}
```

#### 3. Verify Payment Status (Admin)

```
POST /api/payments/flexpay/verify_payment/
Authorization: Bearer <token>
Content-Type: application/json

{
    "payment_id": 20
}

Response 200:
{
    "id": 20,
    "status": "COMPLETED",
    "flexpay_status": "completed",
    "amount": 5000.00
}
```

#### 4. Confirm Cash Payment (Driver)

Driver confirms they received cash from the customer.

```
PATCH /api/mobile/payments/20/confirm-cash
Authorization: Bearer <token>

Response 200:
{
    "message": "Cash payment confirmed",
    "receipt": {
        "payment_id": 20,
        "amount": "5000.00",
        "method": "CASH",
        "status": "COMPLETED",
        "payment_gateway": "cash"
    }
}
```

#### 5. Get Available Payment Methods

```
GET /api/mobile/payments/methods
Authorization: Bearer <token>

Response 200:
{
    "payment_methods": [
        {"method": "CASH", "description": "Pay the driver in cash. Driver must confirm receipt."},
        {"method": "MOBILE_MONEY", "description": "Pay via mobile money using FlexPay."}
    ]
}
```

### Ratings & Feedback

#### 1. Rate Driver (Post-Ride)

```
POST /api/ratings/create
Authorization: Bearer <token>
Content-Type: application/json

{
    "ride_id": 15,
    "rating": 5,
    "comment": "Excellent service!"
}

Response 201:
{
    "id": 8,
    "ride_id": 15,
    "rating": 5,
    "comment": "Excellent service!"
}
```

### Admin Endpoints

#### 1. Generate Archives

```
POST /api/admin/archives/generate
Authorization: Bearer <admin_token>

Response 200:
{
    "message": "Archive generation started",
    "task_id": "abc123"
}
```

#### 2. Download Archives

```
GET /api/admin/archives/rides.csv
GET /api/admin/archives/payments.pdf
GET /api/admin/archives/sos.csv

Authorization: Bearer <admin_token>
```

#### 3. Get Revenue Report

```
GET /api/finance/revenues?period=daily  // daily, monthly, yearly
Authorization: Bearer <token>

Response 200:
{
    "total_revenue": 1500000.00,
    "rides": 300,
    "deliveries": 50,
    "average_fare": 5000.00
}
```

---

## Authentication & OTP

### OTP Bypass

For development/testing only, set in `.env`:

```env
BYPASS_OTP=True
```

**⚠️ NEVER enable in production!**

When enabled:
- Login endpoint returns JWT tokens directly
- OTP is included in debug response for testing

### Password Reset Token

- Valid for **15 minutes** only
- **Single-use** - invalidated after password reset
- Format: JWT signed token

---

## Payment Integration (FlexPay)

### Configuration

Add to `.env`:

```env
FLEXPAY_API_TOKEN=your_token
FLEXPAY_MERCHANT_ID=your_merchant_id
FLEXPAY_MERCHANT_KEY=your_merchant_key
SITE_URL=https://wewa.cd
FLEXPAY_ENVIRONMENT=sandbox
FLEXPAY_SANDBOX_AUTO_SUCCESS=True  # For testing only
```

### Supported Operators

- VODACOM
- AIRTEL
- ORANGE

### Payment Flow (Mobile Money)

1. Customer creates payment record (`POST /api/mobile/payments/create` with `method: "MOBILE_MONEY"`)
2. Customer executes payment via FlexPay (`POST /api/mobile/payments/pay` with `payment_id` + `phone_number`)
3. FlexPay sends USSD prompt to customer's phone
4. Customer completes payment on their device
5. Payment marked COMPLETED automatically (sandbox) or via webhook/verification (production)
6. Customer and driver receive push notifications

### Payment Flow (Cash)

1. Customer creates payment record (`POST /api/mobile/payments/create` with `method: "CASH"`)
2. Customer pays driver in cash directly
3. Driver confirms receipt (`PATCH /api/mobile/payments/{id}/confirm-cash`)
4. Payment marked COMPLETED
5. Customer receives confirmation notification

### Sandbox Testing

When `FLEXPAY_SANDBOX_AUTO_SUCCESS=True`:
- Payments complete automatically without real funds
- Ideal for testing payment flow

---

## Task Queue (Django-Q)

### Overview

WEWA uses **Django-Q** for asynchronous task processing:
- Replaces Celery for easier cPanel deployment
- Uses Redis for task queue
- Single worker on cPanel
- Supports task scheduling and retries

### Configuration

In `main/settings.py`:

```python
Q_CLUSTER = {
    'name': 'wewa_platform',
    'workers': 1,
    'timeout': 90,
    'retry': 120,
    'queue_limit': 50,
    'redis': {
        'host': '127.0.0.1',
        'port': 6379,
        'db': 0,
    },
    'max_attempts': 3,
    'ack_failures': True,
    'result_expires': 500,
}
```

### Common Tasks

```python
# Task scheduling
from django_q.tasks import async_task

# Send notifications
async_task('notifications.tasks.send_ride_notifications', ride_id=15)

# Verify payments
async_task('payments.tasks.verify_flexpay_payments')

# Archive data
async_task('notifications.tasks.archive_important_data')
```

### Running Tasks

**Development:**

```bash
python manage.py qcluster
```

**Production (cPanel):**

```bash
# Via cron job (every 5 minutes)
*/5 * * * * /path/to/env/bin/python /path/to/manage.py qcluster
```

---

## Celery Operations

### Environment

```env
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
CELERY_BROKER_URL=
CELERY_RESULT_BACKEND=
FLOWER_PORT=5555
FLOWER_BASIC_AUTH=admin:change-me
```

### Systemd Services

If using Celery on dedicated server:

```bash
sudo cp deploy/systemd/wewa-celery*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now wewa-celery.service
sudo systemctl enable --now wewa-celery-beat.service
```

### Monitoring

```bash
sudo systemctl status wewa-celery.service
sudo journalctl -u wewa-celery.service -f
```

Flower dashboard: `http://localhost:5555`

---

## Environment Variables

### Required (.env)

```env
# Django Core
DEBUG=False
SECRET_KEY=your-secret-key-change-in-production
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=sqlite:///db.sqlite3
# OR for PostgreSQL:
DATABASE_URL=postgresql://user:password@localhost:5432/wewa

# Authentication
JWT_SECRET_KEY=your-jwt-secret
BYPASS_OTP=False

# OTP / SMS
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# Payment Gateway (FlexPay)
FLEXPAY_API_TOKEN=your-token
FLEXPAY_MERCHANT_ID=your-merchant-id
FLEXPAY_MERCHANT_KEY=your-merchant-key
SITE_URL=https://wewa.cd
PAYMENT_GATEWAY=flexpay
FLEXPAY_ENVIRONMENT=sandbox
FLEXPAY_SANDBOX_AUTO_SUCCESS=False

# Redis (Task Queue & Cache)
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Email (optional)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Google Maps (optional)
GOOGLE_MAPS_API_KEY=your-api-key

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com
```

---

## cPanel Deployment

### Step 1: SSH to Server

```bash
ssh user@yourdomain.com
cd public_html
```

### Step 2: Clone Repository

```bash
git clone <repo-url> wewa_platform
cd wewa_platform
```

### Step 3: Create Virtual Environment

```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

### Step 4: Create .env File

```bash
nano .env
# Add all required environment variables
```

### Step 5: Setup Database & Statics

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

### Step 6: Setup Cron Jobs

Access cPanel → Advanced → Cron Jobs. Add these:

**Every 5 minutes - Task Queue Worker:**

```
*/5 * * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py qcluster >> /home/username/public_html/wewa_platform/logs/qcluster.log 2>&1
```

**Daily at 2 AM - Verify FlexPay Payments:**

```
0 2 * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py verify_flexpay_payments >> /home/username/public_html/wewa_platform/logs/verify_flexpay.log 2>&1
```

**Every 12 hours - Archive Data:**

```
0 */12 * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py archive_important_data >> /home/username/public_html/wewa_platform/logs/archive.log 2>&1
```

### Step 7: Configure Passenger/WSGI

Update `.htaccess`:

```apache
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{REQUEST_FILENAME} !-f
  RewriteCond %{REQUEST_FILENAME} !-d
  RewriteRule ^ passenger_wsgi.py [QSA,L]
</IfModule>

PassengerPython /home/username/public_html/wewa_platform/env/bin/python
PassengerAppRoot /home/username/public_html/wewa_platform
```

### Step 8: Verify Installation

```bash
python manage.py check
python manage.py --version
```

---

## Testing

### Run All Tests

```bash
python manage.py test
```

### Run Specific App Tests

```bash
python manage.py test users
python manage.py test rides
python manage.py test payments
```

### Test Coverage

```bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

### Test with pytest

```bash
pip install pytest pytest-django
pytest
```

### Manual API Testing

Use included `test.http` file or Postman collection

---

## Troubleshooting

### Django Check Fails

```bash
python manage.py check
```

Common issues:
- Missing environment variables
- Incorrect database configuration
- Missing migrations

### OTP Not Sending

- Check Twilio credentials in `.env`
- Verify phone number format: +243... or 0...
- Check Twilio account balance
- Set `DEBUG=True` to see OTP in response

### Task Queue Not Working

```bash
# Check Redis connection
redis-cli ping  # Should return PONG

# Check Django-Q status
python manage.py qcluster

# Check logs
tail -f logs/qcluster.log
```

### FlexPay Payment Fails

- Verify merchant credentials
- Check `FLEXPAY_ENVIRONMENT` setting
- Ensure phone number format is correct
- Check FlexPay API status

### Static Files Not Found

```bash
python manage.py collectstatic --clear --noinput
```

### Database Locked (SQLite)

```bash
# Remove old connections
rm db.sqlite3-wal
rm db.sqlite3-shm
python manage.py migrate
```

### Memory Issues on cPanel

- Limit `Q_CLUSTER['workers']` to 1
- Reduce `timeout` and `queue_limit`
- Monitor with: `ps aux | grep python`

---

## Support & Resources

- **Django Docs**: https://docs.djangoproject.com/
- **Django REST**: https://www.django-rest-framework.org/
- **Django-Q**: https://django-q.readthedocs.io/
- **FlexPay API**: https://flexpay.cd/docs/
- **Twilio SMS**: https://www.twilio.com/docs/sms/

---

**Last Review:** 2024-05-29  
**Maintained by:** Code-Growth-Alive Team

# Schémas des flux backend — Wewa Platform

---

## 1. SERVICE COURSE (RIDE) — De la commande au paiement

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     COURSE (RIDE) — Cycle de vie complet                     │
└─────────────────────────────────────────────────────────────────────────────┘

  ÉTAPE 1 : CRÉATION (Client)
  ───────────────────────────
  POST /api/mobile/rides/create
  ┌─ Body ──────────────────────────────────────┐
  │ pickup_location: {lat, lng, address}        │
  │ destination:     {lat, lng, address}        │
  │ distance:        2.45                       │
  │ service_type:    "standard"                 │
  └─────────────────────────────────────────────┘
  ↓
  ride.status = PENDING
  ride.estimated_price = calculé par le moteur de pricing
  ride.request_time = now
  ride.customer = client connecté

  ÉTAPE 2 : ACCEPTATION (Chauffeur)
  ─────────────────────────────────
  POST /api/mobile/rides/accept   (body: {ride_id})
  ↓
  ride.status = ACCEPTED
  ride.driver = chauffeur connecté
  ride.accepted_time = now
  driver.is_available = false

  ÉTAPE 3 : ARRIVÉE DU CHAUFFEUR (Notification)
  ─────────────────────────────────────────────
  POST /api/mobile/rides/driver-arrived   (body: {ride_id})
  ↓
  Aucun changement de status
  Simple notification au client : "Votre chauffeur est arrivé"

  ÉTAPE 4 : DÉPART (Chauffeur)
  ─────────────────────────────
  POST /api/mobile/rides/start   (body: {ride_id})
  ↓
  ride.status = IN_PROGRESS
  ride.start_time = now

  ÉTAPE 5 : FIN DE COURSE (Chauffeur)
  ───────────────────────────────────
  POST /api/mobile/rides/complete   (body: {ride_id})
  ↓
  ride.status = COMPLETED
  ride.end_time = now
  ride.final_price = montant final
  Payment automatiquement créé :
    payment.ride = ride
    payment.amount = ride.final_price
    payment.status = PENDING
    payment.method = PENDING (à choisir)
  driver.total_rides += 1
  customer.total_rides += 1

  ÉTAPE 6 : PAIEMENT (Client)
  ────────────────────────────
  POST /api/mobile/payments/create
  ┌─ Body ───────────────────────────────────────────┐
  │ ride_id:    123                                  │
  │ method:     "CASH" / "MOBILE_MONEY" / "CARD"     │
  │ phone:      "+243901234567"  (si mobile money)   │
  │ operator:   "VODACOM"        (si mobile money)   │
  └──────────────────────────────────────────────────┘
  ↓
  payment.method = choisi

  ┌─ Si CASH ──────────────────────────────────────────┐
  │ PATCH /api/mobile/payments/{id}/confirm-cash       │
  │ (Chauffeur confirme la réception du cash)          │
  │ payment.status = COMPLETED                         │
  │ Revenue créé (Driver 75%, Propriétaire 15%,        │
  │   Plateforme 10%)                                  │
  └────────────────────────────────────────────────────┘

  ┌─ Si MOBILE_MONEY / CARD ───────────────────────────┐
  │ FlexPaie gateway initie le paiement                │
  │ sandbox : auto-success                             │
  │ production : appel API FlexPaie                    │
  │ payment.status = COMPLETED (ou FAILED)             │
  │ Revenue créé                                       │
  └────────────────────────────────────────────────────┘


  ANNULATION (possible aux étapes 1 et 2 uniquement)
  ───────────────────────────────────────────────────
  POST /api/mobile/rides/cancel   (body: {ride_id, reason?})
  ↓
  ride.status = CANCELLED
  ride.cancellation_reason = "..."
  Possible si status = PENDING ou ACCEPTED uniquement


  AUTRES ENDPOINTS UTILES
  ────────────────────────
  GET  /api/mobile/rides/active   → courses en cours (PENDING/ACCEPTED/IN_PROGRESS)
  GET  /api/mobile/rides/history  → historique (COMPLETED/CANCELLED)
  GET  /api/mobile/rides/{id}     → détail d'une course
  POST /api/mobile/pricing/estimate → estimer le prix avant de commander
```

---

## 2. SERVICE LIVRAISON (DELIVERY) — Cycle de vie complet

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                   LIVRAISON (DELIVERY) — Cycle de vie complet                │
└─────────────────────────────────────────────────────────────────────────────┘

  ÉTAPE 1 : CRÉATION (Client)
  ───────────────────────────
  POST /api/deliveries/create   (ou /api/mobile/deliveries/create)
  ┌─ Body ──────────────────────────────────────┐
  │ pickup_point:     {lat, lng, address}       │
  │ delivery_point:   {lat, lng, address}       │
  │ distance:         5.0                       │
  │ package_description: "Colis électronique"   │
  │ recipient_name:   "Jean Claude"             │
  │ recipient_phone:  "+243981234567"           │
  └─────────────────────────────────────────────┘
  ↓
  delivery.status = PENDING
  delivery.cost = calculé
  delivery.order_time = now
  delivery.customer = client connecté

  ÉTAPE 2 : ACCEPTATION (Chauffeur)
  ─────────────────────────────────
  POST /api/deliveries/{id}/accept   (ou /api/mobile/deliveries/{id}/accept)
  ↓
  delivery.status = ACCEPTED
  delivery.driver = chauffeur connecté
  delivery.accepted_time = now
  driver.is_available = false

  ÉTAPE 3 : CONFIRMATION DU RAMASSAGE (Client)
  ────────────────────────────────────────────
  POST /api/deliveries/{id}/confirm-pickup
  ↓
  delivery.status = PICKED_UP
  delivery.pickup_confirmed_by_customer = true
  delivery.pickup_time = now
  → Le client confirme que le chauffeur a récupéré le colis

  ÉTAPE 4 : SIGNALEMENT DÉPÔT (Chauffeur)
  ──────────────────────────────────────
  POST /api/deliveries/{id}/signal-deposit
  ↓
  delivery.status = IN_TRANSIT
  delivery.deposit_signaled_at = now
  → Le chauffeur signale avoir déposé le colis chez le destinataire

  ÉTAPE 5 : CONFIRMATION DÉPÔT (Client)
  ─────────────────────────────────────
  POST /api/deliveries/{id}/confirm-deposit
  ↓
  delivery.status = DELIVERED
  delivery.deposit_confirmed_by_customer = true
  delivery.delivery_time = now
  Payment automatiquement créé :
    payment.delivery = delivery
    payment.amount = delivery.cost
    payment.method = CASH
    payment.status = PENDING
  → Le client confirme la bonne réception du colis par le destinataire

  ÉTAPE 6 : PAIEMENT
  ──────────────────
  Même mécanique que pour la course :
  POST /api/mobile/payments/create + confirmation (cash, mobile money, ou carte)
  Revenue split automatique : Driver 75% / Propriétaire 15% / Plateforme 10%


  SUIVI EN TEMPS RÉEL
  ────────────────────
  GET /api/deliveries/{id}/tracking
  → Retourne : status, position du chauffeur, timestamps


  ANNULATION (étapes 1 et 2 uniquement)
  ──────────────────────────────────────
  delivery.status = CANCELLED
  Possible si status = PENDING ou ACCEPTED uniquement
```

---

## 3. TRANSITIONS D'ÉTAT (schéma résumé)

### Course
```
PENDING ──(accept)──► ACCEPTED ──(start)──► IN_PROGRESS ──(complete)──► COMPLETED
   │                                          │
   │  ┌──(cancel)──┐                          │
   └──► CANCELLED ◄─┘                         │
                                              │
                               COMPLETED ──(payment)──► payé
```

### Livraison
```
PENDING ──(accept)──► ACCEPTED ──(confirm-pickup)──► PICKED_UP
   │                     │
   │  ┌──(cancel)──┐     │
   └──► CANCELLED ◄─┘    │
                         │
                         ▼
              PICKED_UP ──(signal-deposit)──► IN_TRANSIT ──(confirm-deposit)──► DELIVERED
                                                                                    │
                                                                              (payment)
                                                                                    ▼
                                                                                 payé
```

### Paiement (commun course + livraison)
```
PENDING ──(confirm/cash)──► COMPLETED ──(refund)──► REFUNDED
   │
   └──(fail)──► FAILED
```

---

## 4. ENDPOINTS CLÉS PAR RÔLE

| Rôle | Course | Livraison |
|------|--------|-----------|
| **Client** | `create`, `cancel`, `history` | `create`, `confirm-pickup`, `confirm-deposit` |
| **Chauffeur** | `accept`, `start`, `complete`, `driver-arrived` | `accept`, `signal-deposit` |
| **Les deux** | `active`, `detail` | `tracking`, `detail` |

---

## 5. CHAMPS QUI CHANGENT À CHAQUE ÉTAPE

### Course

| Étape | Endpoint | Champs modifiés |
|-------|----------|-----------------|
| Création | `POST /rides/create` | `status→PENDING`, `estimated_price`, `request_time`, `customer` |
| Acceptation | `POST /rides/accept` | `status→ACCEPTED`, `driver`, `accepted_time` ; `driver.is_available→false` |
| Arrivée | `POST /rides/driver-arrived` | Aucun champ métier (simple notification) |
| Départ | `POST /rides/start` | `status→IN_PROGRESS`, `start_time` |
| Complétion | `POST /rides/complete` | `status→COMPLETED`, `end_time`, `final_price` ; création `Payment` |
| Paiement cash | `PATCH /payments/{id}/confirm-cash` | `payment.status→COMPLETED` ; création `Revenue` (Driver 75%, Owner 15%, Platform 10%) |
| Paiement mobile | `POST /payments/create` | `payment.method`, `payment.status→COMPLETED/FAILED` ; création `Revenue` |
| Annulation | `POST /rides/cancel` | `status→CANCELLED`, `cancellation_reason` |

### Livraison

| Étape | Endpoint | Champs modifiés |
|-------|----------|-----------------|
| Création | `POST /deliveries/create` | `status→PENDING`, `cost`, `order_time`, `customer`, `recipient_*` |
| Acceptation | `POST /deliveries/{id}/accept` | `status→ACCEPTED`, `driver`, `accepted_time` ; `driver.is_available→false` |
| Confirm ramassage | `POST /deliveries/{id}/confirm-pickup` | `status→PICKED_UP`, `pickup_confirmed_by_customer→true`, `pickup_time` |
| Signal dépôt | `POST /deliveries/{id}/signal-deposit` | `status→IN_TRANSIT`, `deposit_signaled_at` |
| Confirm dépôt | `POST /deliveries/{id}/confirm-deposit` | `status→DELIVERED`, `deposit_confirmed_by_customer→true`, `delivery_time` ; création `Payment` |
| Paiement | `POST /payments/create` | `payment.status→COMPLETED` ; création `Revenue` |
| Annulation | `POST /deliveries/{id}/cancel` | `status→CANCELLED` |


# Wewa Go Mobile -- Technical Documentation

> **Version**: 1.0.0+1
> **Last updated**: 2026-06-19
> **SDK**: Flutter ^3.10.7 / Dart ^3.10.7

---

## 1. Application Entry Point

### `lib/main.dart`

```dart
void main() {
  runApp(const ProviderScope(child: MainWidget()));
}
```

- Wraps the entire app in Riverpod's `ProviderScope` for dependency injection.
- Delegates to `MainWidget` for the `MaterialApp` construction.

### `lib/main_widget.dart`

```dart
class MainWidget extends ConsumerWidget {
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(goRouterProvider);
    return MaterialApp.router(
      title: 'wewa_go',
      theme: ...   // ColorSeed.fromSeed(0xFF1A237E) // Indigo
      darkTheme: ...
      themeMode: ThemeMode.system,
      routerConfig: router,
    );
  }
}
```

- Uses `MaterialApp.router` (GoRouter integration).
- Material 3 theming with indigo (`0xFF1A237E`) as the seed color.
- `ThemeMode.system` -- respects device dark/light mode.
- `routerConfig` comes from the Riverpod `goRouterProvider`.

---

## 2. Routing System

### Provider: `go_router_provider.dart`

A Riverpod `Provider<GoRouter>` that defines all 17 routes with lazy builder pattern. Initial location: `/splash`.

**Route registration style**: All screens are eagerly imported (not lazy-loaded). Each route uses `builder` (not `pageBuilder`), meaning no custom transitions.

### Route Constants: `route_name.dart`

17 string constants for named route access:

| Constant               | Value                  | Screen                      |
|------------------------|------------------------|-----------------------------|
| `splashRoute`          | `splash`               | SplashScreen                |
| `welcomeRoute`         | `welcome`              | WelcomeScreen               |
| `loginRoute`           | `login`                | LoginScreen                 |
| `registerRoute`        | `register`             | RegisterScreen              |
| `resetPasswordRoute`   | `reset-password`       | ResetPasswordScreen         |
| `customerRoute`        | `customer`             | HomeCustomer                |
| `driverRoute`          | `driver`               | HomeDriver                  |
| `mapRoute`             | `map`                  | MapScreenView (placeholder) |
| `settingRoute`         | `setting`              | SettingScreen               |
| `paymentRoute`         | `payment`              | PaymentScreen (placeholder) |
| `riderRoute`           | `rider`                | RiderScreen (placeholder)   |
| `riderhuserRoute`      | `riderhuser`           | RiderHistoryUser            |
| `riderhudriverRoute`   | `riderhdriver`         | RiderHistoryDriver (placeholder) |
| `driverMessagesRoute`  | `driver-messages`      | DriverMessagesScreen        |
| `driverNotificationsRoute` | `driver-notifications` | DriverNotificationScreen |
| `deliveryCustomerRoute`| `delivery-customer`    | Delivery (placeholder)      |
| `ridesCustomerRoute`   | `rides-customer`       | Rides (with rideData extra) |

### Navigation patterns used in code:

```dart
// Push named route with extra data
context.pushNamed('rides-customer', extra: rideData);

// Go to named route (replaces current)
context.goNamed('customer');
context.goNamed('driver');

// Push route by path
context.push('/setting');
```

---

## 3. Data Layer

### Network: `api_service.dart`

```dart
class ApiService {
  static const String baseUrl = "https://api.wewa-go.com/api/mobile";
  static String? token;

  static Future<dynamic> request({
    required String endpoint,
    HttpMethod method = HttpMethod.GET,
    Map<String, dynamic>? data,
  }) async {
    // Builds URI, injects auth header, executes request, decodes JSON
    // Throws Exception on non-2xx responses
  }
}
```

**Characteristics**:
- Singleton-style static class (no instantiation)
- Token injected manually: `ApiService.token = token` after login
- All API calls go through this single method
- No request/response interceptors
- No retry logic
- No error type differentiation (all errors thrown as `Exception`)

**API endpoints used across the codebase**:

| Endpoint                              | Method | Feature              |
|---------------------------------------|--------|----------------------|
| `/passengers/login`                   | POST   | Login                |
| `/passengers/register`                | POST   | Registration         |
| `/passengers/forgot-password`         | POST   | Reset password       |
| `/passengers/reset-password`          | POST   | Reset password       |
| `/passengers/me`                      | GET    | Settings / Profile   |
| `/passengers/stats`                   | GET    | Settings             |
| `/passengers/update-password`         | POST   | Update credentials   |
| `/passengers/update-email`            | POST   | Update credentials   |
| `/passengers/delete-account`          | DELETE | Settings             |
| `/fares/estimate`                     | POST   | Ride booking         |
| `/rides/request`                      | POST   | Ride booking         |
| `/rides/{id}`                         | GET    | Ride tracking        |
| `/rides/{id}/accept`                  | POST   | Driver: accept ride  |
| `/rides/{id}/start`                   | POST   | Driver: start trip   |
| `/rides/{id}/complete`                | POST   | Driver: complete trip|
| `/rides/{id}/cancel`                  | POST   | Cancel ride          |
| `/rides/history`                      | GET    | Ride history         |
| `/rides/active`                       | GET    | Driver: active rides |
| `/rides/pending`                      | GET    | Driver: pending rides|
| `/drivers/location`                   | POST   | Driver: location     |
| `/drivers/me`                         | GET    | Driver: profile      |
| `/drivers/{id}`                       | GET    | Driver: fetch by ID  |
| `/drivers/affiliation-request`        | POST   | Driver: affiliate    |

### Local Storage

**`token_api.dart`** -- `TokenManager`:
```dart
class TokenManager {
  static Future<void> saveToken(String access, String refresh) async { ... }
  static Future<String?> getAccessToken() async { ... }
  static Future<String?> getRefreshToken() async { ... }
  static Future<bool> isLoggedIn() async { ... }
  static Future<void> clearTokens() async { ... }
}
```

**`user_storage.dart`** -- `UserStorage`:
```dart
class UserStorage {
  static Future<void> saveUserId(int id) async { ... }
  static Future<int?> getUserId() async { ... }
  static Future<void> saveUserRole(String role) async { ... }
  static Future<String?> getUserRole() async { ... }
  static Future<void> saveUserProfile(Map<String, dynamic> user) async { ... }
  static Future<Map<String, dynamic>?> getUserProfile() async { ... }
  static Future<void> clearAll() async { ... }
}
```

**`app_preferences.dart`** -- `AppPreferences`:
```dart
class AppPreferences {
  static Future<bool> isFirstLaunch() async { ... }
  static Future<void> setFirstLaunch(bool value) async { ... }
}
```

All three use `SharedPreferences` via `WidgetsFlutterBinding.ensureInitialized()` + `SharedPreferences.getInstance()` in static async initializers. `flutter_secure_storage` is declared in `pubspec.yaml` but never imported or used.

---

## 4. Feature Deep Dives

### 4.1 SplashScreen

- `StatefulWidget` with `TickerProviderStateMixin` for `AnimationController`
- Logo scale animation (1.0 -> 1.2 -> 1.0) with pulse effect
- Text fades in after logo animation
- After animation completes:
  1. If first launch (`AppPreferences.isFirstLaunch()`) -> navigate to `/welcome`
  2. Else if logged in (`TokenManager.isLoggedIn()`) -> check role:
     - "customer" -> `/customer`
     - "driver" -> `/driver`
  3. Else -> `/login`

### 4.2 WelcomeScreen (Onboarding)

- `StatefulWidget` with `PageController` for swipeable onboarding
- 3 pages, each rendered by `BuildOnboardingCart` widget:
  - Page 1: Motorbike icon, "Bienvenue sur Wewa", subtitle about moto-taxis
  - Page 2: Verified drivers icon, "Chauffeurs Verifies", subtitle about safety
  - Page 3: Payment icon, "Paiement Flexible", subtitle about payment options
- Dot indicators at bottom
- "Suivant" (Next) button advances; "Commencer" (Start) on last page navigates to `/login`

### 4.3 LoginScreen

- Form with username and password fields (French labels)
- "Se connecter" button triggers `POST /passengers/login`
- On success: saves `access_token`, `refresh_token` via `TokenManager`, saves user ID, role, profile via `UserStorage`, navigates to `/customer` or `/driver` based on `response['user']['role']`
- Links to Register and Reset Password screens
- French error messages displayed via `ScaffoldMessenger.showSnackBar`

### 4.4 RegisterScreen

- 5 fields: Full name, Username, Email, Phone, Password
- Calls `POST /passengers/register`
- Error handling with `formatApiError()` -- maps field-level API errors to French messages:
  - "name" -> "Veuillez entrer votre nom et prenom"
  - "username" -> "Veuillez entrer un nom d'utilisateur"
  - "email" -> "Veuillez entrer une adresse e-mail valide"
  - "phone" -> "Veuillez entrer un numero de telephone valide"
  - "password" -> "Veuillez entrer un mot de passe"
- On success: saves token + user data, navigates by role

### 4.5 HomeCustomer (Customer Map View)

`ConsumerStatefulWidget` because it uses `WidgetsBindingObserver` for lifecycle events and needs Riverpod ref for router.

**Key state variables**:
- `_isSearchingDriver` / `_isDriverFound` / `_rideAccepted` / `_isRideComplete` -- ride lifecycle
- `_pickupController` / `_destinationController` -- address text controllers
- `_pickupAddress` / `_destinationAddress` -- selected addresses
- `_markers` -- Google Maps markers
- `_polylinePoints` / `_polyline` -- route polyline
- `_driverMarker` -- driver location marker
- `_isTracking` -- driver tracking mode

**Ride flow**:
1. User taps pickup address field -> shows hardcoded address options ("Echangeur de Limete", "Ngiri-Ngiri")
2. User taps destination field -> shows hardcoded destinations
3. User taps "Estimer le prix" or selects destination -> POST `/fares/estimate`
4. Fare displayed in bottom sheet
5. User taps "Rechercher un conducteur" -> POST `/rides/request`
6. `_isSearchingDriver = true` -> polling GET `/rides/{id}` every 5 seconds
7. Driver assigned -> `_isDriverFound = true`, driver info displayed
8. Ride starts -> `_rideAccepted = true`, polling driver location
9. Ride completes -> `_isRideComplete = true`, `RatingDialog` shown
10. "Appeler le conducteur" button uses `launchUrl('tel:${driverPhone}')`

**Driver location polling**: Timer runs every 10 seconds, fetches `/drivers/{driverId}`, updates `_driverMarker` position with animation.

### 4.6 HomeDriver (Driver Dashboard)

`ConsumerStatefulWidget` -- the most complex screen in the app.

**Initialization**:
- Fetches driver profile from `/drivers/me`
- Starts periodic timers: availability status (every 30s), location update (every 10s)
- Uses `WidgetsBindingObserver` for app lifecycle

**Dashboard sections**:
- Profile avatar + name + stats (ratings, rides completed, earnings)
- "Disponible" toggle button -> POST `/drivers/location` with availability status
- Ride status indicator (waiting for rides / ride in progress)
- Navigation buttons: Messages, Notifications, Profile, Affiliation, Earnings, History, Settings

**Ride flow**:
- Polls `/rides/pending?driver_id=...` for available rides
- Each pending ride rendered in a card with "Accepter" button
- On accept -> POST `/rides/{id}/accept`, navigates to ride detail
- Ride lifecycle managed via `DriverRides` widget

**Active rides tab**: Accesses `/rides/active`, filters to `ACCEPTED` or `IN_PROGRESS`, allows swipe-to-complete with confirmation dialog.

### 4.7 RatingDialog

Reusable `showDialog` function that returns a `Future<double?>` (the rating).

**Parameters**:
- `context`, `title` (default: "Evaluer votre course"), `initialRating` (default: 0), `driverName`

**Features**:
- Animated appearance with `Curves.easeInOut`
- Star rating widget (tappable + animated)
- Optional review text field
- Submit button returns the rating
- 5-star system

### 4.8 DriverMessagesScreen

In-memory demo chat with two hardcoded `Conversation` objects:
- "Maman Tshama" -- 5 messages (recipient and sent)
- "Papa Mbuyi" -- 2 messages

Each `Conversation` contains a list of `ChatMessage` (text, timestamp, isSentByMe).
The screen shows a conversation list; tapping opens a chat detail screen.
No backend integration -- all data is static.

### 4.9 DriverNotificationScreen

Demo notification system with typed items:
- `system` (system announcement with action button)
- `payment` (payment received with amount)
- `trip` (trip assignment with accept button)
- `affiliate` (affiliation request with view button)
- `promo` (promotional offer)
- `rr` (recurring/reminder)

6 hardcoded notifications displayed in a `ListView`. Tapping marks as read and shows action button. Read/unread state tracked locally. No backend integration.

### 4.10 BikerProfileScreen

Driver profile management with:
- Profile photo upload via `image_picker`
- Document uploads: license photo, license plate photo, vehicle registration photo
- Document status indicators: `pending`, `approved`, `rejected`, `not_submitted`
- Logout button -> clears all local data, navigates to `/login`
- Delete account button -> confirmation dialog -> POST (endpoint unclear) -> navigates to `/splash`

Design uses `SliverAppBar` with flexible space for the profile header.

### 4.11 DataAffiliationScreen

Driver-to-owner affiliation flow:
- Text field to search owner by phone number
- Search button -> GET `/drivers/affiliation-request?phone=...` (inferred)
- Owner displayed if found
- "Soumettre" button -> POST `/drivers/affiliation-request` with owner ID

### 4.12 SettingScreen + Sub-screens

**SettingScreen** (`ConsumerStatefulWidget`):
- Profile photo with camera icon (upload via `image_picker`)
- User stats: rides count, rating, member since
- Navigation items: Personal Info, Language, About, Update Credentials, Logout, Delete Account
- Calls GET `/passengers/me` and GET `/passengers/stats`
- Delete account: confirmation dialog -> POST `/passengers/delete-account` -> clear data -> navigate to `/splash`

**PersonalInfoScreen**: Read-only fields (name, username, email, phone, role, creation date) from `/passengers/me` response. French labels.

**LanguageScreen**: Radio list with 4 options -- Francais, English, Lingala, Swahili. Local state only; does not change app locale. No `Intl` or `flutter_localizations` integration.

**AboutScreen**: Static app information with:
- Version number
- Feature highlights (4 cards with icons)
- Contact info (WhatsApp support number)
- Legal links: CGU (Terms of Service), Privacy Policy
- "Politique de confidentialite" and "Conditions generales d'utilisation" buttons

**UpdateCredentialsScreen**: Two forms:
- Email update: new email + password confirmation -> POST `/passengers/update-email`
- Password update: current password + new password + confirmation -> POST `/passengers/update-password`

### 4.13 RiderHistoryUser

Customer ride history screen with:
- GET `/rides/history` fetches all rides
- 4 filter tabs: All, Pending, Completed, Cancelled
- Each ride card shows: date, status, pickup/destination, amount
- Tap ride -> navigates to `/rides-customer` with ride data
- Cancel flow available for pending rides

---

## 5. Animation Details

| Screen / Widget            | Animation                                                    |
|----------------------------|--------------------------------------------------------------|
| SplashScreen               | Logo scale (1.0 -> 1.2 -> 1.0) with `Curves.easeInOut`, text fade-in |
| WelcomeScreen              | PageView slide with `PageController`, dot indicator scaling  |
| LoginScreen                | `AnimatedOpacity` for error snackbar                         |
| HomeCustomer               | Animated marker transitions for driver location updates       |
| RatingDialog               | `CurvedAnimation` with `Curves.easeInOut` for dialog appearance |
| Delivery                   | `AvatarGlow` package for pulsing avatar glow effect           |
| SettingScreen              | Profile photo fade-in on load                                |
| DriverMessagesScreen       | Chat bubble slide-in animation                               |

---

## 6. Theme Configuration

- **Primary color seed**: `0xFF1A237E` (Indigo 900)
- **Material 3**: `ColorScheme.fromSeed(seedColor: const Color(0xFF1A237E))`
- **Light theme**: `theme` parameter in `MaterialApp.router`
- **Dark theme**: `darkTheme` parameter in `MaterialApp.router`
- **Mode**: `ThemeMode.system` -- adapts to OS setting
- **UI framework**: Material 3 enabled by default (Flutter ^3.10)

---

## 7. Analytics & Linting

- **`analysis_options.yaml`**: Uses `package:flutter_lints/flutter.yaml` (recommended Flutter lint set)
- **No custom lint rules** added beyond the defaults
- **No analytics/service SDK** (Firebase, Sentry, Mixpanel, etc.) integrated
- **No logging framework** -- debug prints used sporadically

---

## 8. Platform Configuration

### Android (`android/`)
- 6 entries found: standard Android project structure
- Keystore: `wewa-upload-key.jks` committed in project root
- Google Maps API key must be configured in `AndroidManifest.xml`

### iOS (`ios/`)
- 6 entries found: standard iOS project structure
- Google Maps API key must be configured in `AppDelegate.swift` or `Info.plist`
- Swift/ObjC bridging headers for Google Maps SDK

### Other platforms (linux/, macos/, web/, windows/)
- Present with default Flutter platform configurations
- Not specifically customized for this project

---

## 9. Assets

Only one asset directory: `assets/images/`

| File            | Description              | Used In                          |
|-----------------|--------------------------|----------------------------------|
| `black.png`     | Logo (black variant)     | SplashScreen, WelcomeScreen      |
| `white.png`     | Logo (white variant)     | SplashScreen (theme-dependent)   |
| `full.png`      | Full logo                | LoginScreen, SettingScreen       |
| `full_text.png` | Logo with text           | Not referenced in code (spare)   |
| `blue_logo.png` | Logo (blue variant)      | WelcomeScreen                    |

---

## 10. Error Handling Patterns

The app uses a consistent but basic error handling approach:

1. **API calls**: Wrapped in `try/catch` blocks
2. **Display**: French error messages via `SnackBar` or `ScaffoldMessenger`
3. **Registration errors**: `formatApiError()` function maps field names to French strings
4. **No custom exception types**: All errors are generic `Exception` instances
5. **No error reporting**: No crash reporting or error logging service

---

## 11. Testing

- **Test directory**: `test/` exists
- **Test files**: None found (empty or default Flutter test)
- **No widget tests, unit tests, or integration tests** implemented

---

## 12. API Endpoint Inventory

All API interactions in the codebase:

```
POST   /passengers/login                 # Authentication
POST   /passengers/register              # Registration
POST   /passengers/forgot-password       # Request password reset
POST   /passengers/reset-password        # Complete password reset
GET    /passengers/me                    # Get current user profile
GET    /passengers/stats                 # Get user statistics
POST   /passengers/update-password       # Change password
POST   /passengers/update-email          # Change email
DELETE /passengers/delete-account        # Delete user account

POST   /fares/estimate                   # Calculate ride fare
POST   /rides/request                    # Request a ride
GET    /rides/{id}                       # Get ride details
POST   /rides/{id}/accept                # Driver accepts ride
POST   /rides/{id}/start                 # Driver starts ride
POST   /rides/{id}/complete              # Driver completes ride
POST   /rides/{id}/cancel                # Cancel ride
GET    /rides/history                    # Get ride history
GET    /rides/active                     # Get active rides (driver)
GET    /rides/pending                    # Get pending rides (driver)

POST   /drivers/location                 # Update driver location
GET    /drivers/me                       # Get driver profile
GET    /drivers/{id}                     # Get specific driver
POST   /drivers/affiliation-request      # Submit affiliation request
```

---

## 13. Dependency Utilization Matrix

| Package                    | Declared in pubspec | Imported in code | Actively used |
|----------------------------|:-------------------:|:----------------:|:-------------:|
| flutter_riverpod           | Yes                 | Yes              | Partial       |
| go_router                  | Yes                 | Yes              | Yes           |
| google_maps_flutter        | Yes                 | Yes              | Yes           |
| geolocator                 | Yes                 | Yes              | Yes           |
| http                       | Yes                 | Yes              | Yes           |
| flutter_polyline_points    | Yes                 | Yes              | Yes           |
| shared_preferences         | Yes                 | Yes              | Yes           |
| image_picker               | Yes                 | Yes              | Yes           |
| avatar_glow                | Yes                 | Yes              | Yes           |
| url_launcher               | Yes                 | Yes              | Yes           |
| cupertino_icons            | Yes                 | No               | No            |
| retrofit                   | Yes                 | No               | No            |
| dio                        | Yes                 | No               | No            |
| dio_http_formatter         | Yes                 | No               | No            |
| freezed_annotation         | Yes                 | No               | No            |
| json_annotation            | Yes                 | No               | No            |
| intl                       | Yes                 | No               | No            |
| flutter_secure_storage     | Yes                 | No               | No            |

---

## 14. Code Generation Status

Despite having 5 code generation dev dependencies, **no generated files exist** in the project:

- No `*.g.dart` files (json_serializable)
- No `*.freezed.dart` files (freezed)
- No `*.gr.dart` files (retrofit_generator)
- No Riverpod generated providers (riverpod_generator)
- `build_runner` has likely never been executed for this project

All models remain raw `Map<String, dynamic>` accessed with string keys throughout the codebase.

---

## 15. Recommendations for Refactoring

### Immediate (Low Effort, High Impact)

1. **Replace placeholder screens**: Implement MapScreenView, PaymentScreen, RiderScreen, and RiderHistoryDriver with actual content
2. **Externalize Google Maps API key**: Use `--dart-define` or `.env` file with `flutter_dotenv`
3. **Switch to flutter_secure_storage**: Migrate token storage from SharedPreferences

### Short-term (Medium Effort)

4. **Implement Riverpod providers**: Create `FutureProvider`/`StateNotifierProvider` for API data sources (rides, user profile, earnings)
5. **Generate models with freezed + json_serializable**: Replace raw `Map<String, dynamic>` with typed, immutable model classes
6. **Set up Retrofit/Dio**: Create typed API service classes with interceptors, error handling, and logging
7. **Add i18n backend**: Wire up `intl` with ARB files and `flutter_localizations` for actual language switching

### Medium-term (Higher Effort)

8. **Add testing**: Unit tests for API service, widget tests for screens, integration tests for critical flows
9. **Add error reporting**: Integrate Sentry or Firebase Crashlytics
10. **Implement real-time updates**: Replace polling with WebSocket or Firebase for ride tracking
11. **Add CI/CD pipeline**: GitHub Actions for build, test, and deploy
12. **Implement proper error boundaries**: Custom error screens and navigation error handlers in GoRouter
13. **Add analytics**: User engagement tracking with Firebase Analytics or similar

---

## 16. File Index

Complete list of all Dart source files (39 files):

```
lib/
  main.dart
  main_widget.dart
  core/
    data/
      local/
        app_preferences.dart
        token_api.dart
        user_storage.dart
      network/
        api_service.dart
    route/
      go_router_provider.dart
      route_name.dart
  features/
    home/
      presentation/ui/
        splash_screen.dart
        welcome_screen.dart
        home_screen.dart
        widget/
          buildOnboardingCart.dart
    login/
      presentation/ui/
        login_screen.dart
        reset_password.dart
        widget/
          login_widgets.dart
    register/
      presentation/ui/
        register_screen.dart
        widget/
          register_widgets.dart
    map/
      presentation/ui/
        home_customer.dart
        home_driver.dart
        map_screen_view.dart
        biker_activities_screen.dart
        rating_dialog.dart
        widget/
          customer/
            rides.dart
            delivery.dart
          driver/
            driver_rides.dart
            actives_rides.dart
            driver_messages.dart
            driver_notification.dart
            biker_profile.dart
            data_affiliation.dart
    payment/
      presentation/ui/
        payment_screen.dart
    rider/
      presentation/ui/
        rider_user.dart
        rider_history_user.dart
        rider_history_driver.dart
    setting/
      presentation/ui/
        setting_screen.dart
        widget/
          personalinfo_screen.dart
          langage_screen.dart
          about_screen.dart
          update_credentials_screen.dart
```
