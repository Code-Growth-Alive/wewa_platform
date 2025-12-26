from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Motorcycle
from .serializers import (
    MotorcycleSerializer, 
    MotorcycleCreateSerializer,
    MotorcycleAssignDriverSerializer
)
from users.models import Driver, Owner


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
        
        return Response({
            "message": "Chauffeur assigné avec succès",
            "motorcycle": MotorcycleSerializer(motorcycle).data
        })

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
        
        return Response({"message": "Chauffeur désassigné avec succès"})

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