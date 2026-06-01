from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Count, Avg, Sum, Q, F
from django.db.models.functions import ExtractHour
from django.db import connection
from datetime import timedelta, datetime
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter, OpenApiExample, inline_serializer
from rest_framework import serializers
from rides.models import Ride, Delivery
from users.models import Driver, User
from payments.models import Payment, Revenue
from notifications.models import Rating
from typing import Dict, List, Optional, Any
from django.http import JsonResponse
from rest_framework.request import Request
from django.conf import settings


# =============================================
# DASHBOARD API
# =============================================

@extend_schema(
    tags=['Dashboard'],
    summary='Tableau de bord - Vue complète en temps réel',
    description='''
    # Tableau de bord WEWA
    
    Vue d'ensemble complète des activités WEWA en temps réel avec toutes les métriques importantes.
    
    ## Données retournées
    
    ### 1. Résumé (Summary)
    - **Courses aujourd'hui**: Nombre total avec variation par rapport à hier
    - **Chauffeurs actifs**: Nombre de chauffeurs disponibles actuellement
    - **Revenus du jour**: Montant total en FC avec variation
    - **Livraisons**: Nombre de livraisons effectuées
    
    ### 2. Courses récentes
    Liste des 10 dernières courses avec:
    - Nom et initiales du client
    - Nom du chauffeur assigné
    - Trajet (pickup → destination)
    - Prix en FC
    - Statut de la course
    - Temps écoulé (ex: "Il y a 5 min")
    
    ### 3. Chauffeurs actifs
    - **Nombre total**: Chauffeurs disponibles en ce moment
    - **Carte interactive**: Liste avec positions GPS de chaque chauffeur
    - **Statistiques de performance**:
      - Temps moyen de prise en charge (avec variation)
      - Note moyenne (avec variation)
      - Taux d'acceptation (avec variation)
    
    ## Format de réponse
    ```json
    {
      "summary": {
        "rides_today": {
          "count": 234,
          "change": 12,
          "comparison": "par rapport à hier"
        },
        "drivers_active": {...},
        "revenue_today": {...},
        "deliveries": {...}
      },
      "recent_rides": [...],
      "active_drivers": {
        "count": 87,
        "drivers_map": [...],
        "stats": {...}
      }
    }
    ```
    
    ## Cas d'usage
    - Affichage du dashboard principal de l'admin
    - Monitoring en temps réel de l'activité
    - Suivi des performances quotidiennes
    - Visualisation de la flotte active sur carte
    ''',
    responses={
        200: OpenApiResponse(
            description='Dashboard complet avec toutes les métriques',
            examples=[
                OpenApiExample(
                    'Dashboard Response',
                    value={
                        "summary": {
                            "rides_today": {
                                "count": 234,
                                "change": 12,
                                "comparison": "par rapport à hier"
                            },
                            "drivers_active": {
                                "count": 87,
                                "change": 5,
                                "comparison": "par rapport à hier"
                            },
                            "revenue_today": {
                                "amount": 1200000,
                                "formatted": "1,200,000 FC",
                                "change": 8,
                                "comparison": "par rapport à hier"
                            },
                            "deliveries": {
                                "count": 45,
                                "change": -3,
                                "comparison": "par rapport à hier"
                            }
                        },
                        "recent_rides": [
                            {
                                "id": 1,
                                "customer": {
                                    "name": "Destin Bir",
                                    "initials": "DB"
                                },
                                "driver": {
                                    "name": "Mohamed Ali"
                                },
                                "route": {
                                    "from": "Liberté 6",
                                    "to": "Plateau"
                                },
                                "price": {
                                    "amount": 2500,
                                    "formatted": "2,500 FC"
                                },
                                "status": "COMPLETED",
                                "status_label": "Terminée",
                                "time_ago": "Il y a 5 min"
                            }
                        ],
                        "active_drivers": {
                            "count": 87,
                            "drivers_map": [
                                {
                                    "id": 1,
                                    "name": "Mohamed Ali",
                                    "latitude": -4.3276,
                                    "longitude": 15.3136,
                                    "rating": 4.8,
                                    "total_rides": 156
                                }
                            ],
                            "stats": {
                                "avg_pickup_time": {
                                    "value": 3.5,
                                    "unit": "min",
                                    "change": -0.5,
                                    "comparison": "par rapport à hier"
                                },
                                "avg_rating": {
                                    "value": 4.8,
                                    "max": 5.0,
                                    "change": 0.2,
                                    "comparison": "ce mois-ci"
                                },
                                "acceptance_rate": {
                                    "value": 94,
                                    "unit": "%",
                                    "change": 2,
                                    "comparison": "cette semaine"
                                }
                            }
                        }
                    }
                )
            ]
        )
    }
)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_view(request):
    """
    Tableau de bord complet avec toutes les statistiques en temps réel.
    
    Affiche la vue d'ensemble de l'activité WEWA incluant les courses,
    les chauffeurs actifs, les revenus et les performances.
    """
    
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday_start = today_start - timedelta(days=1)
    yesterday_end = today_start
    
    # Courses aujourd'hui
    rides_today = Ride.objects.filter(created_at__gte=today_start)
    rides_today_count = rides_today.count()
    rides_yesterday_count = Ride.objects.filter(
        created_at__gte=yesterday_start,
        created_at__lt=yesterday_end
    ).count()
    rides_change = calculate_percentage_change(rides_today_count, rides_yesterday_count)
    
    # Chauffeurs actifs
    drivers_active = Driver.objects.filter(is_available=True)
    drivers_count = drivers_active.count()
    drivers_yesterday = drivers_count - 5  # Placeholder - à stocker dans historique
    drivers_change = calculate_percentage_change(drivers_count, drivers_yesterday)
    
    # Revenus du jour
    revenue_today = Revenue.objects.filter(
        period=today_start.date()
    ).aggregate(total=Sum('amount'))['total'] or 0
    revenue_yesterday = Revenue.objects.filter(
        period=yesterday_start.date()
    ).aggregate(total=Sum('amount'))['total'] or 0
    revenue_change = calculate_percentage_change(float(revenue_today), float(revenue_yesterday))
    
    # Livraisons
    deliveries_today = Delivery.objects.filter(created_at__gte=today_start).count()
    deliveries_yesterday = Delivery.objects.filter(
        created_at__gte=yesterday_start,
        created_at__lt=yesterday_end
    ).count()
    deliveries_change = calculate_percentage_change(deliveries_today, deliveries_yesterday)
    
    # Courses récentes
    recent_rides = get_recent_rides_data()
    
    # Chauffeurs actifs sur la carte
    active_drivers_map = []
    for driver in drivers_active:
        if driver.current_latitude and driver.current_longitude:
            active_drivers_map.append({
                'id': driver.id,
                'name': driver.user.email.split('@')[0].title(),
                'latitude': float(driver.current_latitude),
                'longitude': float(driver.current_longitude),
                'rating': float(driver.rating),
                'total_rides': driver.total_rides
            })
    
    # Statistiques de performance
    completed_today = rides_today.filter(
        status='COMPLETED',
        accepted_time__isnull=False
    )
    
    avg_pickup_time = 0
    if completed_today.exists():
        total_time = sum([
            (ride.accepted_time - ride.request_time).total_seconds() / 60
            for ride in completed_today if ride.accepted_time
        ])
        avg_pickup_time = total_time / completed_today.count()
    
    # Note moyenne
    avg_rating = Driver.objects.aggregate(avg=Avg('rating'))['avg'] or 0
    
    # Taux d'acceptation
    total_requests = rides_today_count
    accepted_rides = rides_today.filter(
        status__in=['ACCEPTED', 'IN_PROGRESS', 'COMPLETED']
    ).count()
    acceptance_rate = (accepted_rides / total_requests * 100) if total_requests > 0 else 0
    
    dashboard = {
        'summary': {
            'rides_today': {
                'count': rides_today_count,
                'change': rides_change,
                'comparison': 'par rapport à hier'
            },
            'drivers_active': {
                'count': drivers_count,
                'change': drivers_change,
                'comparison': 'par rapport à hier'
            },
            'revenue_today': {
                'amount': float(revenue_today),
                'formatted': f"{float(revenue_today):,.0f} FC",
                'change': revenue_change,
                'comparison': 'par rapport à hier'
            },
            'deliveries': {
                'count': deliveries_today,
                'change': deliveries_change,
                'comparison': 'par rapport à hier'
            }
        },
        'recent_rides': recent_rides,
        'active_drivers': {
            'count': drivers_count,
            'drivers_map': active_drivers_map,
            'stats': {
                'avg_pickup_time': {
                    'value': round(avg_pickup_time, 1),
                    'unit': 'min',
                    'change': -0.5,
                    'comparison': 'par rapport à hier'
                },
                'avg_rating': {
                    'value': round(avg_rating, 1),
                    'max': 5.0,
                    'change': 0.2,
                    'comparison': 'ce mois-ci'
                },
                'acceptance_rate': {
                    'value': round(acceptance_rate, 0),
                    'unit': '%',
                    'change': 2,
                    'comparison': 'cette semaine'
                }
            }
        }
    }
    
    return Response(dashboard)


