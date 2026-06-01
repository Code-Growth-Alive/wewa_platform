# Wewa Go — Tâches Backend (Phase de finalisation)

## Legend
- [CRITICAL] Critical / High
- [MEDIUM] Medium
- [LOW] Low

---

## Sprint 1 — Fondations critiques

---

### T-01 — Migrer les credentials vers variables d'environnement
**Réf.** REQ-17 | **Priorité** [CRITICAL]

**Description**  
Aucune credential ne doit rester en dur dans le code source. Toutes les clés sensibles doivent être lues depuis un fichier `.env` via la configuration de l'application.

**Explication (doc source)**  
> "Ajoutons l'utilisation des variables d'environnement pour permettre une manipulation directe des credentials."

Cela concerne : clé DB, secret JWT, clé Twilio, clé Flexpaie, clé Google Maps API. Le fichier `.env` ne doit jamais être commité — vérifier `.gitignore`.

**Critère d'acceptation**  
Aucune credential en clair dans le code source. Le projet démarre correctement à partir du seul fichier `.env`.

---

### T-02 — Créer la table `owner_driver_relation` + migration DB
**Réf.** REQ-04 | **Priorité** [CRITICAL]

**Description**  
Créer une nouvelle table relationnelle pour gérer le lien entre un owner et un driver, remplaçant l'ancienne logique de liaison directe.

**Explication (doc source)**  
> "Changement de la logique de liaison d'un driver et d'un owner, on procédera en créant une table relation entre owner et driver contenant : `accepted` (acceptation de l'affiliation par le owner), `moto_assigned` (pour la moto assignée). On ajoute la possibilité d'assigner ou pas une moto, la possibilité d'activer une notification après le choix de l'owner."

Champs minimum : `id`, `owner_id`, `driver_id`, `accepted` (bool), `moto_assigned` (FK moto nullable), `created_at`.

**Critère d'acceptation**  
Migration DB appliquée sans erreur. Table accessible via l'ORM. Ancienne logique de liaison désactivée ou migrée.

---

### T-03 — Endpoint GET `/owners/search?phone=`
**Réf.** REQ-03 | **Priorité** [CRITICAL]

**Description**  
API permettant à un driver de rechercher un owner par son numéro de téléphone pour lui envoyer une demande d'affiliation.

**Explication (doc source)**  
> "Recherche du propriétaire par son numéro de téléphone. Page (barre de recherche, liste des résultats, pas d'approximation, bouton envoyé affiliation). Ajouter une API GET capable de lister les owners en se basant sur le numéro de téléphone."

