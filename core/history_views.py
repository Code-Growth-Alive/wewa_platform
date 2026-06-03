"""
Vues pour consulter l'historique des modifications
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from drf_spectacular.utils import extend_schema

from users.models import User, Customer, Driver, Owner
from rides.models import Ride, Delivery
from motorcycles.models import Motorcycle, Maintenance
from payments.models import Payment
from users.serializers import UserSerializer
from rides.serializers import RideSerializer
from motorcycles.serializers import MotorcycleSerializer
from payments.serializers import PaymentSerializer


class HistoryPermission:
    """Permission personnalisée pour l'accès à l'historique"""
    
    @staticmethod
    def can_view_history(user, model_name=None):
        """Vérifier si l'utilisateur peut voir l'historique"""
        # Admins peuvent tout voir
        if user.role == 'ADMIN':
            return True
        
        # Owners peuvent voir l'historique de leurs motos et chauffeurs
        if user.role == 'OWNER' and model_name in ['Motorcycle', 'Maintenance']:
            return True
        
        # Drivers peuvent voir leur propre historique
        if user.role == 'DRIVER' and model_name in ['Driver', 'Ride', 'Delivery']:
            return True
        
        # Customers peuvent voir leur propre historique
        if user.role == 'CUSTOMER' and model_name in ['Customer', 'Ride', 'Delivery']:
            return True
        
        return False


class UserHistoryViewSet(viewsets.ViewSet):
    """Historique des modifications des utilisateurs"""
    permission_classes = [IsAuthenticated]
    queryset = User.objects.none()
    serializer_class = UserSerializer
    
    @extend_schema(
        tags=['History'],
        summary='Get my user history',
        description='Get the last 20 changes to the current user\'s profile.',
        responses={200: None}
    )
    @action(detail=False, methods=['get'])
    def my_history(self, request):
        """Récupérer l'historique de l'utilisateur connecté"""
        user = request.user
        
        # Récupérer l'historique du User
        user_history = user.history.all()[:20]  # Dernières 20 modifications
        
        history_data = []
        for record in user_history:
            history_data.append({
                'id': record.history_id,
                'date': record.history_date,
                'type': record.history_type,  # + (créé), ~ (modifié), - (supprimé)
                'user': record.history_user.email if record.history_user else None,
                'changes': self._get_changes(record)
            })
        
        return Response({
            'user_email': user.email,
            'history': history_data
        })
    
    @extend_schema(
        tags=['History'],
        summary='Get user history by ID (Admin)',
        description='Admin-only endpoint to get the last 50 changes for any user.',
        responses={200: None}
    )
    @action(detail=True, methods=['get'])
    def user_history(self, request, pk=None):
        """Récupérer l'historique d'un utilisateur spécifique (Admin only)"""
        if request.user.role != 'ADMIN':
            return Response(
                {'error': 'Permission refusée'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        user_history = user.history.all()[:50]
        
        history_data = []
        for record in user_history:
            history_data.append({
                'id': record.history_id,
                'date': record.history_date,
                'type': record.history_type,
                'changed_by': record.history_user.email if record.history_user else 'System',
                'changes': self._get_changes(record)
            })
        
        return Response({
            'user_id': user.id,
            'user_email': user.email,
            'history': history_data
        })
    
    def _get_changes(self, record):
        """Extraire les changements d'un enregistrement historique"""
        if record.prev_record:
            delta = record.diff_against(record.prev_record)
            changes = []
            for change in delta.changes:
                changes.append({
                    'field': change.field,
                    'old': str(change.old),
                    'new': str(change.new)
                })
            return changes
        return []


