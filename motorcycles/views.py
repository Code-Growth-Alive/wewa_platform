from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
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


class MotorcycleViewSet(viewsets.ModelViewSet):
    queryset = Motorcycle.objects.all()
    serializer_class = MotorcycleSerializer
    permission_classes = [IsAuthenticated]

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
        tags=['Motorcycles'],
        summary='Create a motorcycle',
        description='Owner registers a new motorcycle. Only USER role OWNER can create.',
        request=MotorcycleCreateSerializer,
        responses={201: MotorcycleSerializer}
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
        tags=['Motorcycles'],
        summary='Assign driver to motorcycle',
        description='Owner assigns a driver to their motorcycle.',
        request=MotorcycleAssignDriverSerializer,
        responses={200: MotorcycleSerializer}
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
        tags=['Motorcycles'],
        summary='Unassign driver from motorcycle',
        description='Owner removes the driver assignment from their motorcycle.',
        responses={200: None}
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
        tags=['Motorcycles'],
        summary='List available motorcycles',
        description='Owner views their motorcycles that have no driver assigned and are active.',
        responses={200: MotorcycleSerializer(many=True)}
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
    """Gestion de flotte pour propriétaires (US-20)"""
    serializer_class = MotorcycleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Guard for drf-spectacular schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Motorcycle.objects.none()
        user = self.request.user
        
        if user.role == 'OWNER':
            return Motorcycle.objects.filter(owner__user=user).select_related(
                'owner', 'assigned_driver'
            )
        elif user.role == 'ADMIN':
            return Motorcycle.objects.all().select_related('owner', 'assigned_driver')
        
        return Motorcycle.objects.none()

    @extend_schema(
        tags=['Fleet Management'],
        summary='Register a new motorcycle',
        description='Owner registers a new motorcycle in their fleet.',
        request=MotorcycleSerializer,
        responses={201: MotorcycleSerializer}
    )
    def create(self, request, *args, **kwargs):
        """Enregistrer une nouvelle moto"""
        if request.user.role != 'OWNER':
            return Response(
                {"error": "Seuls les propriétaires peuvent enregistrer des motos"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        owner = Owner.objects.get(user=request.user)
        motorcycle = serializer.save(owner=owner)
        
        # Notify admins about new motorcycle
        from notifications.tasks import notify_motorcycle_action
        notify_motorcycle_action.delay(
            motorcycle.id,
            'created',
            request.user.email
        )
        
        return Response(
            MotorcycleSerializer(motorcycle).data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=['Fleet Management'],
        summary='Assign driver to motorcycle',
        description='Assign a driver to a fleet motorcycle by driver_id.',
        responses={200: MotorcycleSerializer}
    )
    @action(detail=True, methods=['post'])
    def assign_driver(self, request, pk=None):
        """Assigner un chauffeur à une moto"""
        motorcycle = self.get_object()
        # Accepter à la fois driver_id et assigned_driver_id pour compatibilité
        driver_id = request.data.get('driver_id') or request.data.get('assigned_driver_id')
        
        if not driver_id:
            return Response(
                {"error": "driver_id ou assigned_driver_id requis"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            driver = Driver.objects.get(id=driver_id)
        except Driver.DoesNotExist:
            return Response(
                {"error": f"Chauffeur avec l'ID {driver_id} introuvable"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if hasattr(driver, 'motorcycle') and driver.motorcycle:
            return Response(
                {"error": "Ce chauffeur est déjà assigné à une moto"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        motorcycle.assign_driver(driver)
        
        return Response({
            "message": "Chauffeur assigné avec succès",
            "motorcycle": MotorcycleSerializer(motorcycle).data
        })

    @extend_schema(
        tags=['Fleet Management'],
        summary='Unassign driver from motorcycle',
        description='Remove the assigned driver from a fleet motorcycle.',
        responses={200: None}
    )
    @action(detail=True, methods=['post'])
    def unassign_driver(self, request, pk=None):
        """Retirer le chauffeur assigné"""
        motorcycle = self.get_object()
        
        if not motorcycle.assigned_driver:
            return Response(
                {"error": "Aucun chauffeur assigné"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        driver = motorcycle.assigned_driver
        driver.plate_number = None
        driver.save()
        
        motorcycle.assigned_driver = None
        motorcycle.save()
        
        return Response({"message": "Chauffeur retiré avec succès"})

    @extend_schema(
        tags=['Fleet Management'],
        summary='Fleet statistics',
        description='Get fleet statistics including total, active, assigned, and available motorcycle counts.',
        responses={200: FleetStatsSerializer}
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
        tags=['Fleet Management'],
        summary='Fleet performance',
        description='Get fleet performance data including driver ratings and ride counts.',
        responses={200: None}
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
    """Gestion de maintenance (US-20)"""
    serializer_class = MaintenanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Guard for drf-spectacular schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Maintenance.objects.none()
        user = self.request.user
        
        if user.role == 'OWNER':
            owner = Owner.objects.get(user=user)
            return Maintenance.objects.filter(
                motorcycle__owner=owner
            ).select_related('motorcycle')
        elif user.role == 'ADMIN':
            return Maintenance.objects.all().select_related('motorcycle')
        
        return Maintenance.objects.none()

    @extend_schema(
        tags=['Maintenance'],
        summary='Schedule maintenance',
        description='Owner or admin schedules maintenance for a motorcycle.',
        request=MaintenanceSerializer,
        responses={201: MaintenanceSerializer}
    )
    def create(self, request, *args, **kwargs):
        """Planifier une maintenance"""
        if request.user.role not in ['OWNER', 'ADMIN']:
            return Response(
                {"error": "Accès refusé"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Vérifier que la moto appartient au propriétaire
        if request.user.role == 'OWNER':
            motorcycle_id = serializer.validated_data['motorcycle'].id
            owner = Owner.objects.get(user=request.user)
            if not Motorcycle.objects.filter(id=motorcycle_id, owner=owner).exists():
                return Response(
                    {"error": "Cette moto ne vous appartient pas"},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        maintenance = serializer.save()
        
        # Notifier le chauffeur de manière ASYNCHRONE
        notify_maintenance_scheduled.delay(maintenance.id)
        
        return Response(
            MaintenanceSerializer(maintenance).data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=['Maintenance'],
        summary='Complete maintenance',
        description='Mark a scheduled or in-progress maintenance as completed.',
        responses={200: MaintenanceSerializer}
    )
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Marquer la maintenance comme terminée"""
        maintenance = self.get_object()
        
        if maintenance.status == 'COMPLETED':
            return Response(
                {"error": "Cette maintenance est déjà terminée"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        maintenance.complete_maintenance()
        
        # Notifier le chauffeur de manière ASYNCHRONE
        notify_maintenance_completed.delay(maintenance.id)
        
        return Response({
            "message": "Maintenance terminée",
            "maintenance": MaintenanceSerializer(maintenance).data
        })

    @extend_schema(
        tags=['Maintenance'],
        summary='List pending maintenance',
        description='List all scheduled or in-progress maintenance tasks.',
        responses={200: MaintenanceSerializer(many=True)}
    )
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Liste des maintenances en attente"""
        queryset = self.get_queryset().filter(
            status__in=['SCHEDULED', 'IN_PROGRESS']
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)