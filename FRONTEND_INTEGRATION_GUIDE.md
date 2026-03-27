# 🎯 Guide d'Intégration Frontend - WEWA Platform API

## 📱 Couches Frontend Supportées

L'API WEWA supporte 3 couches distinctes avec une même architecture de base:

### 1. **Web/Admin Dashboard** (`/api/`)
- Interface d'administration complète
- Gestion opérationnelle
- Tableaux de bord et statistiques
- Accès: Admins, Owners

### 2. **API Mobile** (`/api/mobile/`)
- Endpoints optimisés pour les applications mobiles
- Données allégées
- Pagination supportée
- Support géolocalisation
- Accès: Customers, Drivers, Admins

### 3. **Endpoints Spécialisés**
- Authentification séparée par rôle
- Workflows métier optimisés
- Notifications temps réel
- Intégration SOS

---

## 🔑 Configuration Initiale Frontend

### Variables d'Environnement
```env
# Web/Admin
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_WEB_DOCS=http://localhost:8000/api/docs

# Mobile
REACT_APP_MOBILE_API_URL=http://localhost:8000/api/mobile
REACT_APP_MOBILE_DOCS=http://localhost:8000/api/mobile/docs

# Common
REACT_APP_SOCKET_URL=ws://localhost:8000/ws
```

### Headers Requis
```javascript
const headers = {
  'Content-Type': 'application/json',
  'Authorization': `Bearer ${accessToken}`,
};
```

---

## 🔐 Authentification & Sessions

### Flow d'Authentification
```
1. User clique "Login"
   ↓
2. POST /api/auth/login/ (ou /api/mobile/auth/login)
   - Email/Phone + Password
   ↓
3. Reçois: access_token, refresh_token
   ↓
4. Stocke tokens (localStorage/sessionStorage)
   ↓
5. Utilise: header Authorization: Bearer {access_token}
   ↓
6. Token expire après 1h
   ↓
7. POST /api/auth/token/refresh/ avec refresh_token
   ↓
8. Rénove access_token
```

### Implémentation React
```javascript
// stores/authStore.js
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL;

export const authService = {
  login: async (email, password) => {
    const { data } = await axios.post(`${API_URL}/auth/login/`, {
      login: email,
      password,
    });
    
    localStorage.setItem('accessToken', data.tokens.access);
    localStorage.setItem('refreshToken', data.tokens.refresh);
    return data.user;
  },

  logout: async () => {
    const refreshToken = localStorage.getItem('refreshToken');
    await axios.post(`${API_URL}/auth/logout/`, { refresh: refreshToken });
    
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
  },

  refreshToken: async () => {
    const refreshToken = localStorage.getItem('refreshToken');
    const { data } = await axios.post(`${API_URL}/auth/token/refresh/`, {
      refresh: refreshToken,
    });
    
    localStorage.setItem('accessToken', data.access);
    return data.access;
  },
};

// Axios interceptor
axios.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const newAccessToken = await authService.refreshToken();
        originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
        return axios(originalRequest);
      } catch (err) {
        // Redirect to login
        window.location.href = '/login';
        return Promise.reject(err);
      }
    }
    
    return Promise.reject(error);
  }
);
```

---

## 📊 Intégration Swagger UI

### Accès Direct
```
Web API:     http://localhost:8000/api/docs/
Mobile API:  http://localhost:8000/api/mobile/docs/
```

### Utilisation
1. Ouvrir Swagger UI dans le navigateur
2. Cliquer sur "Authorize" en haut à droite
3. Entrer Bearer token: `Bearer {your_access_token}`
4. Tester les endpoints directement

### Export Schema
```bash
# Télécharger le schema OpenAPI
curl http://localhost:8000/api/schema/ > api-schema.json
```

---

## 🌐 Patterns Courants d'Intégration