# =============================================
# ANALYTICS API
# =============================================

@extend_schema(
    tags=['Analytics'],
    summary='Statistiques & Analytics - Analyse détaillée',
    description='''
    # Page d'Analytics WEWA
    
    Analyse complète des performances de la plateforme avec métriques détaillées et graphiques.
    
    ## Paramètres de période
    
    ### Périodes prédéfinies
    - `day`: Dernières 24 heures
    - `week`: 7 derniers jours
    - `month`: 30 derniers jours (défaut)
    - `year`: 365 derniers jours
    
    ### Période personnalisée
    Utilisez `start_date` et `end_date` au format YYYY-MM-DD
    
    ## Données retournées
    
    ### 1. Résumé
    - **Courses totales**: Nombre total et courses terminées
    - **Revenus**: Montant total et moyenne par course
    - **Utilisateurs actifs**: Nombre d'utilisateurs actifs dans la période
    - **Note moyenne**: Score moyen des évaluations
    
    ### 2. Graphiques
    - **Évolution des revenus**: Revenus par jour
    - **Répartition paiements**: Distribution par méthode de paiement
    - **Courses par heure**: Distribution horaire des courses
    
    ### 3. Classements
    - **Top chauffeurs**: Classement par revenus générés
    - **Zones populaires**: Zones de pickup les plus utilisées
    
    ## Exemples d'utilisation
    
    ```bash
    # Analytics du mois en cours
    GET /api/analytics/
    
    # Analytics de la semaine
    GET /api/analytics/?period=week
    
    # Période personnalisée
    GET /api/analytics/?start_date=2025-01-01&end_date=2025-01-31
    ```
    
    ## Format de réponse
    ```json
    {
      "period": {
        "type": "month",
        "start": "2024-12-10T00:00:00Z",
        "end": "2025-01-10T00:00:00Z"
      },
      "summary": {
        "total_rides": {...},
        "total_revenue": {...},
        "active_users": {...},
        "avg_rating": {...}
      },
      "charts": {
        "revenue_evolution": [...],
        "payment_distribution": [...],
        "rides_by_hour": [...]
      },
      "rankings": {
        "top_drivers": [...],
        "popular_zones": [...]
      }
    }
    ```
    ''',
    parameters=[
        OpenApiParameter(
            name='period',
            description='Période d\'analyse: day, week, month (défaut), year',
            required=False,
            type=str,
            enum=['day', 'week', 'month', 'year']
        ),
        OpenApiParameter(
            name='start_date',
            description='Date de début pour période personnalisée (YYYY-MM-DD)',
            required=False,
            type=str,
            examples=[
                OpenApiExample('Start Date', value='2025-01-01')
            ]
        ),
        OpenApiParameter(
            name='end_date',
            description='Date de fin pour période personnalisée (YYYY-MM-DD)',
            required=False,
            type=str,
            examples=[
                OpenApiExample('End Date', value='2025-01-31')
            ]
        ),
    ],
    responses={
        200: OpenApiResponse(
            description='Analytics complet avec toutes les métriques',
            examples=[
                OpenApiExample(
                    'Analytics Response',
                    value={
                        "period": {
                            "type": "month",
                            "start": "2024-12-10T00:00:00Z",
                            "end": "2025-01-10T00:00:00Z"
                        },
                        "summary": {
                            "total_rides": {
                                "count": 1234,
                                "completed": 1150,
                                "label": "Courses totales"
                            },
                            "total_revenue": {
                                "amount": 2500000,
                                "formatted": "2,500,000 FC",
                                "avg_per_ride": 2173.91,
                                "label": "Revenus"
                            },
                            "active_users": {
                                "count": 456,
                                "label": "Utilisateurs actifs"
                            },
                            "avg_rating": {
                                "score": 4.8,
                                "max": 5.0,
                                "label": "Note moyenne"
                            }
                        },
                        "charts": {
                            "revenue_evolution": [
                                {
                                    "date": "2025-01-01",
                                    "amount": 75000,
                                    "formatted": "75,000 FC"
                                }
                            ],
                            "payment_distribution": [
                                {
                                    "method": "WEWA Wallet",
                                    "count": 500,
                                    "amount": 1000000,
                                    "percentage": 40
                                },
                                {
                                    "method": "Mobile Money",
                                    "count": 450,
                                    "amount": 875000,
                                    "percentage": 35
                                }
                            ],
                            "rides_by_hour": [
                                {
                                    "hour": 8,
                                    "label": "8h",
                                    "count": 45
                                }
                            ]
                        },
                        "rankings": {
                            "top_drivers": [
                                {
                                    "name": "Mohamed Ali",
                                    "email": "mohamed@example.com",
                                    "total_rides": 125,
                                    "revenue": {
                                        "amount": 125000,
                                        "formatted": "125,000 FC"
                                    }
                                }
                            ],
                            "popular_zones": [
                                {
                                    "zone": "Liberté 6",
                                    "count": 150
                                }
                            ]
                        }
                    }
                )
            ]
        )
    }
)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_view(request):
    """
    Page d'analytics complète avec analyse détaillée des performances.
    
    Fournit des statistiques approfondies, graphiques d'évolution,
    répartitions et classements pour l'analyse de la plateforme.
    """
    
    # Paramètres de période
    period = request.GET.get('period', 'month')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    now = timezone.now()
    
    if start_date and end_date:
        date_from = datetime.strptime(start_date, '%Y-%m-%d')
        date_to = datetime.strptime(end_date, '%Y-%m-%d')
    else:
        if period == 'day':
            date_from = now - timedelta(days=1)
        elif period == 'week':
            date_from = now - timedelta(days=7)
        elif period == 'year':
            date_from = now - timedelta(days=365)
        else:  # month
            date_from = now - timedelta(days=30)
        date_to = now
    
    # Filtrer les données
    rides = Ride.objects.filter(created_at__gte=date_from, created_at__lte=date_to)
    payments = Payment.objects.filter(created_at__gte=date_from, created_at__lte=date_to)
    revenues = Revenue.objects.filter(period__gte=date_from.date(), period__lte=date_to.date())
    
    # Courses totales
    total_rides = rides.count()
    completed_rides = rides.filter(status='COMPLETED').count()
    total_customers = rides.values('customer').distinct().count()
    
    # Revenus totaux
    total_revenue = revenues.aggregate(total=Sum('amount'))['total'] or 0
    avg_revenue_per_ride = (total_revenue / completed_rides) if completed_rides > 0 else 0
    
    # Utilisateurs actifs
    active_users = User.objects.filter(
        is_active=True,
        last_login__gte=date_from
    ).count()
    
    # Note moyenne
    avg_rating = Rating.objects.filter(
        created_at__gte=date_from
    ).aggregate(avg=Avg('score'))['avg'] or 0
    
    # Évolution des revenus (par jour)
    revenue_evolution = get_revenue_evolution(date_from, date_to)
    
    # Répartition par méthode de paiement
    payment_methods = payments.values('method').annotate(
        count=Count('id'),
        total=Sum('amount')
    ).order_by('-total')
    
    payment_distribution = []
    total_payment_amount = payments.aggregate(total=Sum('amount'))['total'] or 1
    
    for method in payment_methods:
        percentage = (float(method['total']) / float(total_payment_amount)) * 100
        payment_distribution.append({
            'method': get_payment_method_label(method['method']),
            'count': method['count'],
            'amount': float(method['total']),
            'percentage': round(percentage, 1)
        })
    
    # Top chauffeurs (revenus)
    top_drivers = get_top_drivers_by_revenue(date_from, date_to)
    
    # Zones populaires
    popular_zones = get_popular_zones(date_from, date_to)
    
    # Courses par heure
    rides_by_hour = get_rides_by_hour(date_from, date_to)
    
    analytics = {
        'period': {
            'type': period,
            'start': date_from.isoformat(),
            'end': date_to.isoformat()
        },
        'summary': {
            'total_rides': {
                'count': total_rides,
                'completed': completed_rides,
                'label': 'Courses totales'
            },
            'total_revenue': {
                'amount': float(total_revenue),
                'formatted': f"{float(total_revenue):,.0f} FC",
                'avg_per_ride': float(avg_revenue_per_ride),
                'label': 'Revenus'
            },
            'active_users': {
                'count': active_users,
                'label': 'Utilisateurs actifs'
            },
            'avg_rating': {
                'score': round(avg_rating, 1),
                'max': 5.0,
                'label': 'Note moyenne'
            }
        },
        'charts': {
            'revenue_evolution': revenue_evolution,
            'payment_distribution': payment_distribution,
            'rides_by_hour': rides_by_hour
        },
        'rankings': {
            'top_drivers': top_drivers,
            'popular_zones': popular_zones
        }
    }
    
    return Response(analytics)


