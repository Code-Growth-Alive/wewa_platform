# 📱 Système de Notifications Complet - WEWA Platform

## ✅ Configuration Finale

### Services Externes
- ❌ **Twilio SMS** - Désactivé (commenté)
- ❌ **Firebase Push** - Désactivé (commenté)
- ✅ **Notifications internes** - Actif (base de données uniquement)

## 📋 Types de Notifications Disponibles

### 🚗 Courses (Rides)
| Type | Description | Déclencheur |
|------|-------------|-------------|
| `RIDE_REQUEST` | Nouvelle demande de course | Quand un client demande une course |
| `RIDE_ACCEPTED` | Course acceptée | Quand un chauffeur accepte |
| `RIDE_STARTED` | Course démarrée | Quand le chauffeur démarre |
| `RIDE_COMPLETED` | Course terminée | Quand la course est terminée |
| `RIDE_CANCELLED` | Course annulée | Quand annulée par client/chauffeur |

### 📦 Livraisons (Deliveries)
| Type | Description | Déclencheur |
|------|-------------|-------------|
| `DELIVERY_REQUEST` | Nouvelle demande de livraison | Quand un client demande une livraison |
| `DELIVERY_ACCEPTED` | Livraison acceptée | Quand un chauffeur accepte |
| `DELIVERY_PICKED_UP` | Colis récupéré | Quand le chauffeur récupère le colis |
| `DELIVERY_DELIVERED` | Colis livré | Quand la livraison est terminée |

### 🏍️ Gestion des Motos
| Type | Description | Déclencheur |
|------|-------------|-------------|
| `MOTORCYCLE_ASSIGNED` | Moto assignée | Quand une moto est assignée à un chauffeur |
| `MOTORCYCLE_UNASSIGNED` | Moto désassignée | Quand un chauffeur est désassigné |
| `MAINTENANCE_SCHEDULED` | Maintenance planifiée | Quand une maintenance est planifiée |
| `MAINTENANCE_COMPLETED` | Maintenance terminée | Quand la maintenance est terminée |

### 💰 Paiements
| Type | Description | Déclencheur |
|------|-------------|-------------|
| `PAYMENT` | Notification de paiement | Actions de paiement générales |
| `PAYMENT_RECEIVED` | Paiement confirmé | Quand un paiement est traité avec succès |

### 🚨 Système
| Type | Description | Déclencheur |
|------|-------------|-------------|
| `SOS` | Alerte SOS | Quand une alerte SOS est déclenchée |
| `SYSTEM` | Notification système | Messages système généraux |
| `PROMOTION` | Promotion | Offres promotionnelles |
| `MAINTENANCE` | Maintenance système | Maintenance de la plateforme |

## 🔄 Tâches Asynchrones (Celery)

### Notifications de Base
```python
send_notification_async(user_id, notification_type, title, message, **kwargs)
```
Envoie une notification à un utilisateur spécifique.

### Notifications de Courses
```python
send_ride_notifications(ride_id, event_type)
```
**Events**: `requested`, `accepted`, `started`, `completed`, `cancelled`

### Notifications de Livraisons
```python
send_delivery_notifications(delivery_id, event_type)
```
**Events**: `requested`, `accepted`, `picked_up`, `delivered`

### Assignations de Chauffeurs
```python
notify_driver_assignment(driver_id, motorcycle_id, action)
```
**Actions**: `assigned`, `unassigned`

### Maintenance
```python
notify_maintenance_scheduled(maintenance_id)
notify_maintenance_completed(maintenance_id)
```

### Paiements
```python
notify_payment_received(payment_id)
```

### SOS
```python
trigger_sos_alert_async(sos_id)
```

### Notifications en Masse
```python
send_bulk_notifications(user_ids, notification_type, title, message)
```

## 📍 Points d'Intégration

### 1. Création de Course
**Fichier**: `backend/rides/views.py`
**Méthode**: `RideViewSet.create()`
```python
send_ride_notifications.delay(ride.id, 'requested')
```

### 2. Acceptation de Course
**Fichier**: `backend/rides/views.py`
**Méthode**: `RideViewSet.accept()`
```python
send_ride_notifications.delay(ride.id, 'accepted')
```

### 3. Démarrage de Course
**Fichier**: `backend/rides/views.py`
**Méthode**: `RideViewSet.start()`
```python
send_ride_notifications.delay(ride.id, 'started')
```

### 4. Fin de Course
**Fichier**: `backend/rides/views.py`
**Méthode**: `RideViewSet.complete()`
```python
send_ride_notifications.delay(ride.id, 'completed')
```

### 5. Annulation de Course
**Fichier**: `backend/rides/views.py`
**Méthode**: `RideViewSet.cancel()`
```python
send_ride_notifications.delay(ride.id, 'cancelled')
```

### 6. Création de Livraison
**Fichier**: `backend/rides/views.py`
**Méthode**: `DeliveryViewSet.create()`
```python
send_delivery_notifications.delay(delivery.id, 'requested')
```

