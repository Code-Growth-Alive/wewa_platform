# Wewa Go — Requirements Backend (Phase de finalisation)

## Légende
- 🔴 Haute / Critique
- 🟡 Moyenne
- 🟢 Basse

---

## Auth & Sécurité

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-01 | Implémenter OTP complet (Twilio ou alternative) — bypass activable via `BYPASS_OTP=true` et documenté | 🔴 |
| REQ-02 | Endpoint reset mot de passe par token (SMS ou email) avec expiration 15 min | 🔴 |

## Affiliation Driver-Owner

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-03 | Endpoint GET `/owners/search?phone=` : recherche exacte d'owner par téléphone (pas d'approximation) | 🔴 |
| REQ-04 | Créer table `owner_driver_relation` : champs `owner_id`, `driver_id`, `accepted`, `moto_assigned`, `created_at` | 🔴 |
| REQ-05 | Endpoint PATCH acceptation/refus affiliation par owner + notification push au driver | 🔴 |
| REQ-06 | Endpoint PATCH assignation/retrait de moto au driver par le owner | 🔴 |
| REQ-07 | Endpoint DELETE fin d'affiliation driver-owner + désassignation moto + notifications | 🔴 |

## Enregistrement Chauffeur

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-08 | Ajouter champs optionnels au profil driver : `numero_plaque`, `numero_permis`, `numero_carte_id` | 🔴 |

## Commande de Course

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-09 | Endpoint DELETE `/courses/:id` : annulation course par client (guard sur statut ≠ en cours) | 🔴 |
| REQ-10 | Rendre dynamique le rayon de scan motos : paramètre `?radius=` (défaut 500 m) | 🟡 |

## Paiement

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-11 | Intégration Flexpaie sandbox : Mobile Money + flux cash (signal driver → confirmation driver) | 🔴 |

## Cotation / Feedback

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-12 | Endpoint POST `/cotations` : note 1–5 + commentaire optionnel, déclenché post-paiement, non bloquant | 🟡 |

## Livraison Colis

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-13 | Implémenter logique backend livraison complète : pickup, acceptation, suivi, dépôt signalé, confirmation client, paiement — calqué sur logique courses | 🔴 |

## Archivage / Export

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-14 | Cron Celery beat toutes les 48h + endpoints téléchargement CSV et PDF pour admin | 🟡 |

## Revenus / Dashboard

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-15 | Endpoints GET revenus : journalier, mensuel, global — filtrés par rôle (admin, owner, driver) | 🔴 |

## Bonus / Fidélité

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-16 | Concevoir et implémenter : bonus chauffeur, réductions client, points fidélité, coupons | 🟢 |

## Configuration

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-17 | Toutes les credentials migrées en variables d'environnement `.env` — aucun secret en dur dans le code | 🔴 |

## Notifications / Celery

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-18 | Audit et stabilisation Celery : supervision Flower + systemd watchdog, relance automatique des workers | 🔴 |

## Documentation

| Réf. | Exigence | Priorité |
|------|----------|----------|
| REQ-19 | Mise à jour complète documentation API (Swagger/Postman) : tous les nouveaux endpoints + bypasses temporaires documentés | 🟡 |
