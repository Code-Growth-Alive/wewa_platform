# Wewa Go — Tâches Backend (Phase de finalisation)

## Légende
- 🔴 Critique / Haute
- 🟡 Moyenne
- 🟢 Basse

---

## Sprint 1 — Fondations critiques

| # | Tâche | Réf. | Priorité | Critère d'acceptation |
|---|-------|------|----------|-----------------------|
| T-01 | Migrer toutes les credentials vers `.env` (DB, Twilio, Flexpaie, Google Maps, JWT secret) | REQ-17 | 🔴 | Aucune credential en clair dans le code source |
| T-02 | Créer table `owner_driver_relation` + migration DB | REQ-04 | 🔴 | Migration appliquée, table accessible via ORM |
| T-03 | Endpoint GET `/owners/search?phone=` : recherche exacte, pas d'approximation | REQ-03 | 🔴 | Retourne liste owners, 404 si aucun résultat |
| T-04 | Endpoint POST `/affiliations` : driver envoie demande au owner | REQ-04 | 🔴 | Entrée créée en DB, notification push envoyée au owner |
| T-05 | Endpoint PATCH `/affiliations/:id/respond` : owner accepte ou refuse + notification driver | REQ-05 | 🔴 | Champ `accepted` mis à jour, notification reçue par driver |
| T-06 | Endpoint PATCH `/affiliations/:id/assign-moto` : assignation / retrait moto | REQ-06 | 🔴 | Champ `moto_assigned` mis à jour, réponse 200 |
| T-07 | Endpoint DELETE `/affiliations/:id` : fin d'affiliation + désassignation moto + notifications | REQ-07 | 🔴 | Relation supprimée, moto libérée, notifications envoyées |
| T-08 | Ajouter champs optionnels driver : `numero_plaque`, `numero_permis`, `numero_carte_id` + endpoint PATCH profil | REQ-08 | 🔴 | Champs persistés, non obligatoires à l'inscription |
| T-09 | Endpoint DELETE `/courses/:id` : annulation course (guard statut ≠ en cours) | REQ-09 | 🔴 | Course annulée ou erreur 409 si déjà en cours |
| T-10 | Audit Celery : supervision Flower + systemd watchdog, relance automatique workers | REQ-18 | 🔴 | Workers stables 24h, notifications sans interruption |

---

## Sprint 2 — Fonctionnalités hautes

| # | Tâche | Réf. | Priorité | Critère d'acceptation |
|---|-------|------|----------|-----------------------|
| T-11 | Intégration Flexpaie sandbox : Mobile Money + flux cash (signal driver → confirmation) | REQ-11 | 🔴 | Transaction test validée, reçu généré, notification driver reçue |
| T-12 | Backend livraison colis complet : pickup, acceptation, suivi, dépôt, confirmation, paiement | REQ-13 | 🔴 | Cycle complet fonctionnel, calqué sur logique courses |
| T-13 | OTP : implémenter génération + validation, bypass via `BYPASS_OTP=true` documenté | REQ-01 | 🔴 | Code généré, validé, expiré après délai, bypass clair en doc |
| T-14 | Reset mot de passe : token + expiration 15 min, envoi SMS ou email | REQ-02 | 🔴 | Token valide 15 min, nouveau mdp accepté, ancien invalide |
| T-15 | Endpoints GET revenus par rôle (admin, owner, driver) : journalier, mensuel, global | REQ-15 | 🔴 | Données correctes par rôle, aucune fuite inter-rôle |

---

## Sprint 3 — Fonctionnalités moyennes

| # | Tâche | Réf. | Priorité | Critère d'acceptation |
|---|-------|------|----------|-----------------------|
| T-16 | Rayon de scan motos dynamique : paramètre `?radius=` (défaut 500 m) | REQ-10 | 🟡 | Rayon personnalisable, résultats corrects |
| T-17 | Endpoint POST `/cotations` : note 1–5 + commentaire optionnel, post-paiement | REQ-12 | 🟡 | Note persistée, moyenne chauffeur recalculée |
| T-18 | Cron Celery beat archivage 48h + endpoints téléchargement CSV/PDF (admin) | REQ-14 | 🟡 | Fichier généré automatiquement, téléchargeable par admin |
| T-19 | Mise à jour documentation API complète : Swagger/Postman, nouveaux endpoints, bypasses | REQ-19 | 🟡 | Toutes routes documentées, collection Postman exportable |

---

## Sprint 4 — Fonctionnalités basses

| # | Tâche | Réf. | Priorité | Critère d'acceptation |
|---|-------|------|----------|-----------------------|
| T-20 | Système bonus chauffeur, réductions client, points fidélité, coupons | REQ-16 | 🟢 | Logique fonctionnelle, applicable à une course ou livraison |

---

## Dépendances critiques

- **T-01** (variables d'env) → prérequis absolu, à faire en premier
- **T-02** (table relation) → prérequis de T-03, T-04, T-05, T-06, T-07
- **T-10** (Celery stable) → prérequis de T-11 et T-12 pour les notifications
- **T-11** (Flexpaie) → prérequis de T-12 (livraison réutilise le même flux paiement)
- **T-17** (cotation) → à chaîner après T-11 dans le flux course/livraison

## Points d'attention

- **OTP** : implémenter le code complet même si Twilio sandbox ne fonctionne pas — bypass via variable d'env uniquement
- **Flexpaie** : tester sans fonds réels, garder la doc d'intégration à jour pour le switch production
- **Livraison colis** : réutiliser au maximum la logique existante des courses pour limiter la surface de code
- **Celery** : privilégier Flower + systemd watchdog plutôt qu'une refonte de la configuration
- **Git** : `.env` ne doit jamais être commité — vérifier `.gitignore`