### Pattern 1: Listing avec Pagination
```javascript
// Fetch page 1
const { data } = await axios.get(`/api/rides/?page=1&page_size=20`);

// Response structure
{
  "count": 150,           // Total items
  "next": "...?page=2",   // Next page URL
  "previous": null,       // Previous page URL
  "results": [...]        // 20 items
}

// Chargement infini
const [rides, setRides] = useState([]);
const [nextPage, setNextPage] = useState(1);

const loadMore = async () => {
  const { data } = await axios.get(`/api/rides/?page=${nextPage}`);
  setRides([...rides, ...data.results]);
  setNextPage(data.next ? nextPage + 1 : null);
};
```

### Pattern 2: Filtrage & Recherche
```javascript
// Filtrer par rôle
axios.get('/api/users/?role=DRIVER')

// Rechercher
axios.get('/api/users/?search=john@example.com')

// Combiner
axios.get('/api/users/?role=DRIVER&search=john&ordering=-created_at')
```

### Pattern 3: Gestion d'Erreurs
```javascript
try {
  const { data } = await axios.post('/api/rides/', rideData);
  showSuccess('Ride created!');
} catch (error) {
  if (error.response?.status === 400) {
    // Validation error
    const fieldErrors = error.response.data;
    showFieldErrors(fieldErrors);
  } else if (error.response?.status === 429) {
    // Rate limited
    showError('Too many requests. Please wait.');
  } else if (error.response?.status === 401) {
    // Unauthorized
    redirectToLogin();
  } else {
    showError(error.message);
  }
}
```

### Pattern 4: File Upload
```javascript
// Exemples: /api/passengers/upload-photo, /api/drivers/upload-documents

const uploadPhoto = async (file) => {
  const formData = new FormData();
  formData.append('photo', file);
  
  const { data } = await axios.post(
    '/api/passengers/upload-photo',
    formData,
    { headers: { 'Content-Type': 'multipart/form-data' } }
  );
  
  return data;
};
```

### Pattern 5: Real-time Updates (WebSocket)
```javascript
// Pour les notifications, SOS, localisation en temps réel

const connectWebSocket = () => {
  const ws = new WebSocket(process.env.REACT_APP_SOCKET_URL);
  
  ws.onopen = () => {
    ws.send(JSON.stringify({
      action: 'subscribe',
      channel: 'notifications',
      user_id: currentUser.id,
    }));
  };

  ws.onmessage = (event) => {
    const message = JSON.parse(event.data);
    
    if (message.type === 'notification') {
      handleNotification(message);
    } else if (message.type === 'driver_location') {
      updateDriverLocation(message);
    } else if (message.type === 'sos_alert') {
      handleSOSAlert(message);
    }
  };

  return ws;
};
```

---

## 📱 Intégration Mobile (Flutter/React Native)

### Configuration
```dart
// Flutter avec Dio
import 'package:dio/dio.dart';

final dio = Dio(BaseOptions(
  baseUrl: 'http://localhost:8000/api/mobile',
  connectTimeout: Duration(seconds: 5),
  receiveTimeout: Duration(seconds: 3),
  headers: {
    'Content-Type': 'application/json',
  },
));

// Interceptor pour token
dio.interceptors.add(InterceptorsWrapper(
  onRequest: (options, handler) async {
    final token = await getAccessToken();
    options.headers['Authorization'] = 'Bearer $token';
    return handler.next(options);
  },
  onError: (error, handler) async {
    if (error.response?.statusCode == 401) {
      final newToken = await refreshAccessToken();
      // Retry with new token
    }
    return handler.next(error);
  },
));
```