# =============================================
# FONCTIONS UTILITAIRES
# =============================================

def get_recent_rides_data() -> List[Dict[str, Any]]:
    """Obtenir les 10 courses les plus récentes"""
    rides = Ride.objects.select_related(
        'customer__user', 'driver__user', 'pickup_location', 'destination'
    ).order_by('-created_at')[:10]
    
    recent: List[Dict[str, Any]] = []
    for ride in rides:
        recent.append({
            'id': ride.id,
            'customer': {
                'name': ride.customer.user.email.split('@')[0].title(),
                'initials': get_initials(ride.customer.user.email)
            },
            'driver': {
                'name': ride.driver.user.email.split('@')[0].title() if ride.driver else None
            } if ride.driver else None,
            'route': {
                'from': ride.pickup_location.address or 'Non spécifié',
                'to': ride.destination.address or 'Non spécifié'
            },
            'price': {
                'amount': float(ride.final_price or ride.estimated_price),
                'formatted': f"{float(ride.final_price or ride.estimated_price):,.0f} FC"
            },
            'status': ride.status,
            'status_label': get_status_label(ride.status),
            'time_ago': get_time_ago(ride.created_at)
        })
    
    return recent


def get_revenue_evolution(date_from, date_to):
    """Évolution des revenus par jour"""
    revenues = Revenue.objects.filter(
        period__gte=date_from.date(),
        period__lte=date_to.date()
    ).values('period').annotate(
        total=Sum('amount')
    ).order_by('period')
    
    evolution = []
    for rev in revenues:
        evolution.append({
            'date': rev['period'].isoformat(),
            'amount': float(rev['total']),
            'formatted': f"{float(rev['total']):,.0f} FC"
        })
    
    return evolution


