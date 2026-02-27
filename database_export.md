# Contenu de la Base de Données - WeWa Platform

**Date d'export:** 27/02/2026 10:51:54  
**Total des enregistrements:** 1099

---

## Table des Matières

- [auth.permission](#auth_permission) (156 enregistrements)
- [contenttypes.contenttype](#contenttypes_contenttype) (39 enregistrements)
- [core.location](#core_location) (25 enregistrements)
- [core.rating](#core_rating) (6 enregistrements)
- [motorcycles.historicalmaintenance](#motorcycles_historicalmaintenance) (1 enregistrements)
- [motorcycles.historicalmotorcycle](#motorcycles_historicalmotorcycle) (15 enregistrements)
- [motorcycles.maintenance](#motorcycles_maintenance) (1 enregistrements)
- [motorcycles.motorcycle](#motorcycles_motorcycle) (15 enregistrements)
- [notifications.message](#notifications_message) (225 enregistrements)
- [notifications.notification](#notifications_notification) (225 enregistrements)
- [payments.historicalpayment](#payments_historicalpayment) (6 enregistrements)
- [payments.payment](#payments_payment) (6 enregistrements)
- [payments.pricingconfig](#payments_pricingconfig) (1 enregistrements)
- [payments.revenue](#payments_revenue) (6 enregistrements)
- [rides.delivery](#rides_delivery) (30 enregistrements)
- [rides.historicaldelivery](#rides_historicaldelivery) (30 enregistrements)
- [rides.historicalride](#rides_historicalride) (50 enregistrements)
- [rides.ride](#rides_ride) (50 enregistrements)
- [users.admin](#users_admin) (3 enregistrements)
- [users.customer](#users_customer) (20 enregistrements)
- [users.driver](#users_driver) (15 enregistrements)
- [users.historicalcustomer](#users_historicalcustomer) (20 enregistrements)
- [users.historicaldriver](#users_historicaldriver) (15 enregistrements)
- [users.historicalowner](#users_historicalowner) (5 enregistrements)
- [users.historicaluser](#users_historicaluser) (86 enregistrements)
- [users.owner](#users_owner) (5 enregistrements)
- [users.user](#users_user) (43 enregistrements)

---

## auth.permission

**Nombre d'enregistrements:** 156

| ID | name | content_type | codename |
|---|---|---|---|
| 1 | Can add log entry | 1 | add_logentry |
| 2 | Can change log entry | 1 | change_logentry |
| 3 | Can delete log entry | 1 | delete_logentry |
| 4 | Can view log entry | 1 | view_logentry |
| 5 | Can add permission | 2 | add_permission |
| 6 | Can change permission | 2 | change_permission |
| 7 | Can delete permission | 2 | delete_permission |
| 8 | Can view permission | 2 | view_permission |
| 9 | Can add group | 3 | add_group |
| 10 | Can change group | 3 | change_group |
| 11 | Can delete group | 3 | delete_group |
| 12 | Can view group | 3 | view_group |
| 13 | Can add content type | 4 | add_contenttype |
| 14 | Can change content type | 4 | change_contenttype |
| 15 | Can delete content type | 4 | delete_contenttype |
| 16 | Can view content type | 4 | view_contenttype |
| 17 | Can add session | 5 | add_session |
| 18 | Can change session | 5 | change_session |
| 19 | Can delete session | 5 | delete_session |
| 20 | Can view session | 5 | view_session |
| 21 | Can add crontab | 6 | add_crontabschedule |
| 22 | Can change crontab | 6 | change_crontabschedule |
| 23 | Can delete crontab | 6 | delete_crontabschedule |
| 24 | Can view crontab | 6 | view_crontabschedule |
| 25 | Can add interval | 7 | add_intervalschedule |
| 26 | Can change interval | 7 | change_intervalschedule |
| 27 | Can delete interval | 7 | delete_intervalschedule |
| 28 | Can view interval | 7 | view_intervalschedule |
| 29 | Can add periodic task | 8 | add_periodictask |
| 30 | Can change periodic task | 8 | change_periodictask |
| 31 | Can delete periodic task | 8 | delete_periodictask |
| 32 | Can view periodic task | 8 | view_periodictask |
| 33 | Can add periodic task track | 9 | add_periodictasks |
| 34 | Can change periodic task track | 9 | change_periodictasks |
| 35 | Can delete periodic task track | 9 | delete_periodictasks |
| 36 | Can view periodic task track | 9 | view_periodictasks |
| 37 | Can add solar event | 10 | add_solarschedule |
| 38 | Can change solar event | 10 | change_solarschedule |
| 39 | Can delete solar event | 10 | delete_solarschedule |
| 40 | Can view solar event | 10 | view_solarschedule |
| 41 | Can add clocked | 11 | add_clockedschedule |
| 42 | Can change clocked | 11 | change_clockedschedule |
| 43 | Can delete clocked | 11 | delete_clockedschedule |
| 44 | Can view clocked | 11 | view_clockedschedule |
| 45 | Can add user | 12 | add_user |
| 46 | Can change user | 12 | change_user |
| 47 | Can delete user | 12 | delete_user |
| 48 | Can view user | 12 | view_user |
| 49 | Can add admin | 13 | add_admin |
| 50 | Can change admin | 13 | change_admin |

*... et 106 autres enregistrements*

---

## contenttypes.contenttype

**Nombre d'enregistrements:** 39

| ID | app_label | model |
|---|---|---|
| 1 | admin | logentry |
| 2 | auth | permission |
| 3 | auth | group |
| 4 | contenttypes | contenttype |
| 5 | sessions | session |
| 6 | django_celery_beat | crontabschedule |
| 7 | django_celery_beat | intervalschedule |
| 8 | django_celery_beat | periodictask |
| 9 | django_celery_beat | periodictasks |
| 10 | django_celery_beat | solarschedule |
| 11 | django_celery_beat | clockedschedule |
| 12 | users | user |
| 13 | users | admin |
| 14 | users | customer |
| 15 | users | driver |
| 16 | users | owner |
| 17 | users | historicaluser |
| 18 | users | historicalcustomer |
| 19 | users | historicaldriver |
| 20 | users | historicalowner |
| 21 | rides | delivery |
| 22 | rides | ride |
| 23 | rides | historicaldelivery |
| 24 | rides | historicalride |
| 25 | payments | payment |
| 26 | payments | revenue |
| 27 | payments | pricingconfig |
| 28 | payments | historicalpayment |
| 29 | motorcycles | motorcycle |
| 30 | motorcycles | maintenance |
| 31 | motorcycles | historicalmaintenance |
| 32 | motorcycles | historicalmotorcycle |
| 33 | notifications | message |
| 34 | notifications | notification |
| 35 | notifications | sos |
| 36 | notifications | rating |
| 37 | core | location |
| 38 | core | promotion |
| 39 | core | rating |

---

## core.location

**Nombre d'enregistrements:** 25

| ID | latitude | longitude | address | created_at |
|---|---|---|---|---|
| 1 | -4.321700 | 15.307000 | Avenue de la Liberation, Gombe | 2026-02-23T18:36:49.336Z |
| 2 | -4.331000 | 15.317000 | Gombe Centre, Kinshasa | 2026-02-23T18:36:49.372Z |
| 3 | -4.341000 | 15.327000 | Marché Central, Kinshasa | 2026-02-23T18:36:49.401Z |
| 4 | -4.315000 | 15.295000 | Aéroport NDOLO, Barumbu | 2026-02-23T18:36:49.430Z |
| 5 | -4.350000 | 15.335000 | Université de Kinshasa, Lemba | 2026-02-23T18:36:49.459Z |
| 6 | -4.318000 | 15.312000 | Boulevard du 30 Juin, Gombe | 2026-02-23T18:36:49.488Z |
| 7 | -4.325000 | 15.322000 | Marché de la Liberté, Kalamu | 2026-02-23T18:36:49.517Z |
| 8 | -4.338000 | 15.308000 | Victoire, Ngaliema | 2026-02-23T18:36:49.545Z |
| 9 | -4.345000 | 15.285000 | Camp Luka, Ngaliema | 2026-02-23T18:36:49.605Z |
| 10 | -4.332000 | 15.338000 | Matonge, Kalamu | 2026-02-23T18:36:49.662Z |
| 11 | -4.328000 | 15.315000 | UPN, Place Victoire | 2026-02-23T18:36:49.691Z |
| 12 | -4.319000 | 15.305000 | Centre Ville, Gombe | 2026-02-23T18:36:49.720Z |
| 13 | -4.342000 | 15.319000 | Kintambo, Ngaliema | 2026-02-23T18:36:49.751Z |
| 14 | -4.355000 | 15.342000 | Campus Universitaire, Lemba | 2026-02-23T18:36:49.779Z |
| 15 | -4.316000 | 15.298000 | Lingwala, Centre | 2026-02-23T18:36:49.819Z |
| 16 | -4.329000 | 15.324000 | Yolo Sud, Kalamu | 2026-02-23T18:36:49.847Z |
| 17 | -4.337000 | 15.310000 | Binza Météo, Ngaliema | 2026-02-23T18:36:49.877Z |
| 18 | -4.348000 | 15.292000 | Université Protestante, Lemba | 2026-02-23T18:36:49.905Z |
| 19 | -4.321000 | 15.318000 | Royal, Gombe | 2026-02-23T18:36:49.934Z |
| 20 | -4.334000 | 15.309000 | Righini, Ngaliema | 2026-02-23T18:36:49.963Z |
| 21 | -4.340000 | 15.330000 | Sainte Thérèse, Kalamu | 2026-02-23T18:36:49.991Z |
| 22 | -4.327000 | 15.306000 | Socimat, Gombe | 2026-02-23T18:36:50.020Z |
| 23 | -4.352000 | 15.328000 | CPA, Lemba | 2026-02-23T18:36:50.049Z |
| 24 | -4.314000 | 15.302000 | Ambassade, Gombe | 2026-02-23T18:36:50.104Z |
| 25 | -4.346000 | 15.316000 | Salongo, Kalamu | 2026-02-23T18:36:50.133Z |

---

## core.rating

**Nombre d'enregistrements:** 6

| ID | rider | driver | ride | score | comment | created_at |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 4.00 | Excellent service! | 2026-02-23T18:37:14.321Z |
| 2 | 6 | 6 | 6 | 5.00 | Excellent service! | 2026-02-23T18:37:14.367Z |
| 3 | 11 | 11 | 11 | 5.00 | Très professionnel | 2026-02-23T18:37:14.401Z |
| 4 | 12 | 2 | 32 | 4.00 | Je recommande | 2026-02-23T18:37:14.435Z |
| 5 | 16 | 6 | 36 | 4.00 | Très professionnel | 2026-02-23T18:37:14.469Z |
| 6 | 18 | 8 | 38 | 4.00 | Conduite sécurisée | 2026-02-23T18:37:14.503Z |

---

## motorcycles.historicalmaintenance

**Nombre d'enregistrements:** 1

| ID | id | type | status | description | cost | scheduled_date | completed_date | mechanic_name | garage_name | notes | created_at | updated_at | motorcycle | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | ROUTINE | COMPLETED | Maintenance ROUTINE - KIN-001 | 33481.37 | 2026-02-22T23:00:00Z | null | null | Garage Central Kinshasa 1 | null | 2026-02-23T18:37:14.544Z | 2026-02-23T18:37:14.544Z | 1 | 2026-02-23T18:37:14.544Z | null | + | null |

---

## motorcycles.historicalmotorcycle

**Nombre d'enregistrements:** 15

| ID | id | plate_number | brand | color | is_self_owned | is_active | created_at | updated_at | owner | assigned_driver | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | KIN-001 | Honda | Vert | False | True | 2026-02-23T18:36:50.162Z | 2026-02-23T18:36:50.162Z | 1 | 1 | 2026-02-23T18:36:50.163Z | null | + | null |
| 2 | 2 | KIN-002 | TVS | Gris | False | True | 2026-02-23T18:36:50.222Z | 2026-02-23T18:36:50.222Z | 2 | 2 | 2026-02-23T18:36:50.222Z | null | + | null |
| 3 | 3 | KIN-003 | Kawasaki | Jaune | False | True | 2026-02-23T18:36:50.256Z | 2026-02-23T18:36:50.256Z | 3 | 3 | 2026-02-23T18:36:50.257Z | null | + | null |
| 4 | 4 | KIN-004 | Honda | Blanc | False | True | 2026-02-23T18:36:50.316Z | 2026-02-23T18:36:50.316Z | 4 | 4 | 2026-02-23T18:36:50.316Z | null | + | null |
| 5 | 5 | KIN-005 | TVS | Bleu | False | True | 2026-02-23T18:36:50.389Z | 2026-02-23T18:36:50.389Z | 5 | 5 | 2026-02-23T18:36:50.390Z | null | + | null |
| 6 | 6 | KIN-006 | TVS | Gris | False | True | 2026-02-23T18:36:50.424Z | 2026-02-23T18:36:50.424Z | 1 | 6 | 2026-02-23T18:36:50.424Z | null | + | null |
| 7 | 7 | KIN-007 | Kawasaki | Bleu | False | True | 2026-02-23T18:36:50.483Z | 2026-02-23T18:36:50.483Z | 2 | 7 | 2026-02-23T18:36:50.483Z | null | + | null |
| 8 | 8 | KIN-008 | Bajaj | Noir | False | True | 2026-02-23T18:36:50.516Z | 2026-02-23T18:36:50.516Z | 3 | 8 | 2026-02-23T18:36:50.516Z | null | + | null |
| 9 | 9 | KIN-009 | Kawasaki | Gris | False | True | 2026-02-23T18:36:50.550Z | 2026-02-23T18:36:50.550Z | 4 | 9 | 2026-02-23T18:36:50.550Z | null | + | null |
| 10 | 10 | KIN-010 | Kawasaki | Vert | False | True | 2026-02-23T18:36:50.583Z | 2026-02-23T18:36:50.583Z | 5 | 10 | 2026-02-23T18:36:50.584Z | null | + | null |
| 11 | 11 | KIN-011 | Bajaj | Rouge | False | True | 2026-02-23T18:36:50.617Z | 2026-02-23T18:36:50.617Z | 1 | 11 | 2026-02-23T18:36:50.617Z | null | + | null |
| 12 | 12 | KIN-012 | Bajaj | Gris | False | True | 2026-02-23T18:36:50.651Z | 2026-02-23T18:36:50.651Z | 2 | 12 | 2026-02-23T18:36:50.651Z | null | + | null |
| 13 | 13 | KIN-013 | Suzuki | Rouge | False | True | 2026-02-23T18:36:50.684Z | 2026-02-23T18:36:50.685Z | 3 | 13 | 2026-02-23T18:36:50.685Z | null | + | null |
| 14 | 14 | KIN-014 | Honda | Bleu | False | True | 2026-02-23T18:36:50.718Z | 2026-02-23T18:36:50.718Z | 4 | 14 | 2026-02-23T18:36:50.719Z | null | + | null |
| 15 | 15 | KIN-015 | Honda | Rouge | False | True | 2026-02-23T18:36:50.762Z | 2026-02-23T18:36:50.762Z | 5 | 15 | 2026-02-23T18:36:50.763Z | null | + | null |

---

## motorcycles.maintenance

**Nombre d'enregistrements:** 1

| ID | motorcycle | type | status | description | cost | scheduled_date | completed_date | mechanic_name | garage_name | notes | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | ROUTINE | COMPLETED | Maintenance ROUTINE - KIN-001 | 33481.37 | 2026-02-22T23:00:00Z | null | null | Garage Central Kinshasa 1 | null | 2026-02-23T18:37:14.544Z | 2026-02-23T18:37:14.544Z |

---

## motorcycles.motorcycle

**Nombre d'enregistrements:** 15

| ID | owner | assigned_driver | plate_number | brand | color | is_self_owned | is_active | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | KIN-001 | Honda | Vert | False | True | 2026-02-23T18:36:50.162Z | 2026-02-23T18:36:50.162Z |
| 2 | 2 | 2 | KIN-002 | TVS | Gris | False | True | 2026-02-23T18:36:50.222Z | 2026-02-23T18:36:50.222Z |
| 3 | 3 | 3 | KIN-003 | Kawasaki | Jaune | False | True | 2026-02-23T18:36:50.256Z | 2026-02-23T18:36:50.256Z |
| 4 | 4 | 4 | KIN-004 | Honda | Blanc | False | True | 2026-02-23T18:36:50.316Z | 2026-02-23T18:36:50.316Z |
| 5 | 5 | 5 | KIN-005 | TVS | Bleu | False | True | 2026-02-23T18:36:50.389Z | 2026-02-23T18:36:50.389Z |
| 6 | 1 | 6 | KIN-006 | TVS | Gris | False | True | 2026-02-23T18:36:50.424Z | 2026-02-23T18:36:50.424Z |
| 7 | 2 | 7 | KIN-007 | Kawasaki | Bleu | False | True | 2026-02-23T18:36:50.483Z | 2026-02-23T18:36:50.483Z |
| 8 | 3 | 8 | KIN-008 | Bajaj | Noir | False | True | 2026-02-23T18:36:50.516Z | 2026-02-23T18:36:50.516Z |
| 9 | 4 | 9 | KIN-009 | Kawasaki | Gris | False | True | 2026-02-23T18:36:50.550Z | 2026-02-23T18:36:50.550Z |
| 10 | 5 | 10 | KIN-010 | Kawasaki | Vert | False | True | 2026-02-23T18:36:50.583Z | 2026-02-23T18:36:50.583Z |
| 11 | 1 | 11 | KIN-011 | Bajaj | Rouge | False | True | 2026-02-23T18:36:50.617Z | 2026-02-23T18:36:50.617Z |
| 12 | 2 | 12 | KIN-012 | Bajaj | Gris | False | True | 2026-02-23T18:36:50.651Z | 2026-02-23T18:36:50.651Z |
| 13 | 3 | 13 | KIN-013 | Suzuki | Rouge | False | True | 2026-02-23T18:36:50.684Z | 2026-02-23T18:36:50.685Z |
| 14 | 4 | 14 | KIN-014 | Honda | Bleu | False | True | 2026-02-23T18:36:50.718Z | 2026-02-23T18:36:50.718Z |
| 15 | 5 | 15 | KIN-015 | Honda | Rouge | False | True | 2026-02-23T18:36:50.762Z | 2026-02-23T18:36:50.762Z |

---

## notifications.message

**Nombre d'enregistrements:** 225

| ID | sender | recipient | content | is_read | ride | sent_at | read_at |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 21 | Bonjour, je suis devant le bâtiment rouge. | False | null | 2026-02-21T18:24:57.297Z | null |
| 2 | 2 | 22 | J'arrive dans 2 minutes! | True | null | 2026-02-22T10:18:57.368Z | null |
| 3 | 3 | 23 | Pouvez-vous m'attendre 5 minutes? | False | null | 2026-02-22T15:19:57.438Z | null |
| 4 | 4 | 24 | Merci pour le service, c'était parfait! | True | null | 2026-02-23T03:30:57.520Z | null |
| 5 | 5 | 25 | Êtes-vous disponible pour une course maintenant? | True | null | 2026-02-22T08:25:57.590Z | null |
| 6 | 6 | 26 | Je suis en route, 10 minutes d'attente | True | null | 2026-02-23T02:09:57.675Z | null |
| 7 | 7 | 27 | Impossible de vous trouver, appelez-moi svp | False | null | 2026-02-23T01:12:57.746Z | null |
| 8 | 8 | 28 | Merci beaucoup! Bonne journée | False | null | 2026-02-22T05:40:57.816Z | null |
| 9 | 9 | 29 | Je serai là dans 5 minutes | False | null | 2026-02-22T03:19:57.885Z | null |
| 10 | 10 | 30 | Pouvez-vous venir me chercher maintenant? | True | null | 2026-02-23T09:36:57.956Z | null |
| 11 | 11 | 31 | Très bon chauffeur, je recommande! | True | null | 2026-02-23T03:08:58.026Z | null |
| 12 | 12 | 32 | La course s'est très bien passée | False | null | 2026-02-23T13:23:58.097Z | null |
| 13 | 13 | 33 | Désolé pour le retard, j'arrive | False | null | 2026-02-21T17:50:58.167Z | null |
| 14 | 14 | 34 | Je vous attends devant l'entrée principale | True | null | 2026-02-22T01:13:58.237Z | null |
| 15 | 15 | 35 | Service impeccable, merci! | False | null | 2026-02-23T04:04:58.307Z | null |
| 16 | 16 | 1 | Combien de temps encore? | False | null | 2026-02-23T05:57:58.379Z | null |
| 17 | 17 | 2 | Je suis là, où êtes-vous? | True | null | 2026-02-23T11:16:58.461Z | null |
| 18 | 18 | 3 | Parfait, à tout de suite! | True | null | 2026-02-23T01:35:58.532Z | null |
| 19 | 19 | 4 | Pouvez-vous m'appeler quand vous arrivez? | False | null | 2026-02-23T02:19:58.604Z | null |
| 20 | 20 | 5 | Excellent service, 5 étoiles! | False | null | 2026-02-23T03:01:58.673Z | null |
| 21 | 21 | 6 | Je vous vois, je sors maintenant | False | null | 2026-02-22T19:53:58.749Z | null |
| 22 | 22 | 7 | Merci pour votre patience | False | null | 2026-02-22T05:27:58.820Z | null |
| 23 | 23 | 8 | Course rapide et agréable | True | null | 2026-02-23T05:52:58.893Z | null |
| 24 | 24 | 9 | Je recommande ce chauffeur | True | null | 2026-02-22T01:59:58.964Z | null |
| 25 | 25 | 10 | À bientôt pour une prochaine course! | True | null | 2026-02-22T05:09:59.035Z | null |
| 26 | 26 | 11 | Bonjour, je suis devant le bâtiment rouge. | False | null | 2026-02-22T12:44:59.106Z | null |
| 27 | 27 | 12 | J'arrive dans 2 minutes! | True | null | 2026-02-23T09:30:59.177Z | null |
| 28 | 28 | 13 | Pouvez-vous m'attendre 5 minutes? | True | null | 2026-02-23T11:23:59.247Z | null |
| 29 | 29 | 14 | Merci pour le service, c'était parfait! | True | null | 2026-02-22T06:53:59.318Z | null |
| 30 | 30 | 15 | Êtes-vous disponible pour une course maintenant? | False | null | 2026-02-23T12:48:59.399Z | null |
| 31 | 31 | 16 | Je suis en route, 10 minutes d'attente | False | null | 2026-02-22T00:01:59.470Z | null |
| 32 | 32 | 17 | Impossible de vous trouver, appelez-moi svp | False | null | 2026-02-23T00:40:59.543Z | null |
| 33 | 33 | 18 | Merci beaucoup! Bonne journée | False | null | 2026-02-22T14:41:59.613Z | null |
| 34 | 34 | 19 | Je serai là dans 5 minutes | False | null | 2026-02-21T18:24:59.685Z | null |
| 35 | 35 | 20 | Pouvez-vous venir me chercher maintenant? | True | null | 2026-02-23T13:34:59.757Z | null |
| 36 | 1 | 21 | Très bon chauffeur, je recommande! | False | null | 2026-02-22T07:20:59.827Z | null |
| 37 | 2 | 22 | La course s'est très bien passée | False | null | 2026-02-22T13:19:59.899Z | null |
| 38 | 3 | 23 | Désolé pour le retard, j'arrive | False | null | 2026-02-23T07:47:59.970Z | null |
| 39 | 4 | 24 | Je vous attends devant l'entrée principale | False | null | 2026-02-21T20:09:00.041Z | null |
| 40 | 5 | 25 | Service impeccable, merci! | False | null | 2026-02-22T03:53:00.126Z | null |
| 41 | 6 | 26 | Combien de temps encore? | False | null | 2026-02-22T02:32:00.211Z | null |
| 42 | 7 | 27 | Je suis là, où êtes-vous? | True | null | 2026-02-23T00:55:00.281Z | null |
| 43 | 8 | 28 | Parfait, à tout de suite! | False | null | 2026-02-22T17:52:00.368Z | null |
| 44 | 9 | 29 | Pouvez-vous m'appeler quand vous arrivez? | True | null | 2026-02-22T21:41:00.438Z | null |
| 45 | 10 | 30 | Excellent service, 5 étoiles! | True | null | 2026-02-22T17:24:00.519Z | null |
| 46 | 11 | 31 | Je vous vois, je sors maintenant | False | null | 2026-02-21T18:44:00.589Z | null |
| 47 | 12 | 32 | Merci pour votre patience | True | null | 2026-02-22T04:09:00.659Z | null |
| 48 | 13 | 33 | Course rapide et agréable | True | null | 2026-02-21T20:11:00.730Z | null |
| 49 | 14 | 34 | Je recommande ce chauffeur | True | null | 2026-02-22T02:49:00.800Z | null |
| 50 | 15 | 35 | À bientôt pour une prochaine course! | False | null | 2026-02-23T09:18:00.870Z | null |

*... et 175 autres enregistrements*

---

## notifications.notification

**Nombre d'enregistrements:** 225

| ID | user | type | title | message | is_read | sent_at | read_at | ride | delivery | created_at |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 21 | NEW_MESSAGE | 💬 Nouveau message de Customer1 | Customer1 vous a envoyé un message: "Bonjour, j... | False | 2026-02-23T18:36:57.330Z | null | null | null | 2026-02-23T18:36:57.330Z |
| 2 | 22 | NEW_MESSAGE | 💬 Nouveau message de Customer2 | Customer2 vous a envoyé un message: "J'arrive d... | False | 2026-02-23T18:36:57.401Z | null | null | null | 2026-02-23T18:36:57.401Z |
| 3 | 23 | NEW_MESSAGE | 💬 Nouveau message de Customer3 | Customer3 vous a envoyé un message: "Pouvez-vou... | False | 2026-02-23T18:36:57.472Z | null | null | null | 2026-02-23T18:36:57.472Z |
| 4 | 24 | NEW_MESSAGE | 💬 Nouveau message de Customer4 | Customer4 vous a envoyé un message: "Merci pour... | False | 2026-02-23T18:36:57.553Z | null | null | null | 2026-02-23T18:36:57.553Z |
| 5 | 25 | NEW_MESSAGE | 💬 Nouveau message de Customer5 | Customer5 vous a envoyé un message: "Êtes-vous ... | False | 2026-02-23T18:36:57.627Z | null | null | null | 2026-02-23T18:36:57.627Z |
| 6 | 26 | NEW_MESSAGE | 💬 Nouveau message de Customer6 | Customer6 vous a envoyé un message: "Je suis en... | False | 2026-02-23T18:36:57.708Z | null | null | null | 2026-02-23T18:36:57.709Z |
| 7 | 27 | NEW_MESSAGE | 💬 Nouveau message de Customer7 | Customer7 vous a envoyé un message: "Impossible... | False | 2026-02-23T18:36:57.779Z | null | null | null | 2026-02-23T18:36:57.779Z |
| 8 | 28 | NEW_MESSAGE | 💬 Nouveau message de Customer8 | Customer8 vous a envoyé un message: "Merci beau... | False | 2026-02-23T18:36:57.848Z | null | null | null | 2026-02-23T18:36:57.848Z |
| 9 | 29 | NEW_MESSAGE | 💬 Nouveau message de Customer9 | Customer9 vous a envoyé un message: "Je serai l... | False | 2026-02-23T18:36:57.918Z | null | null | null | 2026-02-23T18:36:57.918Z |
| 10 | 30 | NEW_MESSAGE | 💬 Nouveau message de Customer10 | Customer10 vous a envoyé un message: "Pouvez-vo... | False | 2026-02-23T18:36:57.989Z | null | null | null | 2026-02-23T18:36:57.989Z |
| 11 | 31 | NEW_MESSAGE | 💬 Nouveau message de Customer11 | Customer11 vous a envoyé un message: "Très bon ... | False | 2026-02-23T18:36:58.059Z | null | null | null | 2026-02-23T18:36:58.059Z |
| 12 | 32 | NEW_MESSAGE | 💬 Nouveau message de Customer12 | Customer12 vous a envoyé un message: "La course... | False | 2026-02-23T18:36:58.130Z | null | null | null | 2026-02-23T18:36:58.130Z |
| 13 | 33 | NEW_MESSAGE | 💬 Nouveau message de Customer13 | Customer13 vous a envoyé un message: "Désolé po... | False | 2026-02-23T18:36:58.200Z | null | null | null | 2026-02-23T18:36:58.200Z |
| 14 | 34 | NEW_MESSAGE | 💬 Nouveau message de Customer14 | Customer14 vous a envoyé un message: "Je vous a... | False | 2026-02-23T18:36:58.270Z | null | null | null | 2026-02-23T18:36:58.270Z |
| 15 | 35 | NEW_MESSAGE | 💬 Nouveau message de Customer15 | Customer15 vous a envoyé un message: "Service i... | False | 2026-02-23T18:36:58.341Z | null | null | null | 2026-02-23T18:36:58.341Z |
| 16 | 1 | NEW_MESSAGE | 💬 Nouveau message de Customer16 | Customer16 vous a envoyé un message: "Combien d... | False | 2026-02-23T18:36:58.412Z | null | null | null | 2026-02-23T18:36:58.412Z |
| 17 | 2 | NEW_MESSAGE | 💬 Nouveau message de Customer17 | Customer17 vous a envoyé un message: "Je suis l... | False | 2026-02-23T18:36:58.494Z | null | null | null | 2026-02-23T18:36:58.494Z |
| 18 | 3 | NEW_MESSAGE | 💬 Nouveau message de Customer18 | Customer18 vous a envoyé un message: "Parfait, ... | False | 2026-02-23T18:36:58.566Z | null | null | null | 2026-02-23T18:36:58.566Z |
| 19 | 4 | NEW_MESSAGE | 💬 Nouveau message de Customer19 | Customer19 vous a envoyé un message: "Pouvez-vo... | False | 2026-02-23T18:36:58.637Z | null | null | null | 2026-02-23T18:36:58.637Z |
| 20 | 5 | NEW_MESSAGE | 💬 Nouveau message de Customer20 | Customer20 vous a envoyé un message: "Excellent... | False | 2026-02-23T18:36:58.712Z | null | null | null | 2026-02-23T18:36:58.712Z |
| 21 | 6 | NEW_MESSAGE | 💬 Nouveau message de Driver1 | Driver1 vous a envoyé un message: "Je vous vois... | False | 2026-02-23T18:36:58.782Z | null | null | null | 2026-02-23T18:36:58.782Z |
| 22 | 7 | NEW_MESSAGE | 💬 Nouveau message de Driver2 | Driver2 vous a envoyé un message: "Merci pour v... | False | 2026-02-23T18:36:58.854Z | null | null | null | 2026-02-23T18:36:58.854Z |
| 23 | 8 | NEW_MESSAGE | 💬 Nouveau message de Driver3 | Driver3 vous a envoyé un message: "Course rapid... | False | 2026-02-23T18:36:58.926Z | null | null | null | 2026-02-23T18:36:58.926Z |
| 24 | 9 | NEW_MESSAGE | 💬 Nouveau message de Driver4 | Driver4 vous a envoyé un message: "Je recommand... | False | 2026-02-23T18:36:58.997Z | null | null | null | 2026-02-23T18:36:58.998Z |
| 25 | 10 | NEW_MESSAGE | 💬 Nouveau message de Driver5 | Driver5 vous a envoyé un message: "À bientôt po... | False | 2026-02-23T18:36:59.068Z | null | null | null | 2026-02-23T18:36:59.068Z |
| 26 | 11 | NEW_MESSAGE | 💬 Nouveau message de Driver6 | Driver6 vous a envoyé un message: "Bonjour, je ... | False | 2026-02-23T18:36:59.139Z | null | null | null | 2026-02-23T18:36:59.139Z |
| 27 | 12 | NEW_MESSAGE | 💬 Nouveau message de Driver7 | Driver7 vous a envoyé un message: "J'arrive dan... | False | 2026-02-23T18:36:59.210Z | null | null | null | 2026-02-23T18:36:59.210Z |
| 28 | 13 | NEW_MESSAGE | 💬 Nouveau message de Driver8 | Driver8 vous a envoyé un message: "Pouvez-vous ... | False | 2026-02-23T18:36:59.280Z | null | null | null | 2026-02-23T18:36:59.280Z |
| 29 | 14 | NEW_MESSAGE | 💬 Nouveau message de Driver9 | Driver9 vous a envoyé un message: "Merci pour l... | False | 2026-02-23T18:36:59.361Z | null | null | null | 2026-02-23T18:36:59.361Z |
| 30 | 15 | NEW_MESSAGE | 💬 Nouveau message de Driver10 | Driver10 vous a envoyé un message: "Êtes-vous d... | False | 2026-02-23T18:36:59.432Z | null | null | null | 2026-02-23T18:36:59.432Z |
| 31 | 16 | NEW_MESSAGE | 💬 Nouveau message de Driver11 | Driver11 vous a envoyé un message: "Je suis en ... | False | 2026-02-23T18:36:59.506Z | null | null | null | 2026-02-23T18:36:59.506Z |
| 32 | 17 | NEW_MESSAGE | 💬 Nouveau message de Driver12 | Driver12 vous a envoyé un message: "Impossible ... | False | 2026-02-23T18:36:59.576Z | null | null | null | 2026-02-23T18:36:59.576Z |
| 33 | 18 | NEW_MESSAGE | 💬 Nouveau message de Driver13 | Driver13 vous a envoyé un message: "Merci beauc... | False | 2026-02-23T18:36:59.647Z | null | null | null | 2026-02-23T18:36:59.647Z |
| 34 | 19 | NEW_MESSAGE | 💬 Nouveau message de Driver14 | Driver14 vous a envoyé un message: "Je serai là... | False | 2026-02-23T18:36:59.718Z | null | null | null | 2026-02-23T18:36:59.718Z |
| 35 | 20 | NEW_MESSAGE | 💬 Nouveau message de Driver15 | Driver15 vous a envoyé un message: "Pouvez-vous... | False | 2026-02-23T18:36:59.790Z | null | null | null | 2026-02-23T18:36:59.790Z |
| 36 | 21 | NEW_MESSAGE | 💬 Nouveau message de Customer1 | Customer1 vous a envoyé un message: "Très bon c... | False | 2026-02-23T18:36:59.861Z | null | null | null | 2026-02-23T18:36:59.861Z |
| 37 | 22 | NEW_MESSAGE | 💬 Nouveau message de Customer2 | Customer2 vous a envoyé un message: "La course ... | False | 2026-02-23T18:36:59.932Z | null | null | null | 2026-02-23T18:36:59.932Z |
| 38 | 23 | NEW_MESSAGE | 💬 Nouveau message de Customer3 | Customer3 vous a envoyé un message: "Désolé pou... | False | 2026-02-23T18:37:00.003Z | null | null | null | 2026-02-23T18:37:00.003Z |
| 39 | 24 | NEW_MESSAGE | 💬 Nouveau message de Customer4 | Customer4 vous a envoyé un message: "Je vous at... | False | 2026-02-23T18:37:00.076Z | null | null | null | 2026-02-23T18:37:00.076Z |
| 40 | 25 | NEW_MESSAGE | 💬 Nouveau message de Customer5 | Customer5 vous a envoyé un message: "Service im... | False | 2026-02-23T18:37:00.160Z | null | null | null | 2026-02-23T18:37:00.161Z |
| 41 | 26 | NEW_MESSAGE | 💬 Nouveau message de Customer6 | Customer6 vous a envoyé un message: "Combien de... | False | 2026-02-23T18:37:00.244Z | null | null | null | 2026-02-23T18:37:00.244Z |
| 42 | 27 | NEW_MESSAGE | 💬 Nouveau message de Customer7 | Customer7 vous a envoyé un message: "Je suis là... | False | 2026-02-23T18:37:00.330Z | null | null | null | 2026-02-23T18:37:00.330Z |
| 43 | 28 | NEW_MESSAGE | 💬 Nouveau message de Customer8 | Customer8 vous a envoyé un message: "Parfait, à... | False | 2026-02-23T18:37:00.401Z | null | null | null | 2026-02-23T18:37:00.401Z |
| 44 | 29 | NEW_MESSAGE | 💬 Nouveau message de Customer9 | Customer9 vous a envoyé un message: "Pouvez-vou... | False | 2026-02-23T18:37:00.470Z | null | null | null | 2026-02-23T18:37:00.470Z |
| 45 | 30 | NEW_MESSAGE | 💬 Nouveau message de Customer10 | Customer10 vous a envoyé un message: "Excellent... | False | 2026-02-23T18:37:00.551Z | null | null | null | 2026-02-23T18:37:00.551Z |
| 46 | 31 | NEW_MESSAGE | 💬 Nouveau message de Customer11 | Customer11 vous a envoyé un message: "Je vous v... | False | 2026-02-23T18:37:00.622Z | null | null | null | 2026-02-23T18:37:00.622Z |
| 47 | 32 | NEW_MESSAGE | 💬 Nouveau message de Customer12 | Customer12 vous a envoyé un message: "Merci pou... | False | 2026-02-23T18:37:00.693Z | null | null | null | 2026-02-23T18:37:00.693Z |
| 48 | 33 | NEW_MESSAGE | 💬 Nouveau message de Customer13 | Customer13 vous a envoyé un message: "Course ra... | False | 2026-02-23T18:37:00.763Z | null | null | null | 2026-02-23T18:37:00.763Z |
| 49 | 34 | NEW_MESSAGE | 💬 Nouveau message de Customer14 | Customer14 vous a envoyé un message: "Je recomm... | False | 2026-02-23T18:37:00.833Z | null | null | null | 2026-02-23T18:37:00.833Z |
| 50 | 35 | NEW_MESSAGE | 💬 Nouveau message de Customer15 | Customer15 vous a envoyé un message: "À bientôt... | False | 2026-02-23T18:37:00.904Z | null | null | null | 2026-02-23T18:37:00.904Z |

*... et 175 autres enregistrements*

---

## payments.historicalpayment

**Nombre d'enregistrements:** 6

| ID | id | amount | method | status | transaction_id | payment_date | discount_amount | created_at | updated_at | ride | delivery | promotion | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2752.76 | CASH | COMPLETED | TXN000001 | null | 0.00 | 2026-02-23T18:36:56.703Z | 2026-02-23T18:36:56.704Z | 1 | null | null | 2026-02-23T18:36:56.704Z | null | + | null |
| 2 | 2 | 8165.50 | MOBILE_MONEY | COMPLETED | TXN000006 | null | 0.00 | 2026-02-23T18:36:57.004Z | 2026-02-23T18:36:57.004Z | 6 | null | null | 2026-02-23T18:36:57.005Z | null | + | null |
| 3 | 3 | 4851.76 | CARD | COMPLETED | TXN000011 | null | 0.00 | 2026-02-23T18:36:57.070Z | 2026-02-23T18:36:57.070Z | 11 | null | null | 2026-02-23T18:36:57.070Z | null | + | null |
| 4 | 4 | 5647.31 | WALLET | COMPLETED | TXN000032 | null | 0.00 | 2026-02-23T18:36:57.128Z | 2026-02-23T18:36:57.128Z | 32 | null | null | 2026-02-23T18:36:57.129Z | null | + | null |
| 5 | 5 | 3812.51 | CASH | COMPLETED | TXN000036 | null | 0.00 | 2026-02-23T18:36:57.188Z | 2026-02-23T18:36:57.188Z | 36 | null | null | 2026-02-23T18:36:57.188Z | null | + | null |
| 6 | 6 | 3243.01 | MOBILE_MONEY | COMPLETED | TXN000038 | null | 0.00 | 2026-02-23T18:36:57.237Z | 2026-02-23T18:36:57.238Z | 38 | null | null | 2026-02-23T18:36:57.238Z | null | + | null |

---

## payments.payment

**Nombre d'enregistrements:** 6

| ID | ride | delivery | amount | method | status | transaction_id | payment_date | promotion | discount_amount | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | null | 2752.76 | CASH | COMPLETED | TXN000001 | null | null | 0.00 | 2026-02-23T18:36:56.703Z | 2026-02-23T18:36:56.704Z |
| 2 | 6 | null | 8165.50 | MOBILE_MONEY | COMPLETED | TXN000006 | null | null | 0.00 | 2026-02-23T18:36:57.004Z | 2026-02-23T18:36:57.004Z |
| 3 | 11 | null | 4851.76 | CARD | COMPLETED | TXN000011 | null | null | 0.00 | 2026-02-23T18:36:57.070Z | 2026-02-23T18:36:57.070Z |
| 4 | 32 | null | 5647.31 | WALLET | COMPLETED | TXN000032 | null | null | 0.00 | 2026-02-23T18:36:57.128Z | 2026-02-23T18:36:57.128Z |
| 5 | 36 | null | 3812.51 | CASH | COMPLETED | TXN000036 | null | null | 0.00 | 2026-02-23T18:36:57.188Z | 2026-02-23T18:36:57.188Z |
| 6 | 38 | null | 3243.01 | MOBILE_MONEY | COMPLETED | TXN000038 | null | null | 0.00 | 2026-02-23T18:36:57.237Z | 2026-02-23T18:36:57.238Z |

---

## payments.pricingconfig

**Nombre d'enregistrements:** 1

| ID | base_fare | price_per_km | price_per_min | surge_cap_multiplier | fuel_cost_per_km | time_cost_per_min | average_speed_kmh | margin_tier_1_3_km | margin_tier_4_6_km | margin_tier_7_10_km | margin_tier_11_15_km | margin_tier_16_plus_km | traffic_light | traffic_normal | traffic_moderate | traffic_heavy | traffic_peak | demand_low | demand_normal | demand_medium | demand_high | demand_surge | driver_revenue_percentage | owner_revenue_percentage | platform_revenue_percentage | is_active | name | description | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2000.00 | 500.00 | 100.00 | 1.15 | 70.00 | 21.00 | 25.00 | 0.10 | 0.15 | 0.20 | 0.25 | 0.28 | 1.00 | 1.15 | 1.25 | 1.35 | 1.40 | 0.90 | 1.00 | 1.15 | 1.30 | 1.50 | 75.00 | 15.00 | 10.00 | True | Configuration Standard | null | 2026-02-23T18:36:50.797Z | 2026-02-23T18:36:50.798Z |

---

## payments.revenue

**Nombre d'enregistrements:** 6

| ID | payment | driver | owner | driver_amount | owner_amount | platform_amount | driver_percentage | owner_percentage | platform_percentage | amount | period | type | ride | delivery | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | null | 2064.57 | 412.91 | 275.28 | 75.00 | 15.00 | 10.00 | 2752.76 | 2026-02-23 | RIDE | 1 | null | 2026-02-23T18:36:56.707Z | 2026-02-23T18:36:56.707Z |
| 2 | 2 | 6 | null | 6124.12 | 1224.82 | 816.55 | 75.00 | 15.00 | 10.00 | 8165.50 | 2026-02-23 | RIDE | 6 | null | 2026-02-23T18:36:57.008Z | 2026-02-23T18:36:57.008Z |
| 3 | 3 | 11 | null | 3638.82 | 727.76 | 485.18 | 75.00 | 15.00 | 10.00 | 4851.76 | 2026-02-23 | RIDE | 11 | null | 2026-02-23T18:36:57.072Z | 2026-02-23T18:36:57.072Z |
| 4 | 4 | 2 | null | 4235.48 | 847.10 | 564.73 | 75.00 | 15.00 | 10.00 | 5647.31 | 2026-02-23 | RIDE | 32 | null | 2026-02-23T18:36:57.130Z | 2026-02-23T18:36:57.131Z |
| 5 | 5 | 6 | null | 2859.38 | 571.88 | 381.25 | 75.00 | 15.00 | 10.00 | 3812.51 | 2026-02-23 | RIDE | 36 | null | 2026-02-23T18:36:57.190Z | 2026-02-23T18:36:57.190Z |
| 6 | 6 | 8 | null | 2432.26 | 486.45 | 324.30 | 75.00 | 15.00 | 10.00 | 3243.01 | 2026-02-23 | RIDE | 38 | null | 2026-02-23T18:36:57.239Z | 2026-02-23T18:36:57.239Z |

---

## rides.delivery

**Nombre d'enregistrements:** 30

| ID | customer | driver | pickup_point | delivery_point | cost | distance | order_time | accepted_time | pickup_time | delivery_time | estimated_delivery_time | status | package_description | recipient_name | recipient_phone | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 7 | 5034.41 | 19.78 | 2026-02-23T18:36:54.558Z | null | null | null | null | DELIVERED | Documents - Livraison #1 | Marie Tshiala | +243987200074 | 2026-02-23T18:36:54.558Z | 2026-02-23T18:36:54.558Z |
| 2 | 2 | 2 | 2 | 6 | 10940.32 | 8.94 | 2026-02-23T18:36:54.629Z | null | null | null | null | IN_TRANSIT | Documents - Livraison #2 | Marie Tshiala | +243983722155 | 2026-02-23T18:36:54.629Z | 2026-02-23T18:36:54.629Z |
| 3 | 3 | 3 | 3 | 10 | 11311.73 | 6.81 | 2026-02-23T18:36:54.701Z | null | null | null | null | PICKED_UP | Médicaments - Livraison #3 | Pierre Kabila | +243982141077 | 2026-02-23T18:36:54.702Z | 2026-02-23T18:36:54.702Z |
| 4 | 4 | null | 4 | 6 | 11304.83 | 29.66 | 2026-02-23T18:36:54.774Z | null | null | null | null | PENDING | Nourriture - Livraison #4 | Pierre Kabila | +243971728622 | 2026-02-23T18:36:54.774Z | 2026-02-23T18:36:54.775Z |
| 5 | 5 | null | 5 | 13 | 4935.73 | 21.40 | 2026-02-23T18:36:54.848Z | null | null | null | null | CANCELLED | Colis divers - Livraison #5 | Marie Tshiala | +243997841099 | 2026-02-23T18:36:54.848Z | 2026-02-23T18:36:54.848Z |
| 6 | 6 | 6 | 6 | 9 | 3997.25 | 3.03 | 2026-02-23T18:36:54.919Z | null | null | null | null | DELIVERED | Documents - Livraison #6 | Pierre Kabila | +243971190771 | 2026-02-23T18:36:54.919Z | 2026-02-23T18:36:54.920Z |
| 7 | 7 | 7 | 7 | 14 | 3381.29 | 23.02 | 2026-02-23T18:36:54.993Z | null | null | null | null | PICKED_UP | Documents - Livraison #7 | Marie Tshiala | +243979757132 | 2026-02-23T18:36:54.993Z | 2026-02-23T18:36:54.993Z |
| 8 | 8 | null | 8 | 10 | 3203.56 | 19.16 | 2026-02-23T18:36:55.067Z | null | null | null | null | PENDING | Nourriture - Livraison #8 | Marie Tshiala | +243991228014 | 2026-02-23T18:36:55.067Z | 2026-02-23T18:36:55.068Z |
| 9 | 9 | null | 9 | 15 | 5797.29 | 16.72 | 2026-02-23T18:36:55.138Z | null | null | null | null | PENDING | Vêtements - Livraison #9 | Pierre Kabila | +243979879312 | 2026-02-23T18:36:55.138Z | 2026-02-23T18:36:55.138Z |
| 10 | 10 | 10 | 10 | 17 | 3543.10 | 13.55 | 2026-02-23T18:36:55.210Z | null | null | null | null | IN_TRANSIT | Colis divers - Livraison #10 | Pierre Kabila | +243997325538 | 2026-02-23T18:36:55.210Z | 2026-02-23T18:36:55.210Z |
| 11 | 11 | null | 11 | 13 | 9114.13 | 11.26 | 2026-02-23T18:36:55.288Z | null | null | null | null | CANCELLED | Électronique - Livraison #11 | Jean Mukendi | +243975599394 | 2026-02-23T18:36:55.288Z | 2026-02-23T18:36:55.288Z |
| 12 | 12 | 12 | 12 | 16 | 11165.61 | 14.94 | 2026-02-23T18:36:55.359Z | null | null | null | null | DELIVERED | Vêtements - Livraison #12 | David Mbuyi | +243976170507 | 2026-02-23T18:36:55.359Z | 2026-02-23T18:36:55.359Z |
| 13 | 13 | null | 13 | 16 | 6867.91 | 18.79 | 2026-02-23T18:36:55.439Z | null | null | null | null | CANCELLED | Documents - Livraison #13 | Grace Nsimba | +243978327778 | 2026-02-23T18:36:55.439Z | 2026-02-23T18:36:55.439Z |
| 14 | 14 | null | 14 | 17 | 10015.31 | 3.01 | 2026-02-23T18:36:55.510Z | null | null | null | null | PENDING | Médicaments - Livraison #14 | Sarah Kalala | +243981756119 | 2026-02-23T18:36:55.510Z | 2026-02-23T18:36:55.510Z |
| 15 | 15 | 15 | 15 | 20 | 4230.06 | 23.90 | 2026-02-23T18:36:55.576Z | null | null | null | null | IN_TRANSIT | Électronique - Livraison #15 | David Mbuyi | +243999127465 | 2026-02-23T18:36:55.576Z | 2026-02-23T18:36:55.576Z |
| 16 | 16 | 1 | 16 | 18 | 5247.72 | 19.84 | 2026-02-23T18:36:55.637Z | null | null | null | null | PICKED_UP | Colis divers - Livraison #16 | Pierre Kabila | +243997998356 | 2026-02-23T18:36:55.637Z | 2026-02-23T18:36:55.637Z |
| 17 | 17 | 2 | 17 | 20 | 8624.08 | 29.61 | 2026-02-23T18:36:55.704Z | null | null | null | null | IN_TRANSIT | Documents - Livraison #17 | Jean Mukendi | +243987848905 | 2026-02-23T18:36:55.704Z | 2026-02-23T18:36:55.704Z |
| 18 | 18 | null | 18 | 24 | 9228.90 | 15.41 | 2026-02-23T18:36:55.775Z | null | null | null | null | CANCELLED | Nourriture - Livraison #18 | Jean Mukendi | +243974808245 | 2026-02-23T18:36:55.775Z | 2026-02-23T18:36:55.775Z |
| 19 | 19 | 4 | 19 | 2 | 3074.40 | 7.44 | 2026-02-23T18:36:55.853Z | null | null | null | null | PICKED_UP | Documents - Livraison #19 | Marie Tshiala | +243976011905 | 2026-02-23T18:36:55.853Z | 2026-02-23T18:36:55.853Z |
| 20 | 20 | null | 20 | 2 | 7000.56 | 29.28 | 2026-02-23T18:36:55.918Z | null | null | null | null | PENDING | Médicaments - Livraison #20 | Sarah Kalala | +243973646792 | 2026-02-23T18:36:55.918Z | 2026-02-23T18:36:55.918Z |
| 21 | 1 | 6 | 21 | 24 | 11315.21 | 24.06 | 2026-02-23T18:36:55.990Z | null | null | null | null | DELIVERED | Vêtements - Livraison #21 | Jean Mukendi | +243992575077 | 2026-02-23T18:36:55.990Z | 2026-02-23T18:36:55.990Z |
| 22 | 2 | null | 22 | 24 | 9505.01 | 20.15 | 2026-02-23T18:36:56.066Z | null | null | null | null | PENDING | Médicaments - Livraison #22 | Pierre Kabila | +243973965042 | 2026-02-23T18:36:56.066Z | 2026-02-23T18:36:56.066Z |
| 23 | 3 | 8 | 23 | 6 | 3841.39 | 3.20 | 2026-02-23T18:36:56.135Z | null | null | null | null | IN_TRANSIT | Médicaments - Livraison #23 | David Mbuyi | +243979555642 | 2026-02-23T18:36:56.135Z | 2026-02-23T18:36:56.135Z |
| 24 | 4 | null | 24 | 3 | 5034.90 | 15.47 | 2026-02-23T18:36:56.205Z | null | null | null | null | PENDING | Vêtements - Livraison #24 | Jean Mukendi | +243988324781 | 2026-02-23T18:36:56.205Z | 2026-02-23T18:36:56.205Z |
| 25 | 5 | 10 | 25 | 5 | 3238.29 | 16.96 | 2026-02-23T18:36:56.280Z | null | null | null | null | PICKED_UP | Nourriture - Livraison #25 | Pierre Kabila | +243976743306 | 2026-02-23T18:36:56.280Z | 2026-02-23T18:36:56.281Z |
| 26 | 6 | 11 | 1 | 5 | 10429.93 | 3.95 | 2026-02-23T18:36:56.351Z | null | null | null | null | PICKED_UP | Colis divers - Livraison #26 | Pierre Kabila | +243997050673 | 2026-02-23T18:36:56.351Z | 2026-02-23T18:36:56.351Z |
| 27 | 7 | 12 | 2 | 10 | 7206.44 | 26.55 | 2026-02-23T18:36:56.421Z | null | null | null | null | IN_TRANSIT | Nourriture - Livraison #27 | David Mbuyi | +243994580843 | 2026-02-23T18:36:56.421Z | 2026-02-23T18:36:56.421Z |
| 28 | 8 | 13 | 3 | 7 | 6122.02 | 8.14 | 2026-02-23T18:36:56.491Z | null | null | null | null | IN_TRANSIT | Médicaments - Livraison #28 | Pierre Kabila | +243996141863 | 2026-02-23T18:36:56.491Z | 2026-02-23T18:36:56.491Z |
| 29 | 9 | 14 | 4 | 6 | 8195.69 | 8.48 | 2026-02-23T18:36:56.560Z | null | null | null | null | PICKED_UP | Électronique - Livraison #29 | Grace Nsimba | +243979578595 | 2026-02-23T18:36:56.560Z | 2026-02-23T18:36:56.561Z |
| 30 | 10 | 15 | 5 | 12 | 3495.68 | 20.90 | 2026-02-23T18:36:56.632Z | null | null | null | null | PICKED_UP | Médicaments - Livraison #30 | Grace Nsimba | +243973450988 | 2026-02-23T18:36:56.632Z | 2026-02-23T18:36:56.632Z |

---

## rides.historicaldelivery

**Nombre d'enregistrements:** 30

| ID | id | cost | distance | order_time | accepted_time | pickup_time | delivery_time | estimated_delivery_time | status | package_description | recipient_name | recipient_phone | created_at | updated_at | customer | driver | pickup_point | delivery_point | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 5034.41 | 19.78 | 2026-02-23T18:36:54.558Z | null | null | null | null | DELIVERED | Documents - Livraison #1 | Marie Tshiala | +243987200074 | 2026-02-23T18:36:54.558Z | 2026-02-23T18:36:54.558Z | 1 | 1 | 1 | 7 | 2026-02-23T18:36:54.595Z | null | + | null |
| 2 | 2 | 10940.32 | 8.94 | 2026-02-23T18:36:54.629Z | null | null | null | null | IN_TRANSIT | Documents - Livraison #2 | Marie Tshiala | +243983722155 | 2026-02-23T18:36:54.629Z | 2026-02-23T18:36:54.629Z | 2 | 2 | 2 | 6 | 2026-02-23T18:36:54.668Z | null | + | null |
| 3 | 3 | 11311.73 | 6.81 | 2026-02-23T18:36:54.701Z | null | null | null | null | PICKED_UP | Médicaments - Livraison #3 | Pierre Kabila | +243982141077 | 2026-02-23T18:36:54.702Z | 2026-02-23T18:36:54.702Z | 3 | 3 | 3 | 10 | 2026-02-23T18:36:54.740Z | null | + | null |
| 4 | 4 | 11304.83 | 29.66 | 2026-02-23T18:36:54.774Z | null | null | null | null | PENDING | Nourriture - Livraison #4 | Pierre Kabila | +243971728622 | 2026-02-23T18:36:54.774Z | 2026-02-23T18:36:54.775Z | 4 | null | 4 | 6 | 2026-02-23T18:36:54.814Z | null | + | null |
| 5 | 5 | 4935.73 | 21.40 | 2026-02-23T18:36:54.848Z | null | null | null | null | CANCELLED | Colis divers - Livraison #5 | Marie Tshiala | +243997841099 | 2026-02-23T18:36:54.848Z | 2026-02-23T18:36:54.848Z | 5 | null | 5 | 13 | 2026-02-23T18:36:54.885Z | null | + | null |
| 6 | 6 | 3997.25 | 3.03 | 2026-02-23T18:36:54.919Z | null | null | null | null | DELIVERED | Documents - Livraison #6 | Pierre Kabila | +243971190771 | 2026-02-23T18:36:54.919Z | 2026-02-23T18:36:54.920Z | 6 | 6 | 6 | 9 | 2026-02-23T18:36:54.958Z | null | + | null |
| 7 | 7 | 3381.29 | 23.02 | 2026-02-23T18:36:54.993Z | null | null | null | null | PICKED_UP | Documents - Livraison #7 | Marie Tshiala | +243979757132 | 2026-02-23T18:36:54.993Z | 2026-02-23T18:36:54.993Z | 7 | 7 | 7 | 14 | 2026-02-23T18:36:55.033Z | null | + | null |
| 8 | 8 | 3203.56 | 19.16 | 2026-02-23T18:36:55.067Z | null | null | null | null | PENDING | Nourriture - Livraison #8 | Marie Tshiala | +243991228014 | 2026-02-23T18:36:55.067Z | 2026-02-23T18:36:55.068Z | 8 | null | 8 | 10 | 2026-02-23T18:36:55.105Z | null | + | null |
| 9 | 9 | 5797.29 | 16.72 | 2026-02-23T18:36:55.138Z | null | null | null | null | PENDING | Vêtements - Livraison #9 | Pierre Kabila | +243979879312 | 2026-02-23T18:36:55.138Z | 2026-02-23T18:36:55.138Z | 9 | null | 9 | 15 | 2026-02-23T18:36:55.175Z | null | + | null |
| 10 | 10 | 3543.10 | 13.55 | 2026-02-23T18:36:55.210Z | null | null | null | null | IN_TRANSIT | Colis divers - Livraison #10 | Pierre Kabila | +243997325538 | 2026-02-23T18:36:55.210Z | 2026-02-23T18:36:55.210Z | 10 | 10 | 10 | 17 | 2026-02-23T18:36:55.255Z | null | + | null |
| 11 | 11 | 9114.13 | 11.26 | 2026-02-23T18:36:55.288Z | null | null | null | null | CANCELLED | Électronique - Livraison #11 | Jean Mukendi | +243975599394 | 2026-02-23T18:36:55.288Z | 2026-02-23T18:36:55.288Z | 11 | null | 11 | 13 | 2026-02-23T18:36:55.325Z | null | + | null |
| 12 | 12 | 11165.61 | 14.94 | 2026-02-23T18:36:55.359Z | null | null | null | null | DELIVERED | Vêtements - Livraison #12 | David Mbuyi | +243976170507 | 2026-02-23T18:36:55.359Z | 2026-02-23T18:36:55.359Z | 12 | 12 | 12 | 16 | 2026-02-23T18:36:55.405Z | null | + | null |
| 13 | 13 | 6867.91 | 18.79 | 2026-02-23T18:36:55.439Z | null | null | null | null | CANCELLED | Documents - Livraison #13 | Grace Nsimba | +243978327778 | 2026-02-23T18:36:55.439Z | 2026-02-23T18:36:55.439Z | 13 | null | 13 | 16 | 2026-02-23T18:36:55.476Z | null | + | null |
| 14 | 14 | 10015.31 | 3.01 | 2026-02-23T18:36:55.510Z | null | null | null | null | PENDING | Médicaments - Livraison #14 | Sarah Kalala | +243981756119 | 2026-02-23T18:36:55.510Z | 2026-02-23T18:36:55.510Z | 14 | null | 14 | 17 | 2026-02-23T18:36:55.547Z | null | + | null |
| 15 | 15 | 4230.06 | 23.90 | 2026-02-23T18:36:55.576Z | null | null | null | null | IN_TRANSIT | Électronique - Livraison #15 | David Mbuyi | +243999127465 | 2026-02-23T18:36:55.576Z | 2026-02-23T18:36:55.576Z | 15 | 15 | 15 | 20 | 2026-02-23T18:36:55.608Z | null | + | null |
| 16 | 16 | 5247.72 | 19.84 | 2026-02-23T18:36:55.637Z | null | null | null | null | PICKED_UP | Colis divers - Livraison #16 | Pierre Kabila | +243997998356 | 2026-02-23T18:36:55.637Z | 2026-02-23T18:36:55.637Z | 16 | 1 | 16 | 18 | 2026-02-23T18:36:55.669Z | null | + | null |
| 17 | 17 | 8624.08 | 29.61 | 2026-02-23T18:36:55.704Z | null | null | null | null | IN_TRANSIT | Documents - Livraison #17 | Jean Mukendi | +243987848905 | 2026-02-23T18:36:55.704Z | 2026-02-23T18:36:55.704Z | 17 | 2 | 17 | 20 | 2026-02-23T18:36:55.741Z | null | + | null |
| 18 | 18 | 9228.90 | 15.41 | 2026-02-23T18:36:55.775Z | null | null | null | null | CANCELLED | Nourriture - Livraison #18 | Jean Mukendi | +243974808245 | 2026-02-23T18:36:55.775Z | 2026-02-23T18:36:55.775Z | 18 | null | 18 | 24 | 2026-02-23T18:36:55.825Z | null | + | null |
| 19 | 19 | 3074.40 | 7.44 | 2026-02-23T18:36:55.853Z | null | null | null | null | PICKED_UP | Documents - Livraison #19 | Marie Tshiala | +243976011905 | 2026-02-23T18:36:55.853Z | 2026-02-23T18:36:55.853Z | 19 | 4 | 19 | 2 | 2026-02-23T18:36:55.889Z | null | + | null |
| 20 | 20 | 7000.56 | 29.28 | 2026-02-23T18:36:55.918Z | null | null | null | null | PENDING | Médicaments - Livraison #20 | Sarah Kalala | +243973646792 | 2026-02-23T18:36:55.918Z | 2026-02-23T18:36:55.918Z | 20 | null | 20 | 2 | 2026-02-23T18:36:55.949Z | null | + | null |
| 21 | 21 | 11315.21 | 24.06 | 2026-02-23T18:36:55.990Z | null | null | null | null | DELIVERED | Vêtements - Livraison #21 | Jean Mukendi | +243992575077 | 2026-02-23T18:36:55.990Z | 2026-02-23T18:36:55.990Z | 1 | 6 | 21 | 24 | 2026-02-23T18:36:56.027Z | null | + | null |
| 22 | 22 | 9505.01 | 20.15 | 2026-02-23T18:36:56.066Z | null | null | null | null | PENDING | Médicaments - Livraison #22 | Pierre Kabila | +243973965042 | 2026-02-23T18:36:56.066Z | 2026-02-23T18:36:56.066Z | 2 | null | 22 | 24 | 2026-02-23T18:36:56.103Z | null | + | null |
| 23 | 23 | 3841.39 | 3.20 | 2026-02-23T18:36:56.135Z | null | null | null | null | IN_TRANSIT | Médicaments - Livraison #23 | David Mbuyi | +243979555642 | 2026-02-23T18:36:56.135Z | 2026-02-23T18:36:56.135Z | 3 | 8 | 23 | 6 | 2026-02-23T18:36:56.173Z | null | + | null |
| 24 | 24 | 5034.90 | 15.47 | 2026-02-23T18:36:56.205Z | null | null | null | null | PENDING | Vêtements - Livraison #24 | Jean Mukendi | +243988324781 | 2026-02-23T18:36:56.205Z | 2026-02-23T18:36:56.205Z | 4 | null | 24 | 3 | 2026-02-23T18:36:56.249Z | null | + | null |
| 25 | 25 | 3238.29 | 16.96 | 2026-02-23T18:36:56.280Z | null | null | null | null | PICKED_UP | Nourriture - Livraison #25 | Pierre Kabila | +243976743306 | 2026-02-23T18:36:56.280Z | 2026-02-23T18:36:56.281Z | 5 | 10 | 25 | 5 | 2026-02-23T18:36:56.313Z | null | + | null |
| 26 | 26 | 10429.93 | 3.95 | 2026-02-23T18:36:56.351Z | null | null | null | null | PICKED_UP | Colis divers - Livraison #26 | Pierre Kabila | +243997050673 | 2026-02-23T18:36:56.351Z | 2026-02-23T18:36:56.351Z | 6 | 11 | 1 | 5 | 2026-02-23T18:36:56.389Z | null | + | null |
| 27 | 27 | 7206.44 | 26.55 | 2026-02-23T18:36:56.421Z | null | null | null | null | IN_TRANSIT | Nourriture - Livraison #27 | David Mbuyi | +243994580843 | 2026-02-23T18:36:56.421Z | 2026-02-23T18:36:56.421Z | 7 | 12 | 2 | 10 | 2026-02-23T18:36:56.453Z | null | + | null |
| 28 | 28 | 6122.02 | 8.14 | 2026-02-23T18:36:56.491Z | null | null | null | null | IN_TRANSIT | Médicaments - Livraison #28 | Pierre Kabila | +243996141863 | 2026-02-23T18:36:56.491Z | 2026-02-23T18:36:56.491Z | 8 | 13 | 3 | 7 | 2026-02-23T18:36:56.529Z | null | + | null |
| 29 | 29 | 8195.69 | 8.48 | 2026-02-23T18:36:56.560Z | null | null | null | null | PICKED_UP | Électronique - Livraison #29 | Grace Nsimba | +243979578595 | 2026-02-23T18:36:56.560Z | 2026-02-23T18:36:56.561Z | 9 | 14 | 4 | 6 | 2026-02-23T18:36:56.593Z | null | + | null |
| 30 | 30 | 3495.68 | 20.90 | 2026-02-23T18:36:56.632Z | null | null | null | null | PICKED_UP | Médicaments - Livraison #30 | Grace Nsimba | +243973450988 | 2026-02-23T18:36:56.632Z | 2026-02-23T18:36:56.632Z | 10 | 15 | 5 | 12 | 2026-02-23T18:36:56.670Z | null | + | null |

---

## rides.historicalride

**Nombre d'enregistrements:** 50

| ID | id | estimated_price | final_price | distance | request_time | accepted_time | start_time | end_time | status | cancellation_reason | created_at | updated_at | customer | driver | pickup_location | destination | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2884.62 | 2752.76 | 2.68 | 2026-02-21T22:54:50.826Z | 2026-02-21T22:57:50.826Z | 2026-02-21T23:08:50.826Z | 2026-02-21T23:42:50.826Z | COMPLETED | null | 2026-02-23T18:36:50.826Z | 2026-02-23T18:36:50.826Z | 1 | 1 | 1 | 4 | 2026-02-23T18:36:50.860Z | null | + | null |
| 2 | 2 | 5037.49 | null | 16.41 | 2026-02-21T21:07:50.894Z | 2026-02-21T21:08:50.894Z | 2026-02-21T21:20:50.894Z | null | IN_PROGRESS | null | 2026-02-23T18:36:50.894Z | 2026-02-23T18:36:50.894Z | 2 | 2 | 2 | 7 | 2026-02-23T18:36:50.933Z | null | + | null |
| 3 | 3 | 2869.19 | null | 22.77 | 2026-02-21T14:51:50.967Z | 2026-02-21T15:01:50.967Z | null | null | ACCEPTED | null | 2026-02-23T18:36:50.967Z | 2026-02-23T18:36:50.968Z | 3 | 3 | 3 | 8 | 2026-02-23T18:36:51.001Z | null | + | null |
| 4 | 4 | 6955.83 | null | 6.23 | 2026-02-22T11:39:51.034Z | null | null | null | PENDING | null | 2026-02-23T18:36:51.035Z | 2026-02-23T18:36:51.035Z | 4 | null | 4 | 9 | 2026-02-23T18:36:51.068Z | null | + | null |
| 5 | 5 | 6643.52 | null | 2.63 | 2026-02-21T05:02:51.103Z | 2026-02-21T05:05:51.103Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.103Z | 2026-02-23T18:36:51.103Z | 5 | null | 5 | 7 | 2026-02-23T18:36:51.136Z | null | + | null |
| 6 | 6 | 7867.89 | 8165.50 | 15.97 | 2026-02-21T23:54:51.170Z | 2026-02-22T00:00:51.170Z | 2026-02-22T00:09:51.170Z | 2026-02-22T00:53:51.170Z | COMPLETED | null | 2026-02-23T18:36:51.170Z | 2026-02-23T18:36:51.171Z | 6 | 6 | 6 | 11 | 2026-02-23T18:36:51.204Z | null | + | null |
| 7 | 7 | 7384.17 | null | 21.10 | 2026-02-21T14:40:51.238Z | 2026-02-21T14:49:51.238Z | 2026-02-21T14:56:51.238Z | null | IN_PROGRESS | null | 2026-02-23T18:36:51.238Z | 2026-02-23T18:36:51.238Z | 7 | 7 | 7 | 11 | 2026-02-23T18:36:51.271Z | null | + | null |
| 8 | 8 | 4773.25 | null | 11.86 | 2026-02-21T12:18:51.306Z | 2026-02-21T12:22:51.306Z | null | null | ACCEPTED | null | 2026-02-23T18:36:51.306Z | 2026-02-23T18:36:51.307Z | 8 | 8 | 8 | 12 | 2026-02-23T18:36:51.340Z | null | + | null |
| 9 | 9 | 4355.15 | null | 22.02 | 2026-02-22T23:21:51.375Z | null | null | null | PENDING | null | 2026-02-23T18:36:51.375Z | 2026-02-23T18:36:51.375Z | 9 | null | 9 | 14 | 2026-02-23T18:36:51.409Z | null | + | null |
| 10 | 10 | 7726.66 | null | 16.09 | 2026-02-23T02:41:51.443Z | 2026-02-23T02:46:51.443Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.443Z | 2026-02-23T18:36:51.444Z | 10 | null | 10 | 15 | 2026-02-23T18:36:51.477Z | null | + | null |
| 11 | 11 | 4870.19 | 4851.76 | 4.36 | 2026-02-21T03:43:51.512Z | 2026-02-21T03:48:51.512Z | 2026-02-21T03:53:51.512Z | 2026-02-21T04:20:51.512Z | COMPLETED | null | 2026-02-23T18:36:51.512Z | 2026-02-23T18:36:51.512Z | 11 | 11 | 11 | 16 | 2026-02-23T18:36:51.545Z | null | + | null |
| 12 | 12 | 7587.27 | null | 18.74 | 2026-02-22T12:31:51.580Z | 2026-02-22T12:33:51.580Z | null | null | ACCEPTED | null | 2026-02-23T18:36:51.580Z | 2026-02-23T18:36:51.580Z | 12 | 12 | 12 | 14 | 2026-02-23T18:36:51.623Z | null | + | null |
| 13 | 13 | 3953.46 | null | 8.33 | 2026-02-22T13:00:51.657Z | 2026-02-22T13:09:51.657Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.657Z | 2026-02-23T18:36:51.658Z | 13 | null | 13 | 16 | 2026-02-23T18:36:51.692Z | null | + | null |
| 14 | 14 | 6323.04 | null | 11.43 | 2026-02-22T17:07:51.726Z | 2026-02-22T17:13:51.726Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.726Z | 2026-02-23T18:36:51.727Z | 14 | null | 14 | 15 | 2026-02-23T18:36:51.759Z | null | + | null |
| 15 | 15 | 1648.28 | null | 20.36 | 2026-02-22T05:54:51.793Z | null | null | null | PENDING | null | 2026-02-23T18:36:51.793Z | 2026-02-23T18:36:51.794Z | 15 | null | 15 | 16 | 2026-02-23T18:36:51.827Z | null | + | null |
| 16 | 16 | 7326.39 | null | 10.67 | 2026-02-22T23:13:51.861Z | 2026-02-22T23:15:51.861Z | null | null | ACCEPTED | null | 2026-02-23T18:36:51.861Z | 2026-02-23T18:36:51.861Z | 16 | 1 | 16 | 19 | 2026-02-23T18:36:51.896Z | null | + | null |
| 17 | 17 | 2967.61 | null | 22.53 | 2026-02-20T21:24:51.930Z | 2026-02-20T21:30:51.930Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.930Z | 2026-02-23T18:36:51.930Z | 17 | null | 17 | 21 | 2026-02-23T18:36:51.964Z | null | + | null |
| 18 | 18 | 6461.49 | null | 4.50 | 2026-02-21T02:27:51.999Z | 2026-02-21T02:32:51.999Z | 2026-02-21T02:38:51.999Z | null | IN_PROGRESS | null | 2026-02-23T18:36:51.999Z | 2026-02-23T18:36:51.999Z | 18 | 3 | 18 | 22 | 2026-02-23T18:36:52.033Z | null | + | null |
| 19 | 19 | 7001.79 | null | 15.31 | 2026-02-21T03:55:52.067Z | 2026-02-21T03:56:52.067Z | 2026-02-21T04:06:52.067Z | null | IN_PROGRESS | null | 2026-02-23T18:36:52.067Z | 2026-02-23T18:36:52.067Z | 19 | 4 | 19 | 20 | 2026-02-23T18:36:52.101Z | null | + | null |
| 20 | 20 | 5805.06 | null | 5.89 | 2026-02-21T04:51:52.135Z | 2026-02-21T04:52:52.135Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.135Z | 2026-02-23T18:36:52.135Z | 20 | 5 | 20 | 22 | 2026-02-23T18:36:52.169Z | null | + | null |
| 21 | 21 | 4604.30 | null | 19.79 | 2026-02-23T02:16:52.203Z | null | null | null | PENDING | null | 2026-02-23T18:36:52.203Z | 2026-02-23T18:36:52.203Z | 1 | null | 21 | 23 | 2026-02-23T18:36:52.236Z | null | + | null |
| 22 | 22 | 3246.73 | null | 4.84 | 2026-02-21T22:40:52.277Z | 2026-02-21T22:41:52.277Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.277Z | 2026-02-23T18:36:52.278Z | 2 | 7 | 22 | 25 | 2026-02-23T18:36:52.311Z | null | + | null |
| 23 | 23 | 7046.80 | null | 7.96 | 2026-02-22T05:16:52.344Z | 2026-02-22T05:19:52.344Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.345Z | 2026-02-23T18:36:52.345Z | 3 | 8 | 23 | 2 | 2026-02-23T18:36:52.378Z | null | + | null |
| 24 | 24 | 7317.66 | null | 10.80 | 2026-02-22T14:26:52.411Z | null | null | null | PENDING | null | 2026-02-23T18:36:52.411Z | 2026-02-23T18:36:52.411Z | 4 | null | 24 | 1 | 2026-02-23T18:36:52.452Z | null | + | null |
| 25 | 25 | 5494.67 | null | 8.84 | 2026-02-23T06:38:52.499Z | null | null | null | PENDING | null | 2026-02-23T18:36:52.499Z | 2026-02-23T18:36:52.500Z | 5 | null | 25 | 4 | 2026-02-23T18:36:52.533Z | null | + | null |
| 26 | 26 | 3784.39 | null | 2.84 | 2026-02-23T12:33:52.567Z | 2026-02-23T12:36:52.567Z | 2026-02-23T12:46:52.567Z | null | IN_PROGRESS | null | 2026-02-23T18:36:52.567Z | 2026-02-23T18:36:52.568Z | 6 | 11 | 1 | 6 | 2026-02-23T18:36:52.608Z | null | + | null |
| 27 | 27 | 7928.27 | null | 17.16 | 2026-02-21T02:24:52.642Z | 2026-02-21T02:27:52.642Z | 2026-02-21T02:38:52.642Z | null | IN_PROGRESS | null | 2026-02-23T18:36:52.642Z | 2026-02-23T18:36:52.643Z | 7 | 12 | 2 | 6 | 2026-02-23T18:36:52.680Z | null | + | null |
| 28 | 28 | 3231.67 | null | 17.10 | 2026-02-23T06:31:52.714Z | 2026-02-23T06:41:52.714Z | null | null | CANCELLED | null | 2026-02-23T18:36:52.715Z | 2026-02-23T18:36:52.715Z | 8 | null | 3 | 5 | 2026-02-23T18:36:52.753Z | null | + | null |
| 29 | 29 | 2804.85 | null | 22.98 | 2026-02-22T23:07:52.787Z | 2026-02-22T23:14:52.787Z | null | null | CANCELLED | null | 2026-02-23T18:36:52.787Z | 2026-02-23T18:36:52.787Z | 9 | null | 4 | 9 | 2026-02-23T18:36:52.826Z | null | + | null |
| 30 | 30 | 6960.04 | null | 10.68 | 2026-02-20T22:27:52.859Z | 2026-02-20T22:34:52.859Z | null | null | CANCELLED | null | 2026-02-23T18:36:52.859Z | 2026-02-23T18:36:52.860Z | 10 | null | 5 | 10 | 2026-02-23T18:36:52.898Z | null | + | null |
| 31 | 31 | 1676.34 | null | 7.16 | 2026-02-23T00:36:52.931Z | 2026-02-23T00:40:52.931Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.931Z | 2026-02-23T18:36:52.931Z | 11 | 1 | 6 | 7 | 2026-02-23T18:36:52.970Z | null | + | null |
| 32 | 32 | 5776.15 | 5647.31 | 15.47 | 2026-02-23T08:53:53.003Z | 2026-02-23T08:55:53.003Z | 2026-02-23T09:00:53.003Z | 2026-02-23T09:34:53.003Z | COMPLETED | null | 2026-02-23T18:36:53.003Z | 2026-02-23T18:36:53.003Z | 12 | 2 | 7 | 12 | 2026-02-23T18:36:53.041Z | null | + | null |
| 33 | 33 | 5722.44 | null | 4.80 | 2026-02-22T07:04:53.075Z | null | null | null | PENDING | null | 2026-02-23T18:36:53.075Z | 2026-02-23T18:36:53.076Z | 13 | null | 8 | 12 | 2026-02-23T18:36:53.115Z | null | + | null |
| 34 | 34 | 4893.50 | null | 21.25 | 2026-02-22T04:29:53.148Z | 2026-02-22T04:34:53.148Z | null | null | CANCELLED | null | 2026-02-23T18:36:53.149Z | 2026-02-23T18:36:53.149Z | 14 | null | 9 | 14 | 2026-02-23T18:36:53.187Z | null | + | null |
| 35 | 35 | 2489.43 | null | 25.00 | 2026-02-22T21:59:53.220Z | 2026-02-22T22:07:53.220Z | 2026-02-22T22:21:53.220Z | null | IN_PROGRESS | null | 2026-02-23T18:36:53.220Z | 2026-02-23T18:36:53.220Z | 15 | 5 | 10 | 12 | 2026-02-23T18:36:53.258Z | null | + | null |
| 36 | 36 | 3722.03 | 3812.51 | 3.39 | 2026-02-21T02:01:53.293Z | 2026-02-21T02:06:53.293Z | 2026-02-21T02:15:53.293Z | 2026-02-21T02:42:53.293Z | COMPLETED | null | 2026-02-23T18:36:53.293Z | 2026-02-23T18:36:53.293Z | 16 | 6 | 11 | 13 | 2026-02-23T18:36:53.332Z | null | + | null |
| 37 | 37 | 4522.52 | null | 2.36 | 2026-02-21T17:02:53.366Z | 2026-02-21T17:10:53.366Z | 2026-02-21T17:17:53.366Z | null | IN_PROGRESS | null | 2026-02-23T18:36:53.366Z | 2026-02-23T18:36:53.366Z | 17 | 7 | 12 | 17 | 2026-02-23T18:36:53.414Z | null | + | null |
| 38 | 38 | 3304.66 | 3243.01 | 7.48 | 2026-02-22T05:19:53.447Z | 2026-02-22T05:20:53.447Z | 2026-02-22T05:35:53.447Z | 2026-02-22T06:06:53.447Z | COMPLETED | null | 2026-02-23T18:36:53.448Z | 2026-02-23T18:36:53.448Z | 18 | 8 | 13 | 16 | 2026-02-23T18:36:53.485Z | null | + | null |
| 39 | 39 | 6980.77 | null | 10.73 | 2026-02-23T15:24:53.519Z | 2026-02-23T15:33:53.519Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.519Z | 2026-02-23T18:36:53.519Z | 19 | 9 | 14 | 15 | 2026-02-23T18:36:53.581Z | null | + | null |
| 40 | 40 | 6711.50 | null | 3.18 | 2026-02-22T05:38:53.620Z | 2026-02-22T05:43:53.620Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.620Z | 2026-02-23T18:36:53.621Z | 20 | 10 | 15 | 19 | 2026-02-23T18:36:53.665Z | null | + | null |
| 41 | 41 | 1927.38 | null | 20.06 | 2026-02-22T10:33:53.704Z | null | null | null | PENDING | null | 2026-02-23T18:36:53.705Z | 2026-02-23T18:36:53.705Z | 1 | null | 16 | 20 | 2026-02-23T18:36:53.750Z | null | + | null |
| 42 | 42 | 3442.81 | null | 12.48 | 2026-02-23T12:35:53.789Z | 2026-02-23T12:38:53.789Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.789Z | 2026-02-23T18:36:53.789Z | 2 | 12 | 17 | 20 | 2026-02-23T18:36:53.833Z | null | + | null |
| 43 | 43 | 6269.29 | null | 2.84 | 2026-02-23T00:07:53.887Z | 2026-02-23T00:08:53.887Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.887Z | 2026-02-23T18:36:53.887Z | 3 | 13 | 18 | 20 | 2026-02-23T18:36:53.932Z | null | + | null |
| 44 | 44 | 2772.91 | null | 18.35 | 2026-02-22T06:34:53.972Z | 2026-02-22T06:38:53.972Z | 2026-02-22T06:51:53.972Z | null | IN_PROGRESS | null | 2026-02-23T18:36:53.972Z | 2026-02-23T18:36:53.972Z | 4 | 14 | 19 | 23 | 2026-02-23T18:36:54.016Z | null | + | null |
| 45 | 45 | 6827.01 | null | 8.04 | 2026-02-21T19:07:54.055Z | null | null | null | PENDING | null | 2026-02-23T18:36:54.055Z | 2026-02-23T18:36:54.056Z | 5 | null | 20 | 22 | 2026-02-23T18:36:54.100Z | null | + | null |
| 46 | 46 | 3105.03 | null | 21.93 | 2026-02-21T08:35:54.139Z | null | null | null | PENDING | null | 2026-02-23T18:36:54.139Z | 2026-02-23T18:36:54.140Z | 6 | null | 21 | 24 | 2026-02-23T18:36:54.184Z | null | + | null |
| 47 | 47 | 5002.47 | null | 12.75 | 2026-02-23T15:09:54.224Z | null | null | null | PENDING | null | 2026-02-23T18:36:54.224Z | 2026-02-23T18:36:54.224Z | 7 | null | 22 | 1 | 2026-02-23T18:36:54.269Z | null | + | null |
| 48 | 48 | 5533.66 | null | 11.79 | 2026-02-23T14:24:54.308Z | 2026-02-23T14:34:54.308Z | null | null | CANCELLED | null | 2026-02-23T18:36:54.308Z | 2026-02-23T18:36:54.309Z | 8 | null | 23 | 1 | 2026-02-23T18:36:54.353Z | null | + | null |
| 49 | 49 | 7510.94 | null | 5.34 | 2026-02-21T06:01:54.393Z | 2026-02-21T06:08:54.393Z | 2026-02-21T06:16:54.393Z | null | IN_PROGRESS | null | 2026-02-23T18:36:54.393Z | 2026-02-23T18:36:54.393Z | 9 | 4 | 24 | 3 | 2026-02-23T18:36:54.438Z | null | + | null |
| 50 | 50 | 7204.35 | null | 12.29 | 2026-02-21T20:28:54.486Z | 2026-02-21T20:35:54.486Z | null | null | ACCEPTED | null | 2026-02-23T18:36:54.486Z | 2026-02-23T18:36:54.486Z | 10 | 5 | 25 | 3 | 2026-02-23T18:36:54.524Z | null | + | null |

---

## rides.ride

**Nombre d'enregistrements:** 50

| ID | customer | driver | pickup_location | destination | estimated_price | final_price | distance | request_time | accepted_time | start_time | end_time | status | cancellation_reason | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 4 | 2884.62 | 2752.76 | 2.68 | 2026-02-21T22:54:50.826Z | 2026-02-21T22:57:50.826Z | 2026-02-21T23:08:50.826Z | 2026-02-21T23:42:50.826Z | COMPLETED | null | 2026-02-23T18:36:50.826Z | 2026-02-23T18:36:50.826Z |
| 2 | 2 | 2 | 2 | 7 | 5037.49 | null | 16.41 | 2026-02-21T21:07:50.894Z | 2026-02-21T21:08:50.894Z | 2026-02-21T21:20:50.894Z | null | IN_PROGRESS | null | 2026-02-23T18:36:50.894Z | 2026-02-23T18:36:50.894Z |
| 3 | 3 | 3 | 3 | 8 | 2869.19 | null | 22.77 | 2026-02-21T14:51:50.967Z | 2026-02-21T15:01:50.967Z | null | null | ACCEPTED | null | 2026-02-23T18:36:50.967Z | 2026-02-23T18:36:50.968Z |
| 4 | 4 | null | 4 | 9 | 6955.83 | null | 6.23 | 2026-02-22T11:39:51.034Z | null | null | null | PENDING | null | 2026-02-23T18:36:51.035Z | 2026-02-23T18:36:51.035Z |
| 5 | 5 | null | 5 | 7 | 6643.52 | null | 2.63 | 2026-02-21T05:02:51.103Z | 2026-02-21T05:05:51.103Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.103Z | 2026-02-23T18:36:51.103Z |
| 6 | 6 | 6 | 6 | 11 | 7867.89 | 8165.50 | 15.97 | 2026-02-21T23:54:51.170Z | 2026-02-22T00:00:51.170Z | 2026-02-22T00:09:51.170Z | 2026-02-22T00:53:51.170Z | COMPLETED | null | 2026-02-23T18:36:51.170Z | 2026-02-23T18:36:51.171Z |
| 7 | 7 | 7 | 7 | 11 | 7384.17 | null | 21.10 | 2026-02-21T14:40:51.238Z | 2026-02-21T14:49:51.238Z | 2026-02-21T14:56:51.238Z | null | IN_PROGRESS | null | 2026-02-23T18:36:51.238Z | 2026-02-23T18:36:51.238Z |
| 8 | 8 | 8 | 8 | 12 | 4773.25 | null | 11.86 | 2026-02-21T12:18:51.306Z | 2026-02-21T12:22:51.306Z | null | null | ACCEPTED | null | 2026-02-23T18:36:51.306Z | 2026-02-23T18:36:51.307Z |
| 9 | 9 | null | 9 | 14 | 4355.15 | null | 22.02 | 2026-02-22T23:21:51.375Z | null | null | null | PENDING | null | 2026-02-23T18:36:51.375Z | 2026-02-23T18:36:51.375Z |
| 10 | 10 | null | 10 | 15 | 7726.66 | null | 16.09 | 2026-02-23T02:41:51.443Z | 2026-02-23T02:46:51.443Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.443Z | 2026-02-23T18:36:51.444Z |
| 11 | 11 | 11 | 11 | 16 | 4870.19 | 4851.76 | 4.36 | 2026-02-21T03:43:51.512Z | 2026-02-21T03:48:51.512Z | 2026-02-21T03:53:51.512Z | 2026-02-21T04:20:51.512Z | COMPLETED | null | 2026-02-23T18:36:51.512Z | 2026-02-23T18:36:51.512Z |
| 12 | 12 | 12 | 12 | 14 | 7587.27 | null | 18.74 | 2026-02-22T12:31:51.580Z | 2026-02-22T12:33:51.580Z | null | null | ACCEPTED | null | 2026-02-23T18:36:51.580Z | 2026-02-23T18:36:51.580Z |
| 13 | 13 | null | 13 | 16 | 3953.46 | null | 8.33 | 2026-02-22T13:00:51.657Z | 2026-02-22T13:09:51.657Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.657Z | 2026-02-23T18:36:51.658Z |
| 14 | 14 | null | 14 | 15 | 6323.04 | null | 11.43 | 2026-02-22T17:07:51.726Z | 2026-02-22T17:13:51.726Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.726Z | 2026-02-23T18:36:51.727Z |
| 15 | 15 | null | 15 | 16 | 1648.28 | null | 20.36 | 2026-02-22T05:54:51.793Z | null | null | null | PENDING | null | 2026-02-23T18:36:51.793Z | 2026-02-23T18:36:51.794Z |
| 16 | 16 | 1 | 16 | 19 | 7326.39 | null | 10.67 | 2026-02-22T23:13:51.861Z | 2026-02-22T23:15:51.861Z | null | null | ACCEPTED | null | 2026-02-23T18:36:51.861Z | 2026-02-23T18:36:51.861Z |
| 17 | 17 | null | 17 | 21 | 2967.61 | null | 22.53 | 2026-02-20T21:24:51.930Z | 2026-02-20T21:30:51.930Z | null | null | CANCELLED | null | 2026-02-23T18:36:51.930Z | 2026-02-23T18:36:51.930Z |
| 18 | 18 | 3 | 18 | 22 | 6461.49 | null | 4.50 | 2026-02-21T02:27:51.999Z | 2026-02-21T02:32:51.999Z | 2026-02-21T02:38:51.999Z | null | IN_PROGRESS | null | 2026-02-23T18:36:51.999Z | 2026-02-23T18:36:51.999Z |
| 19 | 19 | 4 | 19 | 20 | 7001.79 | null | 15.31 | 2026-02-21T03:55:52.067Z | 2026-02-21T03:56:52.067Z | 2026-02-21T04:06:52.067Z | null | IN_PROGRESS | null | 2026-02-23T18:36:52.067Z | 2026-02-23T18:36:52.067Z |
| 20 | 20 | 5 | 20 | 22 | 5805.06 | null | 5.89 | 2026-02-21T04:51:52.135Z | 2026-02-21T04:52:52.135Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.135Z | 2026-02-23T18:36:52.135Z |
| 21 | 1 | null | 21 | 23 | 4604.30 | null | 19.79 | 2026-02-23T02:16:52.203Z | null | null | null | PENDING | null | 2026-02-23T18:36:52.203Z | 2026-02-23T18:36:52.203Z |
| 22 | 2 | 7 | 22 | 25 | 3246.73 | null | 4.84 | 2026-02-21T22:40:52.277Z | 2026-02-21T22:41:52.277Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.277Z | 2026-02-23T18:36:52.278Z |
| 23 | 3 | 8 | 23 | 2 | 7046.80 | null | 7.96 | 2026-02-22T05:16:52.344Z | 2026-02-22T05:19:52.344Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.345Z | 2026-02-23T18:36:52.345Z |
| 24 | 4 | null | 24 | 1 | 7317.66 | null | 10.80 | 2026-02-22T14:26:52.411Z | null | null | null | PENDING | null | 2026-02-23T18:36:52.411Z | 2026-02-23T18:36:52.411Z |
| 25 | 5 | null | 25 | 4 | 5494.67 | null | 8.84 | 2026-02-23T06:38:52.499Z | null | null | null | PENDING | null | 2026-02-23T18:36:52.499Z | 2026-02-23T18:36:52.500Z |
| 26 | 6 | 11 | 1 | 6 | 3784.39 | null | 2.84 | 2026-02-23T12:33:52.567Z | 2026-02-23T12:36:52.567Z | 2026-02-23T12:46:52.567Z | null | IN_PROGRESS | null | 2026-02-23T18:36:52.567Z | 2026-02-23T18:36:52.568Z |
| 27 | 7 | 12 | 2 | 6 | 7928.27 | null | 17.16 | 2026-02-21T02:24:52.642Z | 2026-02-21T02:27:52.642Z | 2026-02-21T02:38:52.642Z | null | IN_PROGRESS | null | 2026-02-23T18:36:52.642Z | 2026-02-23T18:36:52.643Z |
| 28 | 8 | null | 3 | 5 | 3231.67 | null | 17.10 | 2026-02-23T06:31:52.714Z | 2026-02-23T06:41:52.714Z | null | null | CANCELLED | null | 2026-02-23T18:36:52.715Z | 2026-02-23T18:36:52.715Z |
| 29 | 9 | null | 4 | 9 | 2804.85 | null | 22.98 | 2026-02-22T23:07:52.787Z | 2026-02-22T23:14:52.787Z | null | null | CANCELLED | null | 2026-02-23T18:36:52.787Z | 2026-02-23T18:36:52.787Z |
| 30 | 10 | null | 5 | 10 | 6960.04 | null | 10.68 | 2026-02-20T22:27:52.859Z | 2026-02-20T22:34:52.859Z | null | null | CANCELLED | null | 2026-02-23T18:36:52.859Z | 2026-02-23T18:36:52.860Z |
| 31 | 11 | 1 | 6 | 7 | 1676.34 | null | 7.16 | 2026-02-23T00:36:52.931Z | 2026-02-23T00:40:52.931Z | null | null | ACCEPTED | null | 2026-02-23T18:36:52.931Z | 2026-02-23T18:36:52.931Z |
| 32 | 12 | 2 | 7 | 12 | 5776.15 | 5647.31 | 15.47 | 2026-02-23T08:53:53.003Z | 2026-02-23T08:55:53.003Z | 2026-02-23T09:00:53.003Z | 2026-02-23T09:34:53.003Z | COMPLETED | null | 2026-02-23T18:36:53.003Z | 2026-02-23T18:36:53.003Z |
| 33 | 13 | null | 8 | 12 | 5722.44 | null | 4.80 | 2026-02-22T07:04:53.075Z | null | null | null | PENDING | null | 2026-02-23T18:36:53.075Z | 2026-02-23T18:36:53.076Z |
| 34 | 14 | null | 9 | 14 | 4893.50 | null | 21.25 | 2026-02-22T04:29:53.148Z | 2026-02-22T04:34:53.148Z | null | null | CANCELLED | null | 2026-02-23T18:36:53.149Z | 2026-02-23T18:36:53.149Z |
| 35 | 15 | 5 | 10 | 12 | 2489.43 | null | 25.00 | 2026-02-22T21:59:53.220Z | 2026-02-22T22:07:53.220Z | 2026-02-22T22:21:53.220Z | null | IN_PROGRESS | null | 2026-02-23T18:36:53.220Z | 2026-02-23T18:36:53.220Z |
| 36 | 16 | 6 | 11 | 13 | 3722.03 | 3812.51 | 3.39 | 2026-02-21T02:01:53.293Z | 2026-02-21T02:06:53.293Z | 2026-02-21T02:15:53.293Z | 2026-02-21T02:42:53.293Z | COMPLETED | null | 2026-02-23T18:36:53.293Z | 2026-02-23T18:36:53.293Z |
| 37 | 17 | 7 | 12 | 17 | 4522.52 | null | 2.36 | 2026-02-21T17:02:53.366Z | 2026-02-21T17:10:53.366Z | 2026-02-21T17:17:53.366Z | null | IN_PROGRESS | null | 2026-02-23T18:36:53.366Z | 2026-02-23T18:36:53.366Z |
| 38 | 18 | 8 | 13 | 16 | 3304.66 | 3243.01 | 7.48 | 2026-02-22T05:19:53.447Z | 2026-02-22T05:20:53.447Z | 2026-02-22T05:35:53.447Z | 2026-02-22T06:06:53.447Z | COMPLETED | null | 2026-02-23T18:36:53.448Z | 2026-02-23T18:36:53.448Z |
| 39 | 19 | 9 | 14 | 15 | 6980.77 | null | 10.73 | 2026-02-23T15:24:53.519Z | 2026-02-23T15:33:53.519Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.519Z | 2026-02-23T18:36:53.519Z |
| 40 | 20 | 10 | 15 | 19 | 6711.50 | null | 3.18 | 2026-02-22T05:38:53.620Z | 2026-02-22T05:43:53.620Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.620Z | 2026-02-23T18:36:53.621Z |
| 41 | 1 | null | 16 | 20 | 1927.38 | null | 20.06 | 2026-02-22T10:33:53.704Z | null | null | null | PENDING | null | 2026-02-23T18:36:53.705Z | 2026-02-23T18:36:53.705Z |
| 42 | 2 | 12 | 17 | 20 | 3442.81 | null | 12.48 | 2026-02-23T12:35:53.789Z | 2026-02-23T12:38:53.789Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.789Z | 2026-02-23T18:36:53.789Z |
| 43 | 3 | 13 | 18 | 20 | 6269.29 | null | 2.84 | 2026-02-23T00:07:53.887Z | 2026-02-23T00:08:53.887Z | null | null | ACCEPTED | null | 2026-02-23T18:36:53.887Z | 2026-02-23T18:36:53.887Z |
| 44 | 4 | 14 | 19 | 23 | 2772.91 | null | 18.35 | 2026-02-22T06:34:53.972Z | 2026-02-22T06:38:53.972Z | 2026-02-22T06:51:53.972Z | null | IN_PROGRESS | null | 2026-02-23T18:36:53.972Z | 2026-02-23T18:36:53.972Z |
| 45 | 5 | null | 20 | 22 | 6827.01 | null | 8.04 | 2026-02-21T19:07:54.055Z | null | null | null | PENDING | null | 2026-02-23T18:36:54.055Z | 2026-02-23T18:36:54.056Z |
| 46 | 6 | null | 21 | 24 | 3105.03 | null | 21.93 | 2026-02-21T08:35:54.139Z | null | null | null | PENDING | null | 2026-02-23T18:36:54.139Z | 2026-02-23T18:36:54.140Z |
| 47 | 7 | null | 22 | 1 | 5002.47 | null | 12.75 | 2026-02-23T15:09:54.224Z | null | null | null | PENDING | null | 2026-02-23T18:36:54.224Z | 2026-02-23T18:36:54.224Z |
| 48 | 8 | null | 23 | 1 | 5533.66 | null | 11.79 | 2026-02-23T14:24:54.308Z | 2026-02-23T14:34:54.308Z | null | null | CANCELLED | null | 2026-02-23T18:36:54.308Z | 2026-02-23T18:36:54.309Z |
| 49 | 9 | 4 | 24 | 3 | 7510.94 | null | 5.34 | 2026-02-21T06:01:54.393Z | 2026-02-21T06:08:54.393Z | 2026-02-21T06:16:54.393Z | null | IN_PROGRESS | null | 2026-02-23T18:36:54.393Z | 2026-02-23T18:36:54.393Z |
| 50 | 10 | 5 | 25 | 3 | 7204.35 | null | 12.29 | 2026-02-21T20:28:54.486Z | 2026-02-21T20:35:54.486Z | null | null | ACCEPTED | null | 2026-02-23T18:36:54.486Z | 2026-02-23T18:36:54.486Z |

---

## users.admin

**Nombre d'enregistrements:** 3

| ID | user | permissions | created_at |
|---|---|---|---|
| 1 | 41 | {} | 2026-02-23T18:36:48.044Z |
| 2 | 42 | {} | 2026-02-23T18:36:48.664Z |
| 3 | 43 | {} | 2026-02-23T18:36:49.302Z |

---

## users.customer

**Nombre d'enregistrements:** 20

| ID | user | national_id | photo | rating | total_rides | created_at |
|---|---|---|---|---|---|---|
| 1 | 1 | CUST001 |  | 4.56 | 0 | 2026-02-23T18:35:32.053Z |
| 2 | 2 | CUST002 |  | 4.29 | 0 | 2026-02-23T18:36:13.725Z |
| 3 | 3 | CUST003 |  | 4.21 | 0 | 2026-02-23T18:36:14.328Z |
| 4 | 4 | CUST004 |  | 4.73 | 0 | 2026-02-23T18:36:15.028Z |
| 5 | 5 | CUST005 |  | 4.46 | 0 | 2026-02-23T18:36:15.678Z |
| 6 | 6 | CUST006 |  | 4.53 | 0 | 2026-02-23T18:36:16.327Z |
| 7 | 7 | CUST007 |  | 4.41 | 0 | 2026-02-23T18:36:16.961Z |
| 8 | 8 | CUST008 |  | 4.34 | 0 | 2026-02-23T18:36:17.581Z |
| 9 | 9 | CUST009 |  | 4.63 | 0 | 2026-02-23T18:36:18.211Z |
| 10 | 10 | CUST010 |  | 4.96 | 0 | 2026-02-23T18:36:18.817Z |
| 11 | 11 | CUST011 |  | 4.88 | 0 | 2026-02-23T18:36:19.427Z |
| 12 | 12 | CUST012 |  | 4.80 | 0 | 2026-02-23T18:36:20.062Z |
| 13 | 13 | CUST013 |  | 4.10 | 0 | 2026-02-23T18:36:23.060Z |
| 14 | 14 | CUST014 |  | 4.01 | 0 | 2026-02-23T18:36:29.407Z |
| 15 | 15 | CUST015 |  | 4.49 | 0 | 2026-02-23T18:36:30.017Z |
| 16 | 16 | CUST016 |  | 4.51 | 0 | 2026-02-23T18:36:30.670Z |
| 17 | 17 | CUST017 |  | 4.41 | 0 | 2026-02-23T18:36:31.938Z |
| 18 | 18 | CUST018 |  | 4.69 | 0 | 2026-02-23T18:36:32.715Z |
| 19 | 19 | CUST019 |  | 4.01 | 0 | 2026-02-23T18:36:33.361Z |
| 20 | 20 | CUST020 |  | 4.88 | 0 | 2026-02-23T18:36:34.071Z |

---

## users.driver

**Nombre d'enregistrements:** 15

| ID | user | national_id | driver_license | photo | plate_number | rating | is_available | total_rides | current_latitude | current_longitude | is_self_managed | own_motorcycle_brand | own_motorcycle_color | created_at |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 21 | DRV001-NAT | DRV001 |  | null | 4.34 | False | 0 | -4.46798731 | 15.33204503 | False | null | null | 2026-02-23T18:36:34.705Z |
| 2 | 22 | DRV002-NAT | DRV002 |  | null | 4.98 | True | 0 | -4.47471077 | 15.26067648 | False | null | null | 2026-02-23T18:36:35.364Z |
| 3 | 23 | DRV003-NAT | DRV003 |  | null | 4.73 | True | 0 | -4.46794478 | 15.25675538 | False | null | null | 2026-02-23T18:36:36.004Z |
| 4 | 24 | DRV004-NAT | DRV004 |  | null | 4.35 | True | 0 | -4.34237539 | 15.39052385 | False | null | null | 2026-02-23T18:36:36.640Z |
| 5 | 25 | DRV005-NAT | DRV005 |  | null | 4.98 | True | 0 | -4.35284652 | 15.28072483 | False | null | null | 2026-02-23T18:36:37.264Z |
| 6 | 26 | DRV006-NAT | DRV006 |  | null | 4.42 | True | 0 | -4.48195224 | 15.29052553 | False | null | null | 2026-02-23T18:36:38.048Z |
| 7 | 27 | DRV007-NAT | DRV007 |  | null | 4.67 | False | 0 | -4.26097311 | 15.26580787 | False | null | null | 2026-02-23T18:36:38.701Z |
| 8 | 28 | DRV008-NAT | DRV008 |  | null | 4.52 | False | 0 | -4.47961313 | 15.33303200 | False | null | null | 2026-02-23T18:36:39.347Z |
| 9 | 29 | DRV009-NAT | DRV009 |  | null | 4.26 | True | 0 | -4.44376496 | 15.22967086 | False | null | null | 2026-02-23T18:36:40.009Z |
| 10 | 30 | DRV010-NAT | DRV010 |  | null | 4.38 | False | 0 | -4.47043752 | 15.24345015 | False | null | null | 2026-02-23T18:36:40.665Z |
| 11 | 31 | DRV011-NAT | DRV011 |  | null | 4.77 | True | 0 | -4.29308951 | 15.27711538 | False | null | null | 2026-02-23T18:36:41.308Z |
| 12 | 32 | DRV012-NAT | DRV012 |  | null | 4.93 | False | 0 | -4.37208653 | 15.39837781 | False | null | null | 2026-02-23T18:36:41.954Z |
| 13 | 33 | DRV013-NAT | DRV013 |  | null | 4.22 | True | 0 | -4.39985616 | 15.24798769 | False | null | null | 2026-02-23T18:36:42.567Z |
| 14 | 34 | DRV014-NAT | DRV014 |  | null | 4.13 | True | 0 | -4.45849620 | 15.23361566 | False | null | null | 2026-02-23T18:36:43.388Z |
| 15 | 35 | DRV015-NAT | DRV015 |  | null | 4.10 | False | 0 | -4.34555972 | 15.39586333 | False | null | null | 2026-02-23T18:36:44.123Z |

---

## users.historicalcustomer

**Nombre d'enregistrements:** 20

| ID | id | national_id | photo | rating | total_rides | created_at | user | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | CUST001 |  | 4.56 | 0 | 2026-02-23T18:35:32.053Z | 1 | 2026-02-23T18:35:32.054Z | null | + | null |
| 2 | 2 | CUST002 |  | 4.29 | 0 | 2026-02-23T18:36:13.725Z | 2 | 2026-02-23T18:36:13.726Z | null | + | null |
| 3 | 3 | CUST003 |  | 4.21 | 0 | 2026-02-23T18:36:14.328Z | 3 | 2026-02-23T18:36:14.328Z | null | + | null |
| 4 | 4 | CUST004 |  | 4.73 | 0 | 2026-02-23T18:36:15.028Z | 4 | 2026-02-23T18:36:15.028Z | null | + | null |
| 5 | 5 | CUST005 |  | 4.46 | 0 | 2026-02-23T18:36:15.678Z | 5 | 2026-02-23T18:36:15.678Z | null | + | null |
| 6 | 6 | CUST006 |  | 4.53 | 0 | 2026-02-23T18:36:16.327Z | 6 | 2026-02-23T18:36:16.327Z | null | + | null |
| 7 | 7 | CUST007 |  | 4.41 | 0 | 2026-02-23T18:36:16.961Z | 7 | 2026-02-23T18:36:16.961Z | null | + | null |
| 8 | 8 | CUST008 |  | 4.34 | 0 | 2026-02-23T18:36:17.581Z | 8 | 2026-02-23T18:36:17.582Z | null | + | null |
| 9 | 9 | CUST009 |  | 4.63 | 0 | 2026-02-23T18:36:18.211Z | 9 | 2026-02-23T18:36:18.211Z | null | + | null |
| 10 | 10 | CUST010 |  | 4.96 | 0 | 2026-02-23T18:36:18.817Z | 10 | 2026-02-23T18:36:18.817Z | null | + | null |
| 11 | 11 | CUST011 |  | 4.88 | 0 | 2026-02-23T18:36:19.427Z | 11 | 2026-02-23T18:36:19.427Z | null | + | null |
| 12 | 12 | CUST012 |  | 4.80 | 0 | 2026-02-23T18:36:20.062Z | 12 | 2026-02-23T18:36:20.062Z | null | + | null |
| 13 | 13 | CUST013 |  | 4.10 | 0 | 2026-02-23T18:36:23.060Z | 13 | 2026-02-23T18:36:23.061Z | null | + | null |
| 14 | 14 | CUST014 |  | 4.01 | 0 | 2026-02-23T18:36:29.407Z | 14 | 2026-02-23T18:36:29.407Z | null | + | null |
| 15 | 15 | CUST015 |  | 4.49 | 0 | 2026-02-23T18:36:30.017Z | 15 | 2026-02-23T18:36:30.018Z | null | + | null |
| 16 | 16 | CUST016 |  | 4.51 | 0 | 2026-02-23T18:36:30.670Z | 16 | 2026-02-23T18:36:30.670Z | null | + | null |
| 17 | 17 | CUST017 |  | 4.41 | 0 | 2026-02-23T18:36:31.938Z | 17 | 2026-02-23T18:36:31.938Z | null | + | null |
| 18 | 18 | CUST018 |  | 4.69 | 0 | 2026-02-23T18:36:32.715Z | 18 | 2026-02-23T18:36:32.717Z | null | + | null |
| 19 | 19 | CUST019 |  | 4.01 | 0 | 2026-02-23T18:36:33.361Z | 19 | 2026-02-23T18:36:33.361Z | null | + | null |
| 20 | 20 | CUST020 |  | 4.88 | 0 | 2026-02-23T18:36:34.071Z | 20 | 2026-02-23T18:36:34.072Z | null | + | null |

---

## users.historicaldriver

**Nombre d'enregistrements:** 15

| ID | id | national_id | driver_license | photo | plate_number | rating | is_available | total_rides | current_latitude | current_longitude | is_self_managed | own_motorcycle_brand | own_motorcycle_color | created_at | user | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | DRV001-NAT | DRV001 |  | null | 4.34 | False | 0 | -4.46798731 | 15.33204503 | False | null | null | 2026-02-23T18:36:34.705Z | 21 | 2026-02-23T18:36:34.705Z | null | + | null |
| 2 | 2 | DRV002-NAT | DRV002 |  | null | 4.98 | True | 0 | -4.47471077 | 15.26067648 | False | null | null | 2026-02-23T18:36:35.364Z | 22 | 2026-02-23T18:36:35.365Z | null | + | null |
| 3 | 3 | DRV003-NAT | DRV003 |  | null | 4.73 | True | 0 | -4.46794478 | 15.25675538 | False | null | null | 2026-02-23T18:36:36.004Z | 23 | 2026-02-23T18:36:36.005Z | null | + | null |
| 4 | 4 | DRV004-NAT | DRV004 |  | null | 4.35 | True | 0 | -4.34237539 | 15.39052385 | False | null | null | 2026-02-23T18:36:36.640Z | 24 | 2026-02-23T18:36:36.640Z | null | + | null |
| 5 | 5 | DRV005-NAT | DRV005 |  | null | 4.98 | True | 0 | -4.35284652 | 15.28072483 | False | null | null | 2026-02-23T18:36:37.264Z | 25 | 2026-02-23T18:36:37.265Z | null | + | null |
| 6 | 6 | DRV006-NAT | DRV006 |  | null | 4.42 | True | 0 | -4.48195224 | 15.29052553 | False | null | null | 2026-02-23T18:36:38.048Z | 26 | 2026-02-23T18:36:38.048Z | null | + | null |
| 7 | 7 | DRV007-NAT | DRV007 |  | null | 4.67 | False | 0 | -4.26097311 | 15.26580787 | False | null | null | 2026-02-23T18:36:38.701Z | 27 | 2026-02-23T18:36:38.702Z | null | + | null |
| 8 | 8 | DRV008-NAT | DRV008 |  | null | 4.52 | False | 0 | -4.47961313 | 15.33303200 | False | null | null | 2026-02-23T18:36:39.347Z | 28 | 2026-02-23T18:36:39.347Z | null | + | null |
| 9 | 9 | DRV009-NAT | DRV009 |  | null | 4.26 | True | 0 | -4.44376496 | 15.22967086 | False | null | null | 2026-02-23T18:36:40.009Z | 29 | 2026-02-23T18:36:40.010Z | null | + | null |
| 10 | 10 | DRV010-NAT | DRV010 |  | null | 4.38 | False | 0 | -4.47043752 | 15.24345015 | False | null | null | 2026-02-23T18:36:40.665Z | 30 | 2026-02-23T18:36:40.666Z | null | + | null |
| 11 | 11 | DRV011-NAT | DRV011 |  | null | 4.77 | True | 0 | -4.29308951 | 15.27711538 | False | null | null | 2026-02-23T18:36:41.308Z | 31 | 2026-02-23T18:36:41.308Z | null | + | null |
| 12 | 12 | DRV012-NAT | DRV012 |  | null | 4.93 | False | 0 | -4.37208653 | 15.39837781 | False | null | null | 2026-02-23T18:36:41.954Z | 32 | 2026-02-23T18:36:41.954Z | null | + | null |
| 13 | 13 | DRV013-NAT | DRV013 |  | null | 4.22 | True | 0 | -4.39985616 | 15.24798769 | False | null | null | 2026-02-23T18:36:42.567Z | 33 | 2026-02-23T18:36:42.567Z | null | + | null |
| 14 | 14 | DRV014-NAT | DRV014 |  | null | 4.13 | True | 0 | -4.45849620 | 15.23361566 | False | null | null | 2026-02-23T18:36:43.388Z | 34 | 2026-02-23T18:36:43.389Z | null | + | null |
| 15 | 15 | DRV015-NAT | DRV015 |  | null | 4.10 | False | 0 | -4.34555972 | 15.39586333 | False | null | null | 2026-02-23T18:36:44.123Z | 35 | 2026-02-23T18:36:44.124Z | null | + | null |

---

## users.historicalowner

**Nombre d'enregistrements:** 5

| ID | id | national_id | photo | company_name | created_at | user | history_date | history_change_reason | history_type | history_user |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | OWN001 |  | Wewa Motos 1 SARL | 2026-02-23T18:36:44.889Z | 36 | 2026-02-23T18:36:44.889Z | null | + | null |
| 2 | 2 | OWN002 |  | Wewa Motos 2 SARL | 2026-02-23T18:36:45.557Z | 37 | 2026-02-23T18:36:45.557Z | null | + | null |
| 3 | 3 | OWN003 |  | Wewa Motos 3 SARL | 2026-02-23T18:36:46.186Z | 38 | 2026-02-23T18:36:46.187Z | null | + | null |
| 4 | 4 | OWN004 |  | Wewa Motos 4 SARL | 2026-02-23T18:36:46.845Z | 39 | 2026-02-23T18:36:46.846Z | null | + | null |
| 5 | 5 | OWN005 |  | Wewa Motos 5 SARL | 2026-02-23T18:36:47.436Z | 40 | 2026-02-23T18:36:47.436Z | null | + | null |

---

## users.historicaluser

**Nombre d'enregistrements:** 86

| ID | id | is_superuser | username | email | phone | role | is_verified | is_active | is_staff | created_at | updated_at | history_user_id | history_date | history_change_reason | history_type |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | False |  | customer1@wewa.com | +243999110001 | CUSTOMER | True | True | False | 2026-02-23T18:35:31.486Z | 2026-02-23T18:35:31.486Z | null | 2026-02-23T18:35:31.488Z | null | + |
| 2 | 1 | False |  | customer1@wewa.com | +243999110001 | CUSTOMER | True | True | False | 2026-02-23T18:35:31.486Z | 2026-02-23T18:35:31.948Z | null | 2026-02-23T18:35:31.999Z | null | ~ |
| 3 | 2 | False | customer2 | customer2@wewa.com | +243999110002 | CUSTOMER | True | True | False | 2026-02-23T18:36:13.026Z | 2026-02-23T18:36:13.026Z | null | 2026-02-23T18:36:13.027Z | null | + |
| 4 | 2 | False | customer2 | customer2@wewa.com | +243999110002 | CUSTOMER | True | True | False | 2026-02-23T18:36:13.026Z | 2026-02-23T18:36:13.641Z | null | 2026-02-23T18:36:13.679Z | null | ~ |
| 5 | 3 | False | customer3 | customer3@wewa.com | +243999110003 | CUSTOMER | True | True | False | 2026-02-23T18:36:13.775Z | 2026-02-23T18:36:13.775Z | null | 2026-02-23T18:36:13.775Z | null | + |
| 6 | 3 | False | customer3 | customer3@wewa.com | +243999110003 | CUSTOMER | True | True | False | 2026-02-23T18:36:13.775Z | 2026-02-23T18:36:14.226Z | null | 2026-02-23T18:36:14.289Z | null | ~ |
| 7 | 4 | False | customer4 | customer4@wewa.com | +243999110004 | CUSTOMER | True | True | False | 2026-02-23T18:36:14.373Z | 2026-02-23T18:36:14.373Z | null | 2026-02-23T18:36:14.378Z | null | + |
| 8 | 4 | False | customer4 | customer4@wewa.com | +243999110004 | CUSTOMER | True | True | False | 2026-02-23T18:36:14.373Z | 2026-02-23T18:36:14.901Z | null | 2026-02-23T18:36:14.989Z | null | ~ |
| 9 | 5 | False | customer5 | customer5@wewa.com | +243999110005 | CUSTOMER | True | True | False | 2026-02-23T18:36:15.058Z | 2026-02-23T18:36:15.058Z | null | 2026-02-23T18:36:15.058Z | null | + |
| 10 | 5 | False | customer5 | customer5@wewa.com | +243999110005 | CUSTOMER | True | True | False | 2026-02-23T18:36:15.058Z | 2026-02-23T18:36:15.560Z | null | 2026-02-23T18:36:15.639Z | null | ~ |
| 11 | 6 | False | customer6 | customer6@wewa.com | +243999110006 | CUSTOMER | True | True | False | 2026-02-23T18:36:15.709Z | 2026-02-23T18:36:15.709Z | null | 2026-02-23T18:36:15.709Z | null | + |
| 12 | 6 | False | customer6 | customer6@wewa.com | +243999110006 | CUSTOMER | True | True | False | 2026-02-23T18:36:15.709Z | 2026-02-23T18:36:16.214Z | null | 2026-02-23T18:36:16.288Z | null | ~ |
| 13 | 7 | False | customer7 | customer7@wewa.com | +243999110007 | CUSTOMER | True | True | False | 2026-02-23T18:36:16.356Z | 2026-02-23T18:36:16.356Z | null | 2026-02-23T18:36:16.356Z | null | + |
| 14 | 7 | False | customer7 | customer7@wewa.com | +243999110007 | CUSTOMER | True | True | False | 2026-02-23T18:36:16.356Z | 2026-02-23T18:36:16.865Z | null | 2026-02-23T18:36:16.920Z | null | ~ |
| 15 | 8 | False | customer8 | customer8@wewa.com | +243999110008 | CUSTOMER | True | True | False | 2026-02-23T18:36:17.023Z | 2026-02-23T18:36:17.023Z | null | 2026-02-23T18:36:17.023Z | null | + |
| 16 | 8 | False | customer8 | customer8@wewa.com | +243999110008 | CUSTOMER | True | True | False | 2026-02-23T18:36:17.023Z | 2026-02-23T18:36:17.507Z | null | 2026-02-23T18:36:17.541Z | null | ~ |
| 17 | 9 | False | customer9 | customer9@wewa.com | +243999110009 | CUSTOMER | True | True | False | 2026-02-23T18:36:17.613Z | 2026-02-23T18:36:17.613Z | null | 2026-02-23T18:36:17.613Z | null | + |
| 18 | 9 | False | customer9 | customer9@wewa.com | +243999110009 | CUSTOMER | True | True | False | 2026-02-23T18:36:17.613Z | 2026-02-23T18:36:18.106Z | null | 2026-02-23T18:36:18.171Z | null | ~ |
| 19 | 10 | False | customer10 | customer10@wewa.com | +243999110010 | CUSTOMER | True | True | False | 2026-02-23T18:36:18.241Z | 2026-02-23T18:36:18.241Z | null | 2026-02-23T18:36:18.241Z | null | + |
| 20 | 10 | False | customer10 | customer10@wewa.com | +243999110010 | CUSTOMER | True | True | False | 2026-02-23T18:36:18.241Z | 2026-02-23T18:36:18.731Z | null | 2026-02-23T18:36:18.778Z | null | ~ |
| 21 | 11 | False | customer11 | customer11@wewa.com | +243999110011 | CUSTOMER | True | True | False | 2026-02-23T18:36:18.847Z | 2026-02-23T18:36:18.847Z | null | 2026-02-23T18:36:18.847Z | null | + |
| 22 | 11 | False | customer11 | customer11@wewa.com | +243999110011 | CUSTOMER | True | True | False | 2026-02-23T18:36:18.847Z | 2026-02-23T18:36:19.347Z | null | 2026-02-23T18:36:19.388Z | null | ~ |
| 23 | 12 | False | customer12 | customer12@wewa.com | +243999110012 | CUSTOMER | True | True | False | 2026-02-23T18:36:19.456Z | 2026-02-23T18:36:19.456Z | null | 2026-02-23T18:36:19.457Z | null | + |
| 24 | 12 | False | customer12 | customer12@wewa.com | +243999110012 | CUSTOMER | True | True | False | 2026-02-23T18:36:19.456Z | 2026-02-23T18:36:19.962Z | null | 2026-02-23T18:36:20.008Z | null | ~ |
| 25 | 13 | False | customer13 | customer13@wewa.com | +243999110013 | CUSTOMER | True | True | False | 2026-02-23T18:36:20.092Z | 2026-02-23T18:36:20.093Z | null | 2026-02-23T18:36:20.093Z | null | + |
| 26 | 13 | False | customer13 | customer13@wewa.com | +243999110013 | CUSTOMER | True | True | False | 2026-02-23T18:36:20.092Z | 2026-02-23T18:36:20.588Z | null | 2026-02-23T18:36:22.290Z | null | ~ |
| 27 | 14 | False | customer14 | customer14@wewa.com | +243999110014 | CUSTOMER | True | True | False | 2026-02-23T18:36:24.116Z | 2026-02-23T18:36:24.116Z | null | 2026-02-23T18:36:24.117Z | null | + |
| 28 | 14 | False | customer14 | customer14@wewa.com | +243999110014 | CUSTOMER | True | True | False | 2026-02-23T18:36:24.116Z | 2026-02-23T18:36:25.600Z | null | 2026-02-23T18:36:27.715Z | null | ~ |
| 29 | 15 | False | customer15 | customer15@wewa.com | +243999110015 | CUSTOMER | True | True | False | 2026-02-23T18:36:29.438Z | 2026-02-23T18:36:29.438Z | null | 2026-02-23T18:36:29.438Z | null | + |
| 30 | 15 | False | customer15 | customer15@wewa.com | +243999110015 | CUSTOMER | True | True | False | 2026-02-23T18:36:29.438Z | 2026-02-23T18:36:29.908Z | null | 2026-02-23T18:36:29.977Z | null | ~ |
| 31 | 16 | False | customer16 | customer16@wewa.com | +243999110016 | CUSTOMER | True | True | False | 2026-02-23T18:36:30.073Z | 2026-02-23T18:36:30.073Z | null | 2026-02-23T18:36:30.074Z | null | + |
| 32 | 16 | False | customer16 | customer16@wewa.com | +243999110016 | CUSTOMER | True | True | False | 2026-02-23T18:36:30.073Z | 2026-02-23T18:36:30.561Z | null | 2026-02-23T18:36:30.617Z | null | ~ |
| 33 | 17 | False | customer17 | customer17@wewa.com | +243999110017 | CUSTOMER | True | True | False | 2026-02-23T18:36:30.701Z | 2026-02-23T18:36:30.701Z | null | 2026-02-23T18:36:30.701Z | null | + |
| 34 | 17 | False | customer17 | customer17@wewa.com | +243999110017 | CUSTOMER | True | True | False | 2026-02-23T18:36:30.701Z | 2026-02-23T18:36:31.177Z | null | 2026-02-23T18:36:31.885Z | null | ~ |
| 35 | 18 | False | customer18 | customer18@wewa.com | +243999110018 | CUSTOMER | True | True | False | 2026-02-23T18:36:31.968Z | 2026-02-23T18:36:31.968Z | null | 2026-02-23T18:36:31.968Z | null | + |
| 36 | 18 | False | customer18 | customer18@wewa.com | +243999110018 | CUSTOMER | True | True | False | 2026-02-23T18:36:31.968Z | 2026-02-23T18:36:32.473Z | null | 2026-02-23T18:36:32.675Z | null | ~ |
| 37 | 19 | False | customer19 | customer19@wewa.com | +243999110019 | CUSTOMER | True | True | False | 2026-02-23T18:36:32.773Z | 2026-02-23T18:36:32.773Z | null | 2026-02-23T18:36:32.773Z | null | + |
| 38 | 19 | False | customer19 | customer19@wewa.com | +243999110019 | CUSTOMER | True | True | False | 2026-02-23T18:36:32.773Z | 2026-02-23T18:36:33.263Z | null | 2026-02-23T18:36:33.321Z | null | ~ |
| 39 | 20 | False | customer20 | customer20@wewa.com | +243999110020 | CUSTOMER | True | True | False | 2026-02-23T18:36:33.404Z | 2026-02-23T18:36:33.404Z | null | 2026-02-23T18:36:33.404Z | null | + |
| 40 | 20 | False | customer20 | customer20@wewa.com | +243999110020 | CUSTOMER | True | True | False | 2026-02-23T18:36:33.404Z | 2026-02-23T18:36:33.988Z | null | 2026-02-23T18:36:34.032Z | null | ~ |
| 41 | 21 | False | driver1 | driver1@wewa.com | +243999220001 | DRIVER | True | True | False | 2026-02-23T18:36:34.102Z | 2026-02-23T18:36:34.102Z | null | 2026-02-23T18:36:34.103Z | null | + |
| 42 | 21 | False | driver1 | driver1@wewa.com | +243999220001 | DRIVER | True | True | False | 2026-02-23T18:36:34.102Z | 2026-02-23T18:36:34.589Z | null | 2026-02-23T18:36:34.665Z | null | ~ |
| 43 | 22 | False | driver2 | driver2@wewa.com | +243999220002 | DRIVER | True | True | False | 2026-02-23T18:36:34.766Z | 2026-02-23T18:36:34.766Z | null | 2026-02-23T18:36:34.767Z | null | + |
| 44 | 22 | False | driver2 | driver2@wewa.com | +243999220002 | DRIVER | True | True | False | 2026-02-23T18:36:34.766Z | 2026-02-23T18:36:35.255Z | null | 2026-02-23T18:36:35.325Z | null | ~ |
| 45 | 23 | False | driver3 | driver3@wewa.com | +243999220003 | DRIVER | True | True | False | 2026-02-23T18:36:35.399Z | 2026-02-23T18:36:35.399Z | null | 2026-02-23T18:36:35.400Z | null | + |
| 46 | 23 | False | driver3 | driver3@wewa.com | +243999220003 | DRIVER | True | True | False | 2026-02-23T18:36:35.399Z | 2026-02-23T18:36:35.893Z | null | 2026-02-23T18:36:35.964Z | null | ~ |
| 47 | 24 | False | driver4 | driver4@wewa.com | +243999220004 | DRIVER | True | True | False | 2026-02-23T18:36:36.039Z | 2026-02-23T18:36:36.039Z | null | 2026-02-23T18:36:36.040Z | null | + |
| 48 | 24 | False | driver4 | driver4@wewa.com | +243999220004 | DRIVER | True | True | False | 2026-02-23T18:36:36.039Z | 2026-02-23T18:36:36.556Z | null | 2026-02-23T18:36:36.600Z | null | ~ |
| 49 | 25 | False | driver5 | driver5@wewa.com | +243999220005 | DRIVER | True | True | False | 2026-02-23T18:36:36.675Z | 2026-02-23T18:36:36.675Z | null | 2026-02-23T18:36:36.675Z | null | + |
| 50 | 25 | False | driver5 | driver5@wewa.com | +243999220005 | DRIVER | True | True | False | 2026-02-23T18:36:36.675Z | 2026-02-23T18:36:37.172Z | null | 2026-02-23T18:36:37.225Z | null | ~ |

*... et 36 autres enregistrements*

---

## users.owner

**Nombre d'enregistrements:** 5

| ID | user | national_id | photo | company_name | created_at |
|---|---|---|---|---|---|
| 1 | 36 | OWN001 |  | Wewa Motos 1 SARL | 2026-02-23T18:36:44.889Z |
| 2 | 37 | OWN002 |  | Wewa Motos 2 SARL | 2026-02-23T18:36:45.557Z |
| 3 | 38 | OWN003 |  | Wewa Motos 3 SARL | 2026-02-23T18:36:46.186Z |
| 4 | 39 | OWN004 |  | Wewa Motos 4 SARL | 2026-02-23T18:36:46.845Z |
| 5 | 40 | OWN005 |  | Wewa Motos 5 SARL | 2026-02-23T18:36:47.436Z |

---

## users.user

**Nombre d'enregistrements:** 43

| ID | password | last_login | is_superuser | username | email | phone | role | is_verified | is_active | is_staff | created_at | updated_at | groups | user_permissions |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pbkdf2_sha256$720000$Lw6H3vDa1seFIguzrkFNOh$ezi... | null | False |  | customer1@wewa.com | +243999110001 | CUSTOMER | True | True | False | 2026-02-23T18:35:31.486Z | 2026-02-23T18:35:31.948Z | [] | [] |
| 2 | pbkdf2_sha256$720000$EArwv4eZXJ6MtxIq461LVP$Fq1... | null | False | customer2 | customer2@wewa.com | +243999110002 | CUSTOMER | True | True | False | 2026-02-23T18:36:13.026Z | 2026-02-23T18:36:13.641Z | [] | [] |
| 3 | pbkdf2_sha256$720000$cYEbh0Hx9NDtgqj8dTR97o$ur9... | null | False | customer3 | customer3@wewa.com | +243999110003 | CUSTOMER | True | True | False | 2026-02-23T18:36:13.775Z | 2026-02-23T18:36:14.226Z | [] | [] |
| 4 | pbkdf2_sha256$720000$uOnCBARqzIdRDuM8O5I9pr$BEd... | null | False | customer4 | customer4@wewa.com | +243999110004 | CUSTOMER | True | True | False | 2026-02-23T18:36:14.373Z | 2026-02-23T18:36:14.901Z | [] | [] |
| 5 | pbkdf2_sha256$720000$VMIXD2E4Tkd3mhhkyBgiAY$1ME... | null | False | customer5 | customer5@wewa.com | +243999110005 | CUSTOMER | True | True | False | 2026-02-23T18:36:15.058Z | 2026-02-23T18:36:15.560Z | [] | [] |
| 6 | pbkdf2_sha256$720000$YjAriKXMyvt1Al8UUY10iw$kAi... | null | False | customer6 | customer6@wewa.com | +243999110006 | CUSTOMER | True | True | False | 2026-02-23T18:36:15.709Z | 2026-02-23T18:36:16.214Z | [] | [] |
| 7 | pbkdf2_sha256$720000$ebHoWSEXZ94dJfV0oNzUrB$UG4... | null | False | customer7 | customer7@wewa.com | +243999110007 | CUSTOMER | True | True | False | 2026-02-23T18:36:16.356Z | 2026-02-23T18:36:16.865Z | [] | [] |
| 8 | pbkdf2_sha256$720000$btLJYQ0IVL7SUD86p9EejK$Wq4... | null | False | customer8 | customer8@wewa.com | +243999110008 | CUSTOMER | True | True | False | 2026-02-23T18:36:17.023Z | 2026-02-23T18:36:17.507Z | [] | [] |
| 9 | pbkdf2_sha256$720000$OclAdb0Bgz6taLLuHOXloA$Hxt... | null | False | customer9 | customer9@wewa.com | +243999110009 | CUSTOMER | True | True | False | 2026-02-23T18:36:17.613Z | 2026-02-23T18:36:18.106Z | [] | [] |
| 10 | pbkdf2_sha256$720000$m9Pf0VKKz7aSVorKImglBX$WNj... | null | False | customer10 | customer10@wewa.com | +243999110010 | CUSTOMER | True | True | False | 2026-02-23T18:36:18.241Z | 2026-02-23T18:36:18.731Z | [] | [] |
| 11 | pbkdf2_sha256$720000$Ggt8UgKGoP5ednvWm9y263$arl... | null | False | customer11 | customer11@wewa.com | +243999110011 | CUSTOMER | True | True | False | 2026-02-23T18:36:18.847Z | 2026-02-23T18:36:19.347Z | [] | [] |
| 12 | pbkdf2_sha256$720000$T3Ub3OpIoK4OzZWbItLt1M$dhc... | null | False | customer12 | customer12@wewa.com | +243999110012 | CUSTOMER | True | True | False | 2026-02-23T18:36:19.456Z | 2026-02-23T18:36:19.962Z | [] | [] |
| 13 | pbkdf2_sha256$720000$EvcUddpKWDIP7cWk5FNx7l$Owc... | null | False | customer13 | customer13@wewa.com | +243999110013 | CUSTOMER | True | True | False | 2026-02-23T18:36:20.092Z | 2026-02-23T18:36:20.588Z | [] | [] |
| 14 | pbkdf2_sha256$720000$f58ib9qGFdgXEWk8JxfsEz$sic... | null | False | customer14 | customer14@wewa.com | +243999110014 | CUSTOMER | True | True | False | 2026-02-23T18:36:24.116Z | 2026-02-23T18:36:25.600Z | [] | [] |
| 15 | pbkdf2_sha256$720000$xItwr7ptdX1G0feTmyOWWl$rNA... | null | False | customer15 | customer15@wewa.com | +243999110015 | CUSTOMER | True | True | False | 2026-02-23T18:36:29.438Z | 2026-02-23T18:36:29.908Z | [] | [] |
| 16 | pbkdf2_sha256$720000$rz3xrDI13q5gIm5WDal4vE$+s/... | null | False | customer16 | customer16@wewa.com | +243999110016 | CUSTOMER | True | True | False | 2026-02-23T18:36:30.073Z | 2026-02-23T18:36:30.561Z | [] | [] |
| 17 | pbkdf2_sha256$720000$HoScbzFYUjR2Sb3VDoCcL4$40+... | null | False | customer17 | customer17@wewa.com | +243999110017 | CUSTOMER | True | True | False | 2026-02-23T18:36:30.701Z | 2026-02-23T18:36:31.177Z | [] | [] |
| 18 | pbkdf2_sha256$720000$Y8diSNX4OY1lDf8FnH4Pf2$tLv... | null | False | customer18 | customer18@wewa.com | +243999110018 | CUSTOMER | True | True | False | 2026-02-23T18:36:31.968Z | 2026-02-23T18:36:32.473Z | [] | [] |
| 19 | pbkdf2_sha256$720000$Y5IeHy5Zl68iw4Vipj5C47$mND... | null | False | customer19 | customer19@wewa.com | +243999110019 | CUSTOMER | True | True | False | 2026-02-23T18:36:32.773Z | 2026-02-23T18:36:33.263Z | [] | [] |
| 20 | pbkdf2_sha256$720000$yRB0PhpiTNBQpb3xrnHRGv$lbo... | null | False | customer20 | customer20@wewa.com | +243999110020 | CUSTOMER | True | True | False | 2026-02-23T18:36:33.404Z | 2026-02-23T18:36:33.988Z | [] | [] |
| 21 | pbkdf2_sha256$720000$1YmF8GMLB1eS4bgrW3C9t4$K6o... | null | False | driver1 | driver1@wewa.com | +243999220001 | DRIVER | True | True | False | 2026-02-23T18:36:34.102Z | 2026-02-23T18:36:34.589Z | [] | [] |
| 22 | pbkdf2_sha256$720000$aptzJtsHsWBbHG07wwIT3b$mio... | null | False | driver2 | driver2@wewa.com | +243999220002 | DRIVER | True | True | False | 2026-02-23T18:36:34.766Z | 2026-02-23T18:36:35.255Z | [] | [] |
| 23 | pbkdf2_sha256$720000$9XwIIhD7RUu8vLx1iGol2W$qYa... | null | False | driver3 | driver3@wewa.com | +243999220003 | DRIVER | True | True | False | 2026-02-23T18:36:35.399Z | 2026-02-23T18:36:35.893Z | [] | [] |
| 24 | pbkdf2_sha256$720000$qrETQLyfuWYbU6RFTBDC45$t9V... | null | False | driver4 | driver4@wewa.com | +243999220004 | DRIVER | True | True | False | 2026-02-23T18:36:36.039Z | 2026-02-23T18:36:36.556Z | [] | [] |
| 25 | pbkdf2_sha256$720000$xfO4IVfgPutiL5VQvgDTgI$/xV... | null | False | driver5 | driver5@wewa.com | +243999220005 | DRIVER | True | True | False | 2026-02-23T18:36:36.675Z | 2026-02-23T18:36:37.172Z | [] | [] |
| 26 | pbkdf2_sha256$720000$dRxD404zsKs7PBnCfP3Gb3$TKq... | null | False | driver6 | driver6@wewa.com | +243999220006 | DRIVER | True | True | False | 2026-02-23T18:36:37.310Z | 2026-02-23T18:36:37.820Z | [] | [] |
| 27 | pbkdf2_sha256$720000$s1PuFX6HgzvRTwKov80qQx$Nat... | null | False | driver7 | driver7@wewa.com | +243999220007 | DRIVER | True | True | False | 2026-02-23T18:36:38.101Z | 2026-02-23T18:36:38.598Z | [] | [] |
| 28 | pbkdf2_sha256$720000$hmk4NvsRwyxk3Dtpb1omvB$mgc... | null | False | driver8 | driver8@wewa.com | +243999220008 | DRIVER | True | True | False | 2026-02-23T18:36:38.742Z | 2026-02-23T18:36:39.253Z | [] | [] |
| 29 | pbkdf2_sha256$720000$qtaATcipzrAAfHkpLZYgFJ$8Uz... | null | False | driver9 | driver9@wewa.com | +243999220009 | DRIVER | True | True | False | 2026-02-23T18:36:39.387Z | 2026-02-23T18:36:39.891Z | [] | [] |
| 30 | pbkdf2_sha256$720000$NUboRfdVpKVgNtRzcSjLN3$eUB... | null | False | driver10 | driver10@wewa.com | +243999220010 | DRIVER | True | True | False | 2026-02-23T18:36:40.061Z | 2026-02-23T18:36:40.579Z | [] | [] |
| 31 | pbkdf2_sha256$720000$xafLsoRuWECjDv4A8FlwUe$0Lh... | null | False | driver11 | driver11@wewa.com | +243999220011 | DRIVER | True | True | False | 2026-02-23T18:36:40.700Z | 2026-02-23T18:36:41.210Z | [] | [] |
| 32 | pbkdf2_sha256$720000$OIy806N86AakfHxyqHQNj6$wPx... | null | False | driver12 | driver12@wewa.com | +243999220012 | DRIVER | True | True | False | 2026-02-23T18:36:41.359Z | 2026-02-23T18:36:41.862Z | [] | [] |
| 33 | pbkdf2_sha256$720000$j3UxjPQJOp8EHm7AGf7iwb$aoU... | null | False | driver13 | driver13@wewa.com | +243999220013 | DRIVER | True | True | False | 2026-02-23T18:36:41.988Z | 2026-02-23T18:36:42.488Z | [] | [] |
| 34 | pbkdf2_sha256$720000$CXFkoZuCzTznSgXMPEvWNn$rJI... | null | False | driver14 | driver14@wewa.com | +243999220014 | DRIVER | True | True | False | 2026-02-23T18:36:42.601Z | 2026-02-23T18:36:43.112Z | [] | [] |
| 35 | pbkdf2_sha256$720000$XYlCKjFEJZtZoDfefWf11h$Oam... | null | False | driver15 | driver15@wewa.com | +243999220015 | DRIVER | True | True | False | 2026-02-23T18:36:43.424Z | 2026-02-23T18:36:43.923Z | [] | [] |
| 36 | pbkdf2_sha256$720000$gZeaqNPnVQOU1zgU6mDlSy$Qt4... | null | False | owner1 | owner1@wewa.com | +243999330001 | OWNER | True | True | False | 2026-02-23T18:36:44.158Z | 2026-02-23T18:36:44.789Z | [] | [] |
| 37 | pbkdf2_sha256$720000$eF6Ml88IBMBpwZhxjrvFmn$/08... | null | False | owner2 | owner2@wewa.com | +243999330002 | OWNER | True | True | False | 2026-02-23T18:36:44.945Z | 2026-02-23T18:36:45.445Z | [] | [] |
| 38 | pbkdf2_sha256$720000$vbIJophWSaQtulGWRxDEg9$eNC... | null | False | owner3 | owner3@wewa.com | +243999330003 | OWNER | True | True | False | 2026-02-23T18:36:45.588Z | 2026-02-23T18:36:46.084Z | [] | [] |
| 39 | pbkdf2_sha256$720000$RYYcfrjBDHKZcbfZtK7ujF$hFi... | null | False | owner4 | owner4@wewa.com | +243999330004 | OWNER | True | True | False | 2026-02-23T18:36:46.243Z | 2026-02-23T18:36:46.733Z | [] | [] |
| 40 | pbkdf2_sha256$720000$3R1sJAEqLxsyaupPFHnjkn$BBF... | null | False | owner5 | owner5@wewa.com | +243999330005 | OWNER | True | True | False | 2026-02-23T18:36:46.876Z | 2026-02-23T18:36:47.344Z | [] | [] |
| 41 | pbkdf2_sha256$720000$NNCvcoO8falpa2aLn63yO0$h7p... | null | False | admin1 | admin1@wewa.com | +243999440001 | ADMIN | True | True | True | 2026-02-23T18:36:47.466Z | 2026-02-23T18:36:47.941Z | [] | [] |
| 42 | pbkdf2_sha256$720000$Tyg0CyUv51XluW3bRumkhV$UAj... | null | False | admin2 | admin2@wewa.com | +243999440002 | ADMIN | True | True | True | 2026-02-23T18:36:48.078Z | 2026-02-23T18:36:48.575Z | [] | [] |
| 43 | pbkdf2_sha256$720000$mYHsMm2Xqr3mwOi6Fpeyyu$Q1N... | null | False | admin3 | admin3@wewa.com | +243999440003 | ADMIN | True | True | True | 2026-02-23T18:36:48.697Z | 2026-02-23T18:36:49.192Z | [] | [] |

---