class RideHistoryViewSet(viewsets.ViewSet):
    """Historique des courses"""
    permission_classes = [IsAuthenticated]
    queryset = Ride.objects.none()
    serializer_class = RideSerializer
    
    @extend_schema(
        tags=['History'],
        summary='Get ride history',
        description='Get the full history of changes for a specific ride.',
        responses={200: None}
    )
    @action(detail=True, methods=['get'])
    def ride_history(self, request, pk=None):
        """Récupérer l'historique d'une course"""
        try:
            ride = Ride.objects.get(pk=pk)
        except Ride.DoesNotExist:
            return Response(
                {'error': 'Course introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Vérifier les permissions
        user = request.user
        can_view = (
            user.role == 'ADMIN' or
            (user.role == 'CUSTOMER' and ride.customer.user == user) or
            (user.role == 'DRIVER' and ride.driver and ride.driver.user == user)
        )
        
        if not can_view:
            return Response(
                {'error': 'Permission refusée'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer l'historique
        ride_history = ride.history.all()
        
        history_data = []
        for record in ride_history:
            history_data.append({
                'id': record.history_id,
                'date': record.history_date,
                'type': record.history_type,
                'status': record.status,
                'estimated_price': str(record.estimated_price),
                'final_price': str(record.final_price) if record.final_price else None,
                'changed_by': record.history_user.email if record.history_user else 'System',
                'changes': self._get_changes(record)
            })
        
        return Response({
            'ride_id': ride.id,
            'current_status': ride.status,
            'history': history_data
        })
    
    @extend_schema(
        tags=['History'],
        summary='Get ride status changes',
        description='Get status change history for all rides accessible to the current user.',
        responses={200: None}
    )
    @action(detail=False, methods=['get'])
    def status_changes(self, request):
        """Historique des changements de statut pour les courses de l'utilisateur"""
        user = request.user
        
        if user.role == 'CUSTOMER':
            rides = Ride.objects.filter(customer__user=user)
        elif user.role == 'DRIVER':
            rides = Ride.objects.filter(driver__user=user)
        elif user.role == 'ADMIN':
            rides = Ride.objects.all()[:100]  # Limiter pour les admins
        else:
            return Response({'error': 'Permission refusée'}, status=status.HTTP_403_FORBIDDEN)
        
        status_changes = []
        
        for ride in rides:
            # Récupérer seulement les changements de statut
            for record in ride.history.all():
                if record.prev_record:
                    delta = record.diff_against(record.prev_record)
                    for change in delta.changes:
                        if change.field == 'status':
                            status_changes.append({
                                'ride_id': ride.id,
                                'date': record.history_date,
                                'old_status': change.old,
                                'new_status': change.new,
                                'changed_by': record.history_user.email if record.history_user else 'System'
                            })
        
        # Trier par date décroissante
        status_changes.sort(key=lambda x: x['date'], reverse=True)
        
        return Response({
            'status_changes': status_changes[:50]  # Derniers 50 changements
        })
    
    def _get_changes(self, record):
        """Extraire les changements d'un enregistrement historique"""
        if record.prev_record:
            delta = record.diff_against(record.prev_record)
            changes = []
            for change in delta.changes:
                changes.append({
                    'field': change.field,
                    'old': str(change.old),
                    'new': str(change.new)
                })
            return changes
        return []


class MotorcycleHistoryViewSet(viewsets.ViewSet):
    """Historique des motos"""
    permission_classes = [IsAuthenticated]
    queryset = Motorcycle.objects.none()
    serializer_class = MotorcycleSerializer
    
    @extend_schema(
        tags=['History'],
        summary='Get motorcycle history',
        description='Get the full history of changes for a specific motorcycle.',
        responses={200: None}
    )
    @action(detail=True, methods=['get'])
    def motorcycle_history(self, request, pk=None):
        """Récupérer l'historique d'une moto"""
        try:
            motorcycle = Motorcycle.objects.get(pk=pk)
        except Motorcycle.DoesNotExist:
            return Response(
                {'error': 'Moto introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Vérifier les permissions
        user = request.user
        can_view = (
            user.role == 'ADMIN' or
            (user.role == 'OWNER' and motorcycle.owner.user == user) or
            (user.role == 'DRIVER' and motorcycle.assigned_driver and motorcycle.assigned_driver.user == user)
        )
        
        if not can_view:
            return Response(
                {'error': 'Permission refusée'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer l'historique
        motorcycle_history = motorcycle.history.all()
        
        history_data = []
        for record in motorcycle_history:
            history_data.append({
                'id': record.history_id,
                'date': record.history_date,
                'type': record.history_type,
                'plate_number': record.plate_number,
                'is_active': record.is_active,
                'assigned_driver_id': record.assigned_driver_id,
                'changed_by': record.history_user.email if record.history_user else 'System',
                'changes': self._get_changes(record)
            })
        
        return Response({
            'motorcycle_id': motorcycle.id,
            'plate_number': motorcycle.plate_number,
            'history': history_data
        })
    
    @extend_schema(
        tags=['History'],
        summary='Get driver assignment history',
        description='Get the history of driver assignments for motorcycles. Owner or Admin only.',
        responses={200: None}
    )
    @action(detail=False, methods=['get'])
    def driver_assignments(self, request):
        """Historique des assignations de chauffeurs (Owner only)"""
        user = request.user
        
        if user.role not in ['ADMIN', 'OWNER']:
            return Response(
                {'error': 'Permission refusée'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer les motos
        if user.role == 'OWNER':
            motorcycles = Motorcycle.objects.filter(owner__user=user)
        else:
            motorcycles = Motorcycle.objects.all()[:100]
        
        assignments = []
        
        for motorcycle in motorcycles:
            # Rechercher les changements d'assignation de chauffeur
            for record in motorcycle.history.all():
                if record.prev_record:
                    delta = record.diff_against(record.prev_record)
                    for change in delta.changes:
                        if change.field == 'assigned_driver_id':
                            assignments.append({
                                'motorcycle_id': motorcycle.id,
                                'plate_number': motorcycle.plate_number,
                                'date': record.history_date,
                                'old_driver_id': change.old,
                                'new_driver_id': change.new,
                                'changed_by': record.history_user.email if record.history_user else 'System'
                            })
        
        # Trier par date décroissante
        assignments.sort(key=lambda x: x['date'], reverse=True)
        
        return Response({
            'assignments': assignments[:50]
        })
    
    def _get_changes(self, record):
        """Extraire les changements"""
        if record.prev_record:
            delta = record.diff_against(record.prev_record)
            changes = []
            for change in delta.changes:
                changes.append({
                    'field': change.field,
                    'old': str(change.old),
                    'new': str(change.new)
                })
            return changes
        return []


class PaymentHistoryViewSet(viewsets.ViewSet):
    """Historique des paiements (Admin only)"""
    permission_classes = [IsAuthenticated]
    queryset = Payment.objects.none()
    serializer_class = PaymentSerializer
    
    @extend_schema(
        tags=['History'],
        summary='Get payment history (Admin)',
        description='Admin-only endpoint to get the full history of changes for a specific payment.',
        responses={200: None}
    )
    @action(detail=True, methods=['get'])
    def payment_history(self, request, pk=None):
        """Récupérer l'historique d'un paiement"""
        if request.user.role != 'ADMIN':
            return Response(
                {'error': 'Permission refusée - Admin seulement'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            payment = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Paiement introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Récupérer l'historique
        payment_history = payment.history.all()
        
        history_data = []
        for record in payment_history:
            history_data.append({
                'id': record.history_id,
                'date': record.history_date,
                'type': record.history_type,
                'status': record.status,
                'amount': str(record.amount),
                'method': record.method,
                'transaction_id': record.transaction_id,
                'changed_by': record.history_user.email if record.history_user else 'System',
                'changes': self._get_changes(record)
            })
        
        return Response({
            'payment_id': payment.id,
            'current_status': payment.status,
            'history': history_data
        })
    
    @extend_schema(
        tags=['History'],
        summary='Get recent payment changes (Admin)',
        description='Admin-only endpoint to get all payment changes from the last 24 hours.',
        responses={200: None}
    )
    @action(detail=False, methods=['get'])
    def recent_changes(self, request):
        """Changements récents de paiements (dernières 24h)"""
        if request.user.role != 'ADMIN':
            return Response(
                {'error': 'Permission refusée'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer tous les paiements modifiés dans les 24 dernières heures
        yesterday = timezone.now() - timedelta(days=1)
        
        from simple_history.models import HistoricalRecords
        from payments.models import Payment
        
        # Récupérer les changements récents
        recent_payments = Payment.objects.filter(updated_at__gte=yesterday)
        
        changes = []
        for payment in recent_payments:
            payment_changes = payment.history.filter(history_date__gte=yesterday)
            for record in payment_changes:
                if record.prev_record:
                    delta = record.diff_against(record.prev_record)
                    if delta.changes:
                        changes.append({
                            'payment_id': payment.id,
                            'date': record.history_date,
                            'changed_by': record.history_user.email if record.history_user else 'System',
                            'changes': [
                                {
                                    'field': change.field,
                                    'old': str(change.old),
                                    'new': str(change.new)
                                }
                                for change in delta.changes
                            ]
                        })
        
        # Trier par date décroissante
        changes.sort(key=lambda x: x['date'], reverse=True)
        
        return Response({
            'recent_changes': changes[:100]
        })
    
    def _get_changes(self, record):
        """Extraire les changements"""
        if record.prev_record:
            delta = record.diff_against(record.prev_record)
            changes = []
            for change in delta.changes:
                changes.append({
                    'field': change.field,
                    'old': str(change.old),
                    'new': str(change.new)
                })
            return changes
        return []