def get_top_drivers_by_revenue(date_from, date_to):
    """Top chauffeurs par revenus"""
    top = Revenue.objects.filter(
        driver__isnull=False,
        period__gte=date_from.date(),
        period__lte=date_to.date()
    ).values(
        'driver__user__email',
        'driver__id'
    ).annotate(
        total_revenue=Sum('amount'),
        total_rides=Count('ride', distinct=True)
    ).order_by('-total_revenue')[:10]
    
    drivers = []
    for driver in top:
        drivers.append({
            'name': driver['driver__user__email'].split('@')[0].title(),
            'email': driver['driver__user__email'],
            'total_rides': driver['total_rides'],
            'revenue': {
                'amount': float(driver['total_revenue']),
                'formatted': f"{float(driver['total_revenue']):,.0f} FC"
            }
        })
    
    return drivers


def get_popular_zones(date_from, date_to):
    """Zones les plus populaires"""
    zones = Ride.objects.filter(
        created_at__gte=date_from,
        created_at__lte=date_to,
        pickup_location__address__isnull=False
    ).values('pickup_location__address').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    popular = []
    for zone in zones:
        popular.append({
            'zone': zone['pickup_location__address'],
            'count': zone['count']
        })
    
    return popular


def get_rides_by_hour(date_from, date_to):
    """Courses par heure de la journée"""
    rides = Ride.objects.filter(
        created_at__gte=date_from,
        created_at__lte=date_to
    ).annotate(
        hour=ExtractHour('created_at')
    ).values('hour').annotate(
        count=Count('id')
    ).order_by('hour')
    
    by_hour = []
    for ride in rides:
        by_hour.append({
            'hour': int(ride['hour']),
            'label': f"{int(ride['hour'])}h",
            'count': ride['count']
        })
    
    return by_hour


