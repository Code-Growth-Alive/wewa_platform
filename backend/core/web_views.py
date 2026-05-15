from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from rides.models import Ride, Delivery
from users.models import User, Driver, Owner, Customer
from payments.models import Payment
from notifications.models import Notification
from motorcycles.models import Motorcycle
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


ADMIN_PAGES = {
    "dashboard": {
        "title": "Tableau de bord",
        "subtitle": "Vue d'ensemble des activités WEWA en temps réel",
        "template": "wewa/admin/dashboard.html",
    },
    "users": {
        "title": "Gestion des utilisateurs",
        "subtitle": "Gérez les passagers, chauffeurs et propriétaires",
        "template": "wewa/admin/users.html",
    },
    "rides": {
        "title": "Courses & Chauffeurs",
        "subtitle": "Suivez les courses et l'activité des chauffeurs",
        "template": "wewa/admin/rides.html",
    },
    "deliveries": {
        "title": "Livraisons",
        "subtitle": "Suivez les livraisons et leurs statuts",
        "template": "wewa/admin/deliveries.html",
    },
    "payments": {
        "title": "Paiements",
        "subtitle": "Contrôlez les paiements, revenus et transactions",
        "template": "wewa/admin/payments.html",
    },
    "analytics": {
        "title": "Statistiques & Analytics",
        "subtitle": "Visualisez les performances de la plateforme",
        "template": "wewa/admin/analytics.html",
    },
    "support": {
        "title": "Support",
        "subtitle": "Gérez les alertes SOS et les demandes urgentes",
        "template": "wewa/admin/support.html",
    },
    "notifications": {
        "title": "Notifications",
        "subtitle": "Consultez et traitez les notifications système",
        "template": "wewa/admin/notifications.html",
    },
    "settings": {
        "title": "Paramètres",
        "subtitle": "Configurez les préférences de la plateforme",
        "template": "wewa/admin/settings.html",
    },
}

OWNER_PAGES = {
    "dashboard": {
        "title": "Tableau de bord",
        "subtitle": "Vue d'ensemble de votre activité",
        "template": "wewa/owner/dashboard.html",
    },
    "motorcycles": {
        "title": "Mes Motos",
        "subtitle": "Gérez votre flotte de motos",
        "template": "wewa/owner/motorcycles.html",
    },
    "rides": {
        "title": "Courses",
        "subtitle": "Suivez les courses liées à votre flotte",
        "template": "wewa/owner/rides.html",
    },
    "drivers": {
        "title": "Mes Chauffeurs",
        "subtitle": "Gérez vos chauffeurs et leurs affectations",
        "template": "wewa/owner/drivers.html",
    },
}


def landing(request):
    """Landing page - public access"""
    return render(request, "wewa/landing.html")


def auth_page(request, page):
    """Auth pages - login, verify-otp, reset-password, forgot-password"""
    allowed = {"login", "forgot-password", "verify-otp", "reset-password"}
    if page not in allowed:
        return render(request, "wewa/auth/not_found.html", status=404)
    
    template = f"wewa/auth/{page.replace('-', '_')}.html"
    return render(request, template)


