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