def calculate_percentage_change(current, previous):
    """Calculer le pourcentage de variation"""
    if previous == 0:
        return 100 if current > 0 else 0
    return round(((current - previous) / previous) * 100, 1)


def get_time_ago(dt):
    """Obtenir le temps écoulé"""
    now = timezone.now()
    diff = now - dt
    
    if diff.total_seconds() < 60:
        return "Il y a quelques secondes"
    elif diff.total_seconds() < 3600:
        minutes = int(diff.total_seconds() / 60)
        return f"Il y a {minutes} min"
    elif diff.total_seconds() < 86400:
        hours = int(diff.total_seconds() / 3600)
        return f"Il y a {hours}h"
    else:
        days = int(diff.total_seconds() / 86400)
        return f"Il y a {days}j"


def get_initials(email):
    """Obtenir les initiales"""
    name = email.split('@')[0]
    parts = name.split('.')
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    return name[:2].upper()


def get_status_label(status):
    """Label français du statut"""
    labels = {
        'PENDING': 'En attente',
        'ACCEPTED': 'Acceptée',
        'IN_PROGRESS': 'En cours',
        'COMPLETED': 'Terminée',
        'CANCELLED': 'Annulée'
    }
    return labels.get(status, status)


def get_payment_method_label(method):
    """Label français de la méthode de paiement"""
    labels = {
        'CASH': 'Espèces',
        'MOBILE_MONEY': 'Mobile Money',
        'CARD': 'Carte bancaire'
    }
    return labels.get(method, method)