La recherche doit être **exacte** (pas de LIKE ou d'approximation). Retourner la liste des owners correspondants avec les infos nécessaires à l'affiliation.

**Critère d'acceptation**  
Retourne la liste des owners pour un numéro exact. Retourne 404 si aucun résultat. Aucune approximation dans la recherche.

---

### T-04 — Endpoint POST `/affiliations` : demande d'affiliation driver → owner
**Réf.** REQ-04 | **Priorité** [CRITICAL]

**Description**  
Permet à un driver d'envoyer une demande d'affiliation à un owner. Crée une entrée dans `owner_driver_relation` avec `accepted = false` en attente de réponse.

**Explication (doc source)**  
> "Logique métier changée, le driver envoie une demande d'affiliation au Proprio, ce dernier accepte ou refuse."  
> "La validation de compte est urgente pour faciliter l'implémentation de plusieurs autres côtés Mobile."

Une notification push doit être envoyée au owner à réception de la demande.

**Critère d'acceptation**  
Entrée créée en DB avec `accepted = false`. Notification push envoyée au owner. Doublon impossible (un driver ne peut pas envoyer deux demandes au même owner en attente).

---

### T-05 — Endpoint PATCH `/affiliations/:id/respond` : acceptation/refus par le owner
**Réf.** REQ-05 | **Priorité** [CRITICAL]

**Description**  
Permet au owner d'accepter ou de refuser une demande d'affiliation reçue d'un driver. Met à jour le champ `accepted` et notifie le driver.

**Explication (doc source)**  
> "La gestion du propriétaire, refus et acceptation de l'affiliation du motard, ainsi que l'assignation ou le retrait de la moto et mise à fin de l'affiliation."  
> "Acceptation / refus affiliation. Affectation moto au chauffeur. À revoir, en toute urgence."

**Critère d'acceptation**  
Champ `accepted` mis à jour en DB. Notification push envoyée au driver (accepté ou refusé). Guard : seul le owner concerné peut répondre.

---

### T-06 — Endpoint PATCH `/affiliations/:id/assign-moto` : assignation/retrait de moto
**Réf.** REQ-06 | **Priorité** [CRITICAL]

**Description**  
Permet au owner d'assigner une moto à un driver affilié, ou de la retirer. Mise à jour du champ `moto_assigned`.

**Explication (doc source)**  
> "On ajoute la possibilité d'assigner ou pas une moto. Affectation moto au chauffeur."  
> "Côté profil : voir moto. Ajout au profil bouton désaffilier."

Guard : l'affiliation doit être `accepted = true` avant d'assigner une moto.

**Critère d'acceptation**  
Champ `moto_assigned` mis à jour. Réponse 200 avec état courant. Impossible d'assigner une moto si affiliation non acceptée.

---

### T-07 — Endpoint DELETE `/affiliations/:id` : fin d'affiliation
**Réf.** REQ-07 | **Priorité** [CRITICAL]

**Description**  
Permet de mettre fin à une affiliation driver-owner. La moto est automatiquement désassignée et les deux parties sont notifiées.

**Explication (doc source)**  
> "La gestion du propriétaire, refus et acceptation de l'affiliation du motard, ainsi que l'assignation ou le retrait de la moto et mise à fin de l'affiliation."

**Critère d'acceptation**  
Relation supprimée ou marquée inactive. Champ `moto_assigned` remis à null. Notifications envoyées au driver et au owner.

---

### T-08 — Champs optionnels driver : plaque, permis, carte ID
**Réf.** REQ-08 | **Priorité** [CRITICAL]

**Description**  
Ajouter au modèle driver trois champs optionnels : numéro de plaque, numéro de permis, numéro de carte d'identité. Exposer un endpoint PATCH pour les mettre à jour depuis le profil mobile.

**Explication (doc source)**  
> "Upload permis & plaques. Ajout du n° permis et/ou du n° plaque. Les champs resteront optionnels."  
> "#Add_n°plaque #Add_n°permi, n°Card_id : optionnel"

**Critère d'acceptation**  
Champs présents en DB (nullable). Endpoint PATCH `/drivers/:id/profile` accepte et persiste ces champs. Non obligatoires à la création du compte.

---

### T-09 — Endpoint DELETE `/courses/:id` : annulation de course
**Réf.** REQ-09 | **Priorité** [CRITICAL]

**Description**  
Permet à un client d'annuler une course qu'il a créée, à condition qu'elle ne soit pas encore en cours.

**Explication (doc source)**  
> "Annulation des courses : un endpoint qui va aider l'utilisateur à supprimer une course déjà créée, pour lui permettre d'évoluer dans son développement."

Guard obligatoire : si la course est déjà acceptée ou en cours, retourner une erreur 409.

**Critère d'acceptation**  
Course annulée (supprimée ou statut `annulée`). Erreur 409 si statut incompatible. Seul le client créateur peut annuler.

---

### T-10 — Stabilisation Celery : supervision et relance automatique
**Réf.** REQ-18 | **Priorité** [CRITICAL]

**Description**  
Auditer la configuration Celery actuelle, mettre en place une supervision robuste pour éviter les arrêts inopinés des workers qui bloquent toutes les notifications.

**Explication (doc source)**  
> "Vérification et amélioration si nécessaire (Celery s'arrête n'importe quand)."

Mettre en place Flower pour le monitoring en temps réel + service systemd avec `Restart=always` pour relance automatique des workers. Ne pas refondre la configuration existante, seulement la stabiliser.

**Critère d'acceptation**  
Workers stables sur 24h sans arrêt. Dashboard Flower accessible. Notifications (courses, paiements, SOS) délivrées sans interruption.

---

## Sprint 2 — Fonctionnalités hautes

---

### T-11 — Intégration Flexpaie sandbox
**Réf.** REQ-11 | **Priorité** [HIGH]

**Description**  
Intégrer Flexpaie en mode sandbox pour gérer deux flux de paiement : Mobile Money (client paie directement) et Cash (client déclare payer cash, driver confirme réception).

**Explication (doc source)**  
> "Page de paiement [Client : valide le paiement (cash ou mobile money)], le montant de la course, le tel c'est en backend sur lequel on envoie, mode de paiement, si cash il envoie un signal au driver puis le driver confirme, sinon le client paie avec mobile money, affichage du reçu, et notification du côté du driver."  
> "Pointage de Flexpaie vers le bac à sable, tout en gardant la documentation permettant l'utilisation normale dès que cette phase de dev finie."

Garder la documentation d'intégration à jour pour le switch vers la production sans refonte.

**Critère d'acceptation**  
Transaction sandbox validée pour Mobile Money. Flux cash : signal envoyé au driver → driver confirme → reçu généré. Notification driver reçue dans les deux cas.

---

### T-12 — Backend livraison colis complet
**Réf.** REQ-13 | **Priorité** [HIGH]

**Description**  
Implémenter toute la logique backend pour le module livraison de colis, en suivant le même modèle d'états que les courses.

**Explication (doc source)**  
> "Logique : (Client set pickup and destination) → [Page Map, sélection de deux positions, lancement de la demande] → [Le motard accepte et arrive au pickup] → [Le chauffeur accepte la course et le client confirme] → [Le chauffeur roule à la destination et une fois arrivé confirme le dépôt] → [Signale le dépôt] → [Accepte le dépôt et paie la livraison]."  
> "N'était pas considérée, cependant actuellement on en fera aussi une urgence."  
> "Toute la logique est à implémenter en se référant à la logique des courses."

Endpoints à créer : création livraison, acceptation chauffeur, confirmation client, suivi temps réel, signal dépôt, confirmation dépôt, paiement livraison.

**Critère d'acceptation**  
Cycle complet fonctionnel de bout en bout. Notifications à chaque étape. Paiement via T-11 (Flexpaie). Calqué sur la logique courses existante.

---

### T-13 — OTP : génération, validation et bypass documenté
**Réf.** REQ-01 | **Priorité** [HIGH]

**Description**  
Implémenter le code OTP complet (génération, envoi SMS, validation, expiration) même si Twilio sandbox ne fonctionne pas. Activer un bypass contrôlé via variable d'env.

**Explication (doc source)**  
> "Vu l'insuffisance de l'API test de Twilio, nous allons implémenter le code et ne pas en tenir compte et laisser directement après login normal l'accès, tout en gardant bien de documenter cela dans la documentation globale du projet."  
> "Du côté Mobile l'OTP est essentiel pour optimiser la sécurité."

Le bypass (`BYPASS_OTP=true`) doit être explicitement documenté dans la doc globale et ne jamais être activé par défaut en production.

**Critère d'acceptation**  
Code OTP généré et envoyé via Twilio (ou alternatif). Validation et expiration fonctionnelles. Bypass activable via `.env` uniquement, documenté clairement.

---

### T-14 — Reset mot de passe par token
**Réf.** REQ-02 | **Priorité** [HIGH]

**Description**  
Implémenter le flux complet de récupération de mot de passe : génération d'un token signé, envoi par SMS ou email, validation du token, mise à jour du mot de passe, invalidation du token.

**Explication (doc source)**  
> "Récupération du mot de passe" — marqué X (non implémenté côté mobile).

**Critère d'acceptation**  
Token valide 15 min. Nouveau mot de passe accepté après validation. Ancien mot de passe et token invalides après utilisation.

---

### T-15 — Endpoints GET revenus par rôle
**Réf.** REQ-15 | **Priorité** [HIGH]

**Description**  
Exposer des endpoints de consultation des revenus filtrés par rôle : un admin voit tout, un owner voit ses motos/drivers, un driver voit ses propres revenus.

**Explication (doc source)**  
> "Suivi journalier, suivi quotidien, suivi mensuel. Consultation (chauffeur / propriétaire / admin) — marqué X (non réalisé)."  
> "Seulement côté mobile, le web pour l'admin et le proprio c'est encore non réalisé."

**Critère d'acceptation**  
Données correctes et filtrées par rôle. Aucune fuite de données inter-rôle. Filtres `?period=daily|monthly` fonctionnels.

---

## Sprint 3 — Fonctionnalités moyennes

---

### T-16 — Rayon de scan motos dynamique
**Réf.** REQ-10 | **Priorité** [MEDIUM]

**Description**  
Rendre configurable le rayon de recherche des motos disponibles autour du client. Paramètre `?radius=` en mètres, valeur par défaut 500 m.

**Explication (doc source)**  
> "Modification du scan des motos dans un rayon de 500 m ou bien rendre la fonction dynamique pouvant prendre une distance et s'adapter."

**Critère d'acceptation**  
Paramètre `?radius=` pris en compte. Défaut 500 m si absent. Résultats géographiquement corrects.

---

### T-17 — Endpoint POST `/cotations` : notation chauffeur
**Réf.** REQ-12 | **Priorité** [MEDIUM]

**Description**  
Permettre au client de noter le chauffeur après une course ou livraison. La notation est optionnelle (non bloquante pour le flux) et disponible après paiement.

**Explication (doc source)**  
> "Noter les chauffeurs. Page de cotation des chauffeurs & Page de Feedback dans profil. Après paiement une page non obligatoire. Rate de 1 à 5 et si possible un commentaire."

Recalculer la note moyenne du chauffeur à chaque nouvelle cotation.

**Critère d'acceptation**  
Note 1–5 persistée. Commentaire optionnel sauvegardé. Moyenne chauffeur recalculée. Non bloquant : le flux se termine même sans cotation.

---

### T-18 — Cron archivage 48h + exports CSV/PDF
**Réf.** REQ-14 | **Priorité** [MEDIUM]

**Description**  
Mettre en place une tâche Celery beat qui archive automatiquement les données importantes toutes les 48h, et exposer des endpoints de téléchargement pour l'admin.

**Explication (doc source)**  
> "Vérification de l'archivage et de l'historique pour permettre un système de sauvegarde des infos importantes chaque après 48h automatiquement et permettre le téléchargement de ces fichiers CSV."  
> "Côté Web, boutons d'exports. Export CSV. Export PDF (courses, paiements, SOS)."

**Critère d'acceptation**  
Tâche Celery beat déclenchée toutes les 48h. Fichiers CSV et PDF générés (courses, paiements, SOS). Endpoints de téléchargement accessibles uniquement à l'admin.

---

### T-19 — Mise à jour documentation API complète
**Réf.** REQ-19 | **Priorité** [MEDIUM]

**Description**  
Documenter tous les nouveaux endpoints créés lors de cette phase de finalisation dans Swagger et/ou Postman. Inclure les bypasses temporaires (OTP, Flexpaie sandbox) avec leur contexte.

**Explication (doc source)**  
> "Faire une bonne documentation."  
> "Une mise à jour globale des API tout en gardant le maximum possible la structure actuelle."  
> "Garder bien de documenter cela dans la documentation globale du projet."

**Critère d'acceptation**  
Toutes les routes documentées avec paramètres, réponses et codes d'erreur. Collection Postman exportable. Section dédiée aux bypasses et limitations connues (Twilio, Flexpaie sandbox).

---

## Sprint 4 — Fonctionnalités basses

---

### T-20 — Système bonus, fidélité et promotions
**Réf.** REQ-16 | **Priorité** [LOW]

**Description**  
Concevoir et implémenter un système de récompenses : bonus de performance pour les chauffeurs, réductions et coupons fidélité pour les clients.

**Explication (doc source)**  
> "Coter et donner des bonus aux chauffeurs, faire des promotions et des réductions aux clients, un système de points de fidélité."  
> "Bonus performance. Réductions. Coupons fidélité. Logique à revoir et à implémenter de nouveau."

La logique précédente est à revoir entièrement. Concevoir d'abord le modèle de données avant l'implémentation.

**Critère d'acceptation**  
Système bonus chauffeur fonctionnel (basé sur performances). Réductions et coupons applicables à une course ou livraison. Points fidélité accumulés et consultables par le client.

---

## Dépendances critiques

- **T-01** (variables d'env) → prérequis absolu, à faire en tout premier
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