### 7. Acceptation de Livraison
**Fichier**: `backend/rides/views.py`
**Méthode**: `DeliveryViewSet.accept()`
```python
send_delivery_notifications.delay(delivery.id, 'accepted')
```

### 8. Récupération de Colis
**Fichier**: `backend/rides/views.py`
**Méthode**: `DeliveryViewSet.pickup()`
```python
send_delivery_notifications.delay(delivery.id, 'picked_up')
```

### 9. Livraison de Colis
**Fichier**: `backend/rides/views.py`
**Méthode**: `DeliveryViewSet.deliver()`
```python
send_delivery_notifications.delay(delivery.id, 'delivered')
```

### 10. Assignation de Moto
**Fichier**: `backend/motorcycles/views.py`
**Méthode**: `MotorcycleViewSet.assign_driver()`
```python
notify_driver_assignment.delay(driver.id, motorcycle.id, 'assigned')
```

### 11. Désassignation de Moto
**Fichier**: `backend/motorcycles/views.py`
**Méthode**: `MotorcycleViewSet.unassign_driver()`
```python
notify_driver_assignment.delay(driver.id, motorcycle.id, 'unassigned')
```

### 12. Planification de Maintenance
**Fichier**: `backend/motorcycles/views.py`
**Méthode**: `MaintenanceViewSet.create()`
```python
notify_maintenance_scheduled.delay(maintenance.id)
```

### 13. Fin de Maintenance
**Fichier**: `backend/motorcycles/views.py`
**Méthode**: `MaintenanceViewSet.complete()`
```python
notify_maintenance_completed.delay(maintenance.id)
```

### 14. Traitement de Paiement
**Fichier**: `backend/payments/views.py`
**Méthode**: `PaymentViewSet.process()`
```python
notify_payment_received.delay(payment.id)
```

### 15. Alerte SOS
**Fichier**: Via API ou autres endpoints
```python
trigger_sos_alert_async.delay(sos_id)
```

## 🔧 Tâches Périodiques (Celery Beat)

### Nettoyage des Anciennes Notifications
**Tâche**: `cleanup_old_notifications`
**Fréquence**: Quotidienne
**Action**: Supprime les notifications lues de plus de 30 jours

### Vérification des Alertes SOS
**Tâche**: `check_active_sos_alerts`
**Fréquence**: Toutes les 5 minutes
**Action**: Envoie des rappels pour les SOS actives depuis plus de 10 minutes

## 📊 API Endpoints

### Lister les Notifications
```
GET /api/notifications/
```

### Notifications Non Lues
```
GET /api/notifications/unread/
```

### Marquer comme Lu
```
POST /api/notifications/{id}/mark_read/
```

### Marquer Toutes comme Lues
```
POST /api/notifications/mark_all_read/
```

### Statistiques
```
GET /api/notifications/stats/
```

## 🎯 Flux de Notifications

### Exemple: Course Complète
1. **Client demande course** → Notification aux 10 premiers chauffeurs disponibles
2. **Chauffeur accepte** → Notification au client
3. **Chauffeur démarre** → Notification au client
4. **Course terminée** → Notification au client (avec montant)
5. **Paiement traité** → Notifications au client et au chauffeur

### Exemple: Livraison Complète
1. **Client demande livraison** → Notification aux chauffeurs disponibles
2. **Chauffeur accepte** → Notification au client
3. **Chauffeur récupère colis** → Notification au client
4. **Chauffeur livre** → Notification au client (avec coût)

### Exemple: Assignation de Moto
1. **Propriétaire assigne moto** → Notification au chauffeur
2. **Maintenance planifiée** → Notification au chauffeur
3. **Maintenance terminée** → Notification au chauffeur (avec coût si applicable)

### Exemple: Alerte SOS
1. **Utilisateur déclenche SOS** → Notifications à TOUS les admins
2. **Si non résolue après 10min** → Rappels automatiques aux admins

## 🚀 Migration

Pour appliquer les nouveaux types de notifications:
```bash
cd backend
source ../env/bin/activate
python manage.py migrate notifications
```

## ✅ Vérification

Tester les notifications:
```bash
# Démarrer Celery Worker
celery -A main worker -l info

# Démarrer Celery Beat (tâches périodiques)
celery -A main beat -l info
```

## 📝 Notes Importantes

1. **Toutes les notifications sont internes** - Stockées en base de données uniquement
2. **Asynchrones via Celery** - Ne bloquent pas les requêtes HTTP
3. **Résilientes** - Retry automatique en cas d'échec (3 tentatives max)
4. **Traçables** - Logs complets de toutes les notifications
5. **Extensibles** - Facile d'ajouter de nouveaux types

## 🔜 Extensions Futures (Optionnelles)

Si vous décidez plus tard d'ajouter des services externes:
- Décommenter le code dans `notifications/tasks.py`
- Décommenter les configurations dans `.env.example` et `settings.py`
- Installer les packages: `pip install twilio firebase-admin`
- Configurer les variables d'environnement

---

**Dernière mise à jour**: 21 janvier 2026
**Status**: ✅ Production Ready
