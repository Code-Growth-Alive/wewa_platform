from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter, OpenApiExample
from .models import Motorcycle, Maintenance
from .serializers import (
    MotorcycleSerializer, 
    MotorcycleCreateSerializer,
    MotorcycleAssignDriverSerializer,
    MaintenanceSerializer,
    FleetStatsSerializer,
    DriverBasicSerializer
)
from users.models import Driver, Owner
from notifications.tasks import notify_driver_assignment, notify_maintenance_scheduled, notify_maintenance_completed
import logging

logger = logging.getLogger(__name__)


class StandardResultsPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class MotorcycleViewSet(viewsets.ModelViewSet):
    """
    Gestion complète des motos
    
    CRUD pour les motos:
    - Propriétaires enregistrent leurs motos
    - Peuvent assigner des chauffeurs
    - Admins peuvent voir toutes les motos
    - Historique de maintenance
    """
    queryset = Motorcycle.objects.all()
    serializer_class = MotorcycleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination

    def get_queryset(self):
        """Filtrer les motos selon le rôle"""
        user = self.request.user
        
        if user.role == 'OWNER':
            return Motorcycle.objects.filter(owner__user=user).select_related(
                'owner__user', 'assigned_driver__user'
            )
        elif user.role == 'DRIVER':
            return Motorcycle.objects.filter(assigned_driver__user=user).select_related(
                'owner__user', 'assigned_driver__user'
            )
        elif user.role == 'ADMIN':
            return Motorcycle.objects.all().select_related(
                'owner__user', 'assigned_driver__user'
            )
        
        return Motorcycle.objects.none()

    def get_serializer_class(self):
        if self.action == 'create':
            return MotorcycleCreateSerializer
        return MotorcycleSerializer

    @extend_schema(
        tags=['Motorcycles - CRUD'],
        summary='Créer une nouvelle moto',
        description='Enregistre une nouvelle moto (propriétaires uniquement)',
        examples=[
            OpenApiExample(
                'Register Motorcycle',
                value={
                    "plate_number": "KI-123-ABC",
                    "make": "Honda",
                    "model": "Wave",
                    "year": 2023,
                    "color": "Red",
                    "registration_number": "REG-123",
                    "vin": "VIN-123456"
                }
            )
        ],
        responses={
            201: OpenApiResponse(description='Moto enregistrée'),
            403: OpenApiResponse(description='Seuls les propriétaires'),
            404: OpenApiResponse(description='Profil propriétaire introuvable')
        }
    )
    def create(self, request, *args, **kwargs):
        """Créer une moto (Owner uniquement)"""
        if request.user.role != 'OWNER':
            return Response(
                {"error": "Seuls les propriétaires peuvent enregistrer des motos"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            owner = Owner.objects.get(user=request.user)
        except Owner.DoesNotExist:
            return Response(
                {"error": "Profil propriétaire introuvable"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        motorcycle = serializer.save(owner=owner)
        
        return Response(
            MotorcycleSerializer(motorcycle).data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=['Motorcycles - Fleet Management'],
        summary='Assigner un chauffeur à une moto',
        description='Propriétaire assigne un chauffeur à sa moto (US-07)',
        request=MotorcycleAssignDriverSerializer,
        examples=[
            OpenApiExample(
                'Assign Driver',
                value={"driver_id": 1}
            )
        ],
        responses={
            200: OpenApiResponse(description='Chauffeur assigné'),
            400: OpenApiResponse(description='Moto déjà assignée'),
            403: OpenApiResponse(description='Non autorisé')
        }
    )
    @action(detail=True, methods=['post'])
    def assign_driver(self, request, pk=None):
        """Assigner un chauffeur à une moto (US-07)"""
        motorcycle = self.get_object()
        
        # Vérifier que c'est le propriétaire
        if request.user.role != 'OWNER' or motorcycle.owner.user != request.user:
            return Response(
                {"error": "Seul le propriétaire peut assigner un chauffeur"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = MotorcycleAssignDriverSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        driver = get_object_or_404(Driver, id=serializer.validated_data['driver_id'])
        
        # Vérifier si la moto a déjà un chauffeur
        if motorcycle.assigned_driver:
            return Response(
                {"error": "Cette moto a déjà un chauffeur assigné"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Assigner le chauffeur
        motorcycle.assign_driver(driver)
        
        # Notifier le chauffeur de manière ASYNCHRONE
        notify_driver_assignment.delay(driver.id, motorcycle.id, 'assigned')
        
        # Notify admins about driver assignment
        from notifications.tasks import notify_motorcycle_action
        notify_motorcycle_action.delay(
            motorcycle.id,
            'assigned',
            request.user.email
        )
        
        return Response({
            "message": "Chauffeur assigné avec succès",
            "motorcycle": MotorcycleSerializer(motorcycle).data
        })

    @extend_schema(
        tags=['Motorcycles - Fleet Management'],
        summary='Désassigner un chauffeur',
        description='Propriétaire désassigne un chauffeur de sa moto',
        responses={
            200: OpenApiResponse(description='Chauffeur désassigné'),
            400: OpenApiResponse(description='Aucun chauffeur assigné'),
            403: OpenApiResponse(description='Non autorisé')
        }
    )
    @action(detail=True, methods=['post'])
    def unassign_driver(self, request, pk=None):
        """Désassigner un chauffeur"""
        motorcycle = self.get_object()
        
        if request.user.role != 'OWNER' or motorcycle.owner.user != request.user:
            return Response(
                {"error": "Seul le propriétaire peut désassigner un chauffeur"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not motorcycle.assigned_driver:
            return Response(
                {"error": "Aucun chauffeur assigné à cette moto"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        driver = motorcycle.assigned_driver
        driver.plate_number = None
        driver.save()
        
        motorcycle.assigned_driver = None
        motorcycle.save()
        
        # Notifier le chauffeur de manière ASYNCHRONE
        notify_driver_assignment.delay(driver.id, motorcycle.id, 'unassigned')
        
        return Response({"message": "Chauffeur désassigné avec succès"})

    @extend_schema(
        tags=['Motorcycles - CRUD'],
        summary='Motos disponibles',
        description='Liste des motos disponibles sans chauffeur assigné (propriétaires)',
        responses={
            200: OpenApiResponse(description='Liste des motos disponibles')
        }
    )
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Motos disponibles (sans chauffeur)"""
        if request.user.role != 'OWNER':
            return Response(
                {"error": "Accès refusé"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        owner = Owner.objects.get(user=request.user)
        motorcycles = Motorcycle.objects.filter(
            owner=owner,
            assigned_driver__isnull=True,
            is_active=True
        )
        
        serializer = self.get_serializer(motorcycles, many=True)
        return Response(serializer.data)


class FleetManagementViewSet(viewsets.ModelViewSet):
    """
    Gestion de flotte pour propriétaires (US-20)
    
    Statistiques et gestion d'une flotte de motos
    """
    serializer_class = MotorcycleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination

    def get_queryset(self):
        user = self.request.user
        
        if user.role == 'OWNER':
            return Motorcycle.objects.filter(owner__user=user).select_related(
                'owner', 'assigned_driver'
            )
        elif user.role == 'ADMIN':
            return Motorcycle.objects.all().select_related('owner', 'assigned_driver')
        
        return Motorcycle.objects.none()

    @extend_schema(
        tags=['Motorcycles - Fleet Management'],
        summary='Statistiques de flotte',
        description='Statistiques complètes sur la flotte du propriétaire (US-20)',
        responses={
            200: OpenApiResponse(description='Statistiques de la flotte'),
            403: OpenApiResponse(description='Seuls les propriétaires')
        }
    )
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques de la flotte (US-20)"""
        if request.user.role != 'OWNER':
            return Response(
                {"error": "Accès refusé"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        owner = Owner.objects.get(user=request.user)
        motorcycles = Motorcycle.objects.filter(owner=owner)
        
        stats = {
            'total_motorcycles': motorcycles.count(),
            'active_motorcycles': motorcycles.filter(is_active=True).count(),
            'assigned_motorcycles': motorcycles.filter(assigned_driver__isnull=False).count(),
            'available_motorcycles': motorcycles.filter(
                assigned_driver__isnull=True, 
                is_active=True
            ).count(),
            'maintenance_pending': Maintenance.objects.filter(
                motorcycle__owner=owner,
                status__in=['SCHEDULED', 'IN_PROGRESS']
            ).count()
        }
        
        serializer = FleetStatsSerializer(stats)
        return Response(serializer.data)

    @extend_schema(
        tags=['Motorcycles - Fleet Management'],
        summary='Performance de la flotte',
        description='Métriques de performance des motos et chauffeurs assignés',
        responses={
            200: OpenApiResponse(description='Données de performance'),
            403: OpenApiResponse(description='Non autorisé')
        }
    )
    @action(detail=False, methods=['get'])
    def performance(self, request):
        """Performance de la flotte"""
        if request.user.role != 'OWNER':
            return Response(
                {"error": "Accès refusé"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        owner = Owner.objects.get(user=request.user)
        motorcycles = Motorcycle.objects.filter(owner=owner).select_related('assigned_driver')
        
        performance = []
        for moto in motorcycles:
            if moto.assigned_driver:
                driver = moto.assigned_driver
                performance.append({
                    'plate_number': moto.plate_number,
                    'driver_email': driver.user.email,
                    'rating': float(driver.rating),
                    'total_rides': driver.total_rides,
                    'is_available': driver.is_available
                })
        
        return Response(performance)


class MaintenanceViewSet(viewsets.ModelViewSet):
    """
    Gestion de maintenance (US-20)
    
    Planification et suivi de la maintenance préventive
    """
    serializer_class = MaintenanceSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination

    def get_queryset(self):
        user = self.request.user
        
        if user.role == 'OWNER':
            return Maintenance.objects.filter(
                motorcycle__owner__user=user
            ).select_related('motorcycle', 'created_by')
        elif user.role == 'ADMIN':
            return Maintenance.objects.all().select_related('motorcycle', 'created_by')
        
        return Maintenance.objects.none()

    @extend_schema(
        tags=['Motorcycles - Maintenance'],
        summary='Planifier une maintenance',
        description='Planifie une maintenance préventive pour une moto',
        examples=[
            OpenApiExample(
                'Schedule Maintenance',
                value={
                    "motorcycle_id": 1,
                    "type": "OIL_CHANGE",
                    "scheduled_date": "2026-04-15",
                    "description": "Regular oil change and filter replacement",
                    "estimated_cost": 50.00
                }
            )
        ],
        responses={
            201: OpenApiResponse(description='Maintenance planifiée'),
            400: OpenApiResponse(description='Erreur de validation')
        }
    )
    def create(self, request, *args, **kwargs):
        """Créer une planification de maintenance"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        maintenance = serializer.save(created_by=request.user)
        
        # Notifier de manière ASYNCHRONE
        notify_maintenance_scheduled.delay(maintenance.id)
        
        return Response(
            MaintenanceSerializer(maintenance).data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=['Motorcycles - Maintenance'],
        summary='Marquer maintenance comme complétée',
        description='Marque une maintenance comme complétée',
        responses={
            200: OpenApiResponse(description='Maintenance complétée'),
            400: OpenApiResponse(description='Statut invalide')
        }
    )
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Marquer comme complétée"""
        maintenance = self.get_object()
        
        if maintenance.status == 'COMPLETED':
            return Response(
                {"error": "Cette maintenance est déjà complétée"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        maintenance.status = 'COMPLETED'
        maintenance.completion_date = timezone.now()
        maintenance.save()
        
        # Notifier de manière ASYNCHRONE
        notify_maintenance_completed.delay(maintenance.id)
        
        return Response({
            "message": "Maintenance marquée comme complétée",
            "maintenance": MaintenanceSerializer(maintenance).data
        })

    @extend_schema(
        tags=['Motorcycles - Maintenance'],
        summary='Maintenance en attente',
        description='Liste des maintenances en attente',
        responses={
            200: OpenApiResponse(description='Liste des maintenances')
        }
    )
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Maintenances en attente"""
        pending_maintenance = self.get_queryset().filter(
            status__in=['SCHEDULED', 'IN_PROGRESS']
        )
        
        serializer = self.get_serializer(pending_maintenance, many=True)
        return Response({
            'count': pending_maintenance.count(),
            'results': serializer.data
        })
