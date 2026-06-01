# Wewa Go — Requirements Backend (Phase de finalisation)

## Legend
- [CRITICAL] High / Critical
- [MEDIUM] Medium
- [LOW] Low

---

## Auth & Sécurité

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-01 | Implement complete OTP (Twilio or alternative) — bypass activable via `BYPASS_OTP=true` and documented | [CRITICAL] |
| REQ-02 | Endpoint reset password by token (SMS or email) with 15 min expiration | [CRITICAL] |

## Affiliation Driver-Owner

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-03 | Endpoint GET `/owners/search?phone=` : exact owner search by phone (no approximation) | [CRITICAL] |
| REQ-04 | Create `owner_driver_relation` table: fields `owner_id`, `driver_id`, `accepted`, `moto_assigned`, `created_at` | [CRITICAL] |
| REQ-05 | Endpoint PATCH accept/decline affiliation by owner + push notification to driver | [CRITICAL] |
| REQ-06 | Endpoint PATCH assign/remove motorcycle to driver by owner | [CRITICAL] |
| REQ-07 | Endpoint DELETE end of affiliation driver-owner + motorcycle unassignment + notifications | [CRITICAL] |

## Enregistrement Chauffeur

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-08 | Add optional fields to driver profile: `numero_plaque`, `numero_permis`, `numero_carte_id` | [CRITICAL] |

## Commande de Course

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-09 | Endpoint DELETE `/courses/:id` : ride cancellation by client (guard on status ≠ in progress) | [CRITICAL] |
| REQ-10 | Rendre dynamique le rayon de scan motos : paramètre `?radius=` (défaut 500 m) | 🟡 |

## Paiement

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-11 | Flexpay sandbox integration: Mobile Money + cash flow (signal driver → driver confirmation) | [CRITICAL] |

## Cotation / Feedback

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-12 | Endpoint POST `/cotations` : note 1–5 + commentaire optionnel, déclenché post-paiement, non bloquant | 🟡 |

## Livraison Colis

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-13 | Implement complete backend delivery logic: pickup, acceptance, tracking, drop-off signaled, client confirmation, payment — based on ride logic | [CRITICAL] |

## Archivage / Export

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-14 | Cron Celery beat toutes les 48h + endpoints téléchargement CSV et PDF pour admin | 🟡 |

## Revenus / Dashboard

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-15 | Endpoints GET revenue: daily, monthly, global — filtered by role (admin, owner, driver) | [CRITICAL] |

## Bonus / Fidélité

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-16 | Concevoir et implémenter : bonus chauffeur, réductions client, points fidélité, coupons | 🟢 |

## Configuration

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-17 | All credentials migrated to environment variables `.env` — no secrets hardcoded in code | [CRITICAL] |

## Notifications / Celery

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-18 | Celery audit and stabilization: Flower supervision + systemd watchdog, automatic worker restart | [CRITICAL] |

## Documentation

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-19 | Mise à jour complète documentation API (Swagger/Postman) : tous les nouveaux endpoints + bypasses temporaires documentés | 🟡 |