@login_required(login_url='/auth/login/')
def admin_page(request, page="dashboard"):
    """Admin console pages - requires ADMIN role"""
    if not hasattr(request.user, 'role') or request.user.role != 'ADMIN':
        return HttpResponseForbidden("Admin access required")
    
    page_config = ADMIN_PAGES.get(page)
    if not page_config:
        return render(request, "wewa/not_found.html", status=404)
    
    # Prepare context with data
    context = {
        "page": page,
        "page_config": page_config,
        "nav_items": [
            ("dashboard", "Tableau de bord", "layout-dashboard"),
            ("users", "Utilisateurs", "users"),
            ("rides", "Courses & Chauffeurs", "car"),
            ("deliveries", "Livraisons", "package"),
            ("payments", "Paiements", "credit-card"),
            ("analytics", "Statistiques", "bar-chart-3"),
            ("support", "Support", "message-square"),
            ("notifications", "Notifications", "bell"),
            ("settings", "Paramètres", "settings"),
        ],
    }
    
    # Add page-specific data
    if page == "dashboard":
        context.update({
            "total_users": User.objects.filter(is_active=True).count(),
            "today_rides": Ride.objects.filter(created_at__date__gte=__import__('django.utils.timezone', fromlist=['now']).now().date()).count(),
            "monthly_revenue": Ride.objects.filter(status='COMPLETED').aggregate(
                total=__import__('django.db.models', fromlist=['Sum']).Sum('estimated_price')
            )['total'] or 0,
            "online_drivers": Driver.objects.filter(is_online=True).count(),
            "recent_rides": Ride.objects.select_related('customer', 'driver')[:5],
        })
    
    elif page == "users":
        context["users"] = User.objects.all().select_related()[:20]
    
    elif page == "rides":
        context["rides"] = Ride.objects.select_related('customer', 'driver')[:20]
    
    elif page == "deliveries":
        context["deliveries"] = Delivery.objects.select_related('customer', 'driver')[:20]
    
    elif page == "payments":
        context.update({
            "total_revenue": Payment.objects.filter(status='COMPLETED').aggregate(
                total=__import__('django.db.models', fromlist=['Sum']).Sum('amount')
            )['total'] or 0,
            "platform_commission": Decimal('0'),  # Calculate from config
            "driver_payouts": Decimal('0'),  # Calculate from payments
            "payments": Payment.objects.all()[:20],
        })
    
    elif page == "analytics":
        context.update({
            "daily_rides": [("Lun", 45), ("Mar", 52), ("Mer", 48), ("Jeu", 61), ("Ven", 55), ("Sam", 67), ("Dim", 42)],
            "week_revenue": 5000000,
            "avg_daily_revenue": 714285,
            "week_commission": 1000000,
            "top_drivers": Driver.objects.all().order_by('-rating')[:5],
        })
    
    elif page == "support":
        context["alerts"] = Notification.objects.filter(notification_type='SOS')[:20]
    
    elif page == "notifications":
        context["notifications"] = Notification.objects.all()[:20]
    
    return render(request, page_config['template'], context)


@login_required(login_url='/auth/login/')
def owner_page(request, page="dashboard"):
    """Owner console pages - requires OWNER role"""
    if not hasattr(request.user, 'role') or request.user.role != 'OWNER':
        return HttpResponseForbidden("Owner access required")
    
    page_config = OWNER_PAGES.get(page)
    if not page_config:
        return render(request, "wewa/not_found.html", status=404)
    
    try:
        owner = Owner.objects.get(user=request.user)
    except Owner.DoesNotExist:
        return render(request, "wewa/not_found.html", status=404)
    
    # Prepare context with data
    context = {
        "page": page,
        "page_config": page_config,
        "nav_items": [
            ("dashboard", "Tableau de bord", "layout-dashboard"),
            ("motorcycles", "Mes Motos", "bike"),
            ("rides", "Courses", "car"),
            ("drivers", "Mes Chauffeurs", "users"),
        ],
    }
    
    # Add page-specific data
    if page == "dashboard":
        motorcycles = Motorcycle.objects.filter(owner=owner)
        context.update({
            "total_motorcycles": motorcycles.count(),
            "total_drivers": Driver.objects.filter(assigned_motorcycle__owner=owner).distinct().count(),
            "monthly_revenue": 0,  # Calculate from rides
            "active_rides": Ride.objects.filter(
                driver__assigned_motorcycle__owner=owner,
                status__in=['PENDING', 'ACCEPTED', 'IN_PROGRESS']
            ).count(),
            "recent_rides": Ride.objects.filter(
                driver__assigned_motorcycle__owner=owner
            ).select_related('driver', 'customer')[:5],
            "motorcycles": motorcycles,
        })
    
    elif page == "motorcycles":
        context["motorcycles"] = Motorcycle.objects.filter(owner=owner)
    
    elif page == "rides":
        context["rides"] = Ride.objects.filter(
            driver__assigned_motorcycle__owner=owner
        ).select_related('driver', 'customer')[:50]
    
    elif page == "drivers":
        context["drivers"] = Driver.objects.filter(
            assigned_motorcycle__owner=owner
        ).distinct()
    
    return render(request, page_config['template'], context)