### Patterns Courants
```dart
// Login
Future<AuthResponse> login(String email, String password) async {
  final response = await dio.post('/auth/login', data: {
    'login': email,
    'password': password,
  });
  return AuthResponse.fromJson(response.data);
}

// Create Ride
Future<RideResponse> createRide(RideRequest request) async {
  final response = await dio.post('/rides/create', data: request.toJson());
  return RideResponse.fromJson(response.data);
}

// Estimate Price
Future<PriceEstimate> estimatePrice(double pickupLat, double pickupLng,
    double destLat, double destLng) async {
  final response = await dio.post('/rides/estimate_price', data: {
    'pickup_lat': pickupLat,
    'pickup_lng': pickupLng,
    'dest_lat': destLat,
    'dest_lng': destLng,
  });
  return PriceEstimate.fromJson(response.data);
}

// Get Driver Location
Future<Location> getDriverLocation(int driverId) async {
  final response = await dio.get('/location/driver/$driverId');
  return Location.fromJson(response.data);
}

// Trigger SOS
Future<SOSAlert> triggerSOS(double lat, double lng, String reason) async {
  final response = await dio.post('/sos/', data: {
    'reason': reason,
    'location_lat': lat,
    'location_lng': lng,
  });
  return SOSAlert.fromJson(response.data);
}
```

---

## 🎨 Exemples de Cas d'Usage

### Cas 1: Customer Books a Ride
```
1. GET /api/mobile/pricing/estimate
   - Entrée: pickup_lat, pickup_lng, dest_lat, dest_lng
   - Sortie: estimated_price, estimated_duration

2. POST /api/mobile/rides/create
   - Entrée: pickup_address, destination_address, lat/lng, notes
   - Sortie: ride_id, status, estimated_price

3. Attendre notification: driver_arrived / ride_accepted

4. WebSocket: Real-time driver location

5. POST /api/mobile/rides/{id}/complete (driver)
   → Crée le paiement automatiquement
```

### Cas 2: Driver Accepts a Ride  
```
1. GET /api/mobile/drivers/requests
   - Liste des courses disponibles

2. POST /api/mobile/drivers/accept-ride
   - Entrée: ride_id
   - Sortie: ride details

3. POST /api/mobile/rides/{id}/start
   - Démarre le suivi

4. WebSocket: Envoie localisation GPS toutes les 10 secondes

5. POST /api/mobile/rides/{id}/complete
   - Termine la course
```

### Cas 3: Admin Views Fleet Performance
```
1. GET /api/fleet/stats
   - Total motorcycles, assigned, available, maintenance pending

2. GET /api/fleet/performance
   - Rating par moto, total rides, availability status

3. GET /api/motorcycles/?role=ADMIN
   - Voir toutes les motos avec filtres

4. POST /api/motorcycles/{id}/assign_driver
   - Assigner un nouveau chauffeur
```

---

## 🚨 Gestion des Erreurs Spécifiques

### Rate Limiting (SOS)
```javascript
try {
  await triggerSOS(...);
} catch (error) {
  if (error.response?.status === 429) {
    // X-RateLimit-Remaining: 2
    showError('SOS limit: ' + error.response.headers['x-ratelimit-remaining'] + ' remaining');
  }
}
```

### Authentification Expiré
```javascript
// Interceptor gère automatiquement:
// 1. Détecte 401
// 2. Refresh token
// 3. Retry request
// 4. Si refresh échoue → redirect /login
```

### Validation  
```javascript
// 400 Bad Request - Campos inválidos
{
  "email": ["Invalid email"],
  "password": ["Too short"],
  "phone": ["Required"]
}
```

---

## ✅ Checklist d'Intégration

- [ ] Configure API base URL
- [ ] Implement login/logout flow
- [ ] Setup axios/dio interceptors
- [ ] Add error handling globally
- [ ] Implement token refresh
- [ ] Add pagination for lists
- [ ] Setup WebSocket for real-time (si needed)
- [ ] Test tous les endpoints dans Swagger UI
- [ ] Implémenter file uploads
- [ ] Add loading states
- [ ] Implémenter caching stratégie
- [ ] Setup analytics tracking
- [ ] Test error scenarios
- [ ] Performance optimization

---

**Ready for Integration!** 🚀
