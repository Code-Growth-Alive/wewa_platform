from django.shortcuts import render


ADMIN_PAGES = {
    "dashboard": {
        "title": "Tableau de bord",
        "subtitle": "Vue d'ensemble des activités WEWA en temps réel",
        "endpoint": "/api/dashboard/",
    },
    "users": {
        "title": "Gestion des utilisateurs",
        "subtitle": "Gérez les passagers, chauffeurs et propriétaires",
        "endpoint": "/api/users/",
    },
    "rides": {
        "title": "Courses & Chauffeurs",
        "subtitle": "Suivez les courses et l'activité des chauffeurs",
        "endpoint": "/api/rides/",
    },
    "deliveries": {
        "title": "Livraisons",
        "subtitle": "Suivez les livraisons et leurs statuts",
        "endpoint": "/api/deliveries/",
    },
    "payments": {
        "title": "Paiements",
        "subtitle": "Contrôlez les paiements, revenus et transactions",
        "endpoint": "/api/payments/",
    },
    "analytics": {
        "title": "Statistiques & Analytics",
        "subtitle": "Visualisez les performances de la plateforme",
        "endpoint": "/api/analytics/",
    },
    "support": {
        "title": "Support",
        "subtitle": "Gérez les alertes SOS et les demandes urgentes",
        "endpoint": "/api/sos/",
    },
    "notifications": {
        "title": "Notifications",
        "subtitle": "Consultez et traitez les notifications système",
        "endpoint": "/api/notifications/",
    },
    "settings": {
        "title": "Paramètres",
        "subtitle": "Configurez les préférences de la plateforme",
        "endpoint": "/api/profile/",
    },
}

OWNER_PAGES = {
    "dashboard": {
        "title": "Tableau de bord",
        "subtitle": "Vue d'ensemble de votre activité",
        "endpoint": "/api/motorcycles/",
    },
    "motorcycles": {
        "title": "Mes Motos",
        "subtitle": "Gérez votre flotte de motos",
        "endpoint": "/api/motorcycles/",
    },
    "rides": {
        "title": "Courses",
        "subtitle": "Suivez les courses liées à votre flotte",
        "endpoint": "/api/rides/",
    },
    "drivers": {
        "title": "Mes Chauffeurs",
        "subtitle": "Gérez vos chauffeurs et leurs affectations",
        "endpoint": "/api/users/",
    },
}


def landing(request):
    return render(request, "web/landing.html")


def auth_page(request, page):
    allowed = {"login", "forgot-password", "verify-otp", "reset-password"}
    template = f"web/auth/{page}.html" if page in allowed else "web/not_found.html"
    return render(request, template)


def admin_page(request, page="dashboard"):
    page_config = ADMIN_PAGES.get(page)
    if not page_config:
        return render(request, "web/not_found.html", status=404)
    return render(
        request,
        "web/console.html",
        {
            "area": "admin",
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
        },
    )


def owner_page(request, page="dashboard"):
    page_config = OWNER_PAGES.get(page)
    if not page_config:
        return render(request, "web/not_found.html", status=404)
    return render(
        request,
        "web/console.html",
        {
            "area": "owner",
            "page": page,
            "page_config": page_config,
            "nav_items": [
                ("dashboard", "Tableau de bord", "layout-dashboard"),
                ("motorcycles", "Mes Motos", "bike"),
                ("rides", "Courses", "car"),
                ("drivers", "Mes Chauffeurs", "users"),
            ],
        },
    )
