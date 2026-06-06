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