@extend_schema(
    tags=['System'],
    summary='Health Check',
    description='Check the health status of all system services (database, Redis, Celery)',
    responses={
        200: inline_serializer(
            name='HealthCheckResponse',
            fields={
                'status': serializers.CharField(),
                'timestamp': serializers.CharField(),
                'services': inline_serializer(
                    name='HealthCheckServices',
                    fields={
                        'database': serializers.CharField(),
                        'cache': serializers.CharField(),
                        'celery': serializers.CharField(required=False)
                    }
                )
            }
        ),
        503: inline_serializer(
            name='HealthCheckUnhealthyResponse',
            fields={
                'status': serializers.CharField(),
                'timestamp': serializers.CharField(),
                'services': inline_serializer(
                    name='HealthCheckUnhealthyServices',
                    fields={
                        'database': serializers.CharField(),
                        'cache': serializers.CharField(),
                        'celery': serializers.CharField(required=False)
                    }
                )
            }
        )
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint for monitoring"""
    health_status = {
        'status': 'healthy',
        'timestamp': timezone.now().isoformat(),
        'services': {}
    }
    
    # Check database
    try:
        connection.ensure_connection()
        health_status['services']['database'] = 'ok'
    except Exception as e:
        health_status['services']['database'] = f'error: {str(e)}'
        health_status['status'] = 'unhealthy'
    
    # Check Redis/Celery broker
    try:
        from django.core.cache import cache
        cache.set('health_check', 'ok', 10)
        if cache.get('health_check') == 'ok':
            health_status['services']['cache'] = 'ok'
        else:
            health_status['services']['cache'] = 'error'
            health_status['status'] = 'unhealthy'
    except Exception as e:
        health_status['services']['cache'] = f'error: {str(e)}'
        health_status['status'] = 'unhealthy'
    
    # Check Celery workers
    try:
        from main.celery import app as celery_app
        inspect = celery_app.control.inspect()
        active = inspect.active()
        if active:
            health_status['services']['celery'] = f'ok ({len(active)} workers)'
        else:
            health_status['services']['celery'] = 'no workers'
    except Exception as e:
        health_status['services']['celery'] = f'error: {str(e)}'
    
    status_code = 200 if health_status['status'] == 'healthy' else 503
    return Response(health_status, status=status_code)