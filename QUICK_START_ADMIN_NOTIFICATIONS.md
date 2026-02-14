# Quick Start Guide - Admin Notifications

## Create Your First Admin User

```bash
cd backend
source ../env/bin/activate
python manage.py shell
```

```python
from users.models import User

# Create admin user
admin = User.objects.create_superuser(
    email='admin@wewa.com',
    phone='+243999999999',
    password='AdminPass123!'
)

print(f"✅ Admin created: {admin.email}")
```

## Test Notification System

### 1. Register a New User (via API)
```bash
POST /api/auth/register/
{
  "email": "test@example.com",
  "phone": "+243123456789",
  "password": "Test123!",
  "password_confirm": "Test123!",
  "role": "CUSTOMER",
  "national_id": "TEST001"
}
```
**Result**: Admin receives "👤 Nouveau client" notification

### 2. Request a Ride (via API)
```bash
POST /api/rides/
{
  "pickup_location": {...},
  "destination": {...}
}
```
**Result**: Admin receives "🚕 Nouvelle demande de course" notification

### 3. Check Admin Notifications (via API)
```bash
GET /api/notifications/
Authorization: Bearer {admin_token}
```

## Notification Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/notifications/` | GET | List all notifications |
| `/api/notifications/unread/` | GET | List unread notifications |
| `/api/notifications/{id}/mark_read/` | POST | Mark as read |
| `/api/notifications/mark_all_read/` | POST | Mark all as read |
| `/api/notifications/stats/` | GET | Notification statistics |

## Message Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/messages/` | GET | List all messages |
| `/api/messages/` | POST | Send a message |
| `/api/messages/conversations/` | GET | List conversations |
| `/api/messages/conversation_with/?user_id=X` | GET | Get conversation with user |
| `/api/messages/{id}/mark_read/` | POST | Mark message as read |

## Celery (Production)

```bash
# Terminal 1: Start Celery worker
celery -A main worker -l info

# Terminal 2: Start Celery beat (scheduled tasks)
celery -A main beat -l info

# Terminal 3: Django server
python manage.py runserver
```

## Events That Trigger Admin Notifications

✅ User registration (any role)
✅ Ride request, accept, start, complete, cancel
✅ Delivery accept, pickup, deliver
✅ Payment received
✅ Revenue generated
✅ Motorcycle created
✅ Driver assigned/unassigned
✅ SOS alert triggered
✅ Maintenance scheduled/completed

## Troubleshooting

### No notifications appearing?
1. Check if admin users exist:
   ```python
   User.objects.filter(Q(role='ADMIN') | Q(is_staff=True)).count()
   ```

2. Check Celery is running (production):
   ```bash
   ps aux | grep celery
   ```

3. Check notification creation:
   ```python
   from notifications.models import Notification
   Notification.objects.all().count()
   ```

### Messages not working?
1. Check Message model:
   ```python
   from notifications.models import Message
   Message.objects.all()
   ```

2. Check user has permission:
   ```python
   user.is_authenticated  # Should be True
   ```

3. Check API endpoint:
   ```bash
   curl -X GET http://localhost:8000/api/messages/ \
     -H "Authorization: Bearer {token}"
   ```

## Next: Integrate Push Notifications

To add Firebase Cloud Messaging or SMS:

1. Update `notifications/tasks.py`
2. Enable `send_push_notification()` function
3. Enable `send_sms_notification()` function
4. Add Firebase/Twilio credentials to settings
5. Update mobile app to handle push notifications

---

**Ready to use!** All admin notification features are active. 🎉
