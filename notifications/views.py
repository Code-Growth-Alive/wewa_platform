from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.throttling import UserRateThrottle
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiParameter
from django.utils import timezone
from django.db.models import Q, Count, Avg, Prefetch
from datetime import timedelta
from django_q.tasks import async_task

from .models import Notification, Message, SOS, Rating
from .serializers import (
    NotificationSerializer, MessageSerializer, MessageCreateSerializer,
    ConversationSerializer, SOSSerializer, SOSCreateSerializer,
    SOSResolveSerializer, RatingSerializer, RatingCreateSerializer,
    RatingStatsSerializer
)
from .tasks import send_notification_async, trigger_sos_alert_async, send_bulk_notifications
import logging

logger = logging.getLogger(__name__)


class SOSRateThrottle(UserRateThrottle):
    """Limit SOS alerts to prevent abuse"""
    rate = '5/hour'


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtrer les notifications par utilisateur"""
        if getattr(self, 'swagger_fake_view', False):
            return Notification.objects.none()
        return Notification.objects.filter(user=self.request.user)
    
    @extend_schema(
        tags=['Notifications'],
        summary='Mark notification as read',
        description='Mark a single notification as read by its ID.',
        responses={200: NotificationSerializer}
    )
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Marquer une notification comme lue"""
        notification = self.get_object()
        notification.mark_as_read()
        
        return Response({
            'message': 'Notification marquée comme lue',
            'notification': NotificationSerializer(notification).data
        })
    
    @extend_schema(
        tags=['Notifications'],
        summary='Mark all notifications as read',
        description='Mark all unread notifications for the current user as read.',
        responses={200: None}
    )
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Marquer toutes les notifications comme lues"""
        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).update(
            is_read=True,
            read_at=timezone.now()
        )
        
        return Response({
            'message': f'{count} notification(s) marquée(s) comme lue(s)',
            'count': count
        })
    
    @extend_schema(
        tags=['Notifications'],
        summary='List unread notifications',
        description='Get all unread notifications for the current user.',
        responses={200: NotificationSerializer(many=True)}
    )
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Obtenir les notifications non lues"""
        notifications = Notification.objects.filter(
            user=request.user,
            is_read=False
        )
        
        serializer = self.get_serializer(notifications, many=True)
        return Response({
            'count': notifications.count(),
            'notifications': serializer.data
        })
    
    @extend_schema(
        tags=['Notifications'],
        summary='Notification statistics',
        description='Get total, unread, and per-type notification counts for the current user.',
        responses={200: None}
    )
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques des notifications"""
        total = Notification.objects.filter(user=request.user).count()
        unread = Notification.objects.filter(user=request.user, is_read=False).count()
        
        by_type = Notification.objects.filter(user=request.user).values('type').annotate(
            count=Count('id')
        )
        
        return Response({
            'total': total,
            'unread': unread,
            'read': total - unread,
            'by_type': list(by_type)
        })


class MessageViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer
    
    def get_queryset(self):
        """Messages envoyés ou reçus par l'utilisateur"""
        if getattr(self, 'swagger_fake_view', False):
            return Message.objects.none()
        user = self.request.user
        return Message.objects.filter(
            Q(sender=user) | Q(recipient=user)
        ).select_related('sender', 'recipient', 'ride')
    
    @extend_schema(
        tags=['Notifications - Messaging'],
        summary='Envoyer un message',
        description='Envoyer un message à un utilisateur. Une notification est envoyée au destinataire.',
        request=MessageCreateSerializer,
        responses={201: MessageSerializer},
        examples=[
            OpenApiExample(
                'Send Message',
                value={
                    'recipient': 2,
                    'content': 'Message de test',
                    'ride': None
                }
            )
        ]
    )
    def create(self, request, *args, **kwargs):
        """Envoyer un message asynchronously"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        message = serializer.save(sender=request.user)
        
        # Créer une notification pour le destinataire de manière ASYNCHRONE
        async_task(
            'notifications.tasks.send_notification_async',
            message.recipient.id,
            'SYSTEM',
            'Nouveau message',
            f'Vous avez reçu un message de {message.sender.email}',
            ride_id=message.ride.id if message.ride else None
        )
        
        logger.info(f"Message sent from {request.user.id} to {message.recipient.id}")
        
        return Response(
            MessageSerializer(message).data,
            status=status.HTTP_201_CREATED
        )
    
    @extend_schema(
        tags=['Notifications - Messaging'],
        summary='Marquer un message comme lu',
        description='Marquer un message reçu comme lu. Seul le destinataire peut effectuer cette action.',
        responses={200: MessageSerializer}
    )
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Marquer un message comme lu"""
        message = self.get_object()
        
        # Seul le destinataire peut marquer comme lu
        if message.recipient != request.user:
            return Response(
                {'error': 'Vous ne pouvez marquer que vos messages reçus comme lus'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not message.is_read:
            message.is_read = True
            message.read_at = timezone.now()
            message.save()
        
        return Response({
            'message': 'Message marqué comme lu',
            'data': MessageSerializer(message).data
        })
    
    @extend_schema(
        tags=['Notifications - Messaging'],
        summary='Lister les conversations',
        description='Obtenir la liste des conversations avec les compteurs de messages non lus.',
        responses={200: ConversationSerializer(many=True)}
    )
    @action(detail=False, methods=['get'])
    def conversations(self, request):
        """Liste des conversations avec nombre de messages non lus"""
        user = request.user
        
        # Obtenir tous les utilisateurs avec qui on a échangé
        sent_to = Message.objects.filter(sender=user).values_list('recipient', flat=True).distinct()
        received_from = Message.objects.filter(recipient=user).values_list('sender', flat=True).distinct()
        
        other_users_ids = set(list(sent_to) + list(received_from))
        
        conversations = []
        for other_user_id in other_users_ids:
            from users.models import User
            other_user = User.objects.get(id=other_user_id)
            
            # Dernier message
            last_message = Message.objects.filter(
                Q(sender=user, recipient=other_user) |
                Q(sender=other_user, recipient=user)
            ).order_by('-sent_at').first()
            
            # Messages non lus
            unread_count = Message.objects.filter(
                sender=other_user,
                recipient=user,
                is_read=False
            ).count()
            
            conversations.append({
                'other_user': other_user,
                'last_message': last_message,
                'unread_count': unread_count
            })
        
        # Trier par date du dernier message
        conversations.sort(key=lambda x: x['last_message'].sent_at if x['last_message'] else timezone.now(), reverse=True)
        
        serializer = ConversationSerializer(conversations, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        tags=['Notifications - Messaging'],
        summary='Get conversation with user',
        description='Get full message history with a specific user. Also marks received messages as read.',
        parameters=[OpenApiParameter('user_id', description='ID of the other user', required=True, type=int)],
        responses={200: MessageSerializer(many=True)}
    )
    @action(detail=False, methods=['get'])
    def conversation_with(self, request):
        """Obtenir la conversation avec un utilisateur spécifique"""
        other_user_id = request.query_params.get('user_id')
        
        if not other_user_id:
            return Response(
                {'error': 'user_id est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from users.models import User
        try:
            other_user = User.objects.get(id=other_user_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        messages = Message.objects.filter(
            Q(sender=request.user, recipient=other_user) |
            Q(sender=other_user, recipient=request.user)
        ).order_by('sent_at')
        
        # Marquer les messages reçus comme lus
        Message.objects.filter(
            sender=other_user,
            recipient=request.user,
            is_read=False
        ).update(is_read=True, read_at=timezone.now())
        
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)


class SOSViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les alertes SOS
    """
    permission_classes = [IsAuthenticated]
    throttle_classes = [SOSRateThrottle]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return SOSCreateSerializer
        elif self.action == 'resolve':
            return SOSResolveSerializer
        return SOSSerializer
    
    def get_queryset(self):
        """Filtrer selon l'utilisateur"""
        if getattr(self, 'swagger_fake_view', False):
            return SOS.objects.none()
        user = self.request.user
        
        # Admin voit tout
        if user.is_staff or (hasattr(user, 'role') and user.role == 'ADMIN'):
            return SOS.objects.all().select_related('user', 'location', 'responder')
        
        # Utilisateur voit ses propres alertes
        return SOS.objects.filter(user=user).select_related('location')
    
    @extend_schema(
        tags=['Notifications - SOS & Alerts'],
        summary='Déclencher une alerte SOS',
        description='Déclencher une alerte SOS d\'urgence qui notifie immédiatement les administrateurs et les services de secours. Les alertes sont limitées à 5 par heure.',
        request=SOSCreateSerializer,
        responses={201: SOSSerializer},
        examples=[
            OpenApiExample(
                'Trigger SOS Alert',
                value={
                    'location': {
                        'latitude': -4.327,
                        'longitude': 15.314,
                        'address': 'Kinshasa, DRC'
                    },
                    'description': 'Accident grave'
                }
            )
        ]
    )
    def create(self, request, *args, **kwargs):
        """Déclencher une alerte SOS ASYNCHRONE (INSTANTANÉ)"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        sos = serializer.save(user=request.user)
        
        # Déclencher l'alerte de manière ASYNCHRONE et INSTANTANÉE
        # Utilise Celery pour notification immédiate sans bloquer la requête
        trigger_sos_alert_async.apply_async(
            args=[sos.id],
            priority=10,  # Priorité maximale
            expires=60  # Expire après 60 secondes si non traité
        )
        
        logger.warning(f"SOS ALERT triggered by user {request.user.id} - Task dispatched")
        
        return Response(
            {
                **SOSSerializer(sos).data,
                'alert_status': 'dispatched',
                'message': 'Alerte SOS envoyée. Les administrateurs sont notifiés immédiatement.'
            },
            status=status.HTTP_201_CREATED
        )
    
    @extend_schema(
        tags=['Notifications - SOS & Alerts'],
        summary='Résoudre une alerte SOS',
        description='Résoudre une alerte SOS active avec des notes de résolution. Admin uniquement.',
        request=SOSResolveSerializer,
        responses={200: SOSSerializer},
        examples=[
            OpenApiExample(
                'Resolve SOS',
                value={'notes': 'Client sécurisé et assisté'}
            )
        ]
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def resolve(self, request, pk=None):
        """Résoudre une alerte SOS (Admin uniquement)"""
        sos = self.get_object()
        
        if sos.status == 'RESOLVED':
            return Response(
                {'error': 'Cette alerte est déjà résolue'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = SOSResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Résoudre l'alerte
        from users.models import Admin
        admin = Admin.objects.get(user=request.user)
        sos.resolve(admin, serializer.validated_data.get('notes', ''))
        
        return Response({
            'message': 'Alerte SOS résolue',
            'sos': SOSSerializer(sos).data
        })
    
    @extend_schema(
        tags=['Notifications - SOS & Alerts'],
        summary='Marquer comme fausse alerte',
        description='Marquer une alerte SOS comme fausse alerte par l\'utilisateur.',
        responses={200: SOSSerializer}
    )
    @action(detail=True, methods=['post'])
    def false_alarm(self, request, pk=None):
        """Marquer comme fausse alerte"""
        sos = self.get_object()
        
        # Seul l'utilisateur ou un admin peut marquer comme fausse alerte
        if sos.user != request.user and not request.user.is_staff:
            return Response(
                {'error': 'Non autorisé'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        sos.status = 'FALSE_ALARM'
        sos.resolved_at = timezone.now()
        sos.save()
        
        return Response({
            'message': 'Marquée comme fausse alerte',
            'sos': SOSSerializer(sos).data
        })
    
    @extend_schema(
        tags=['Notifications - SOS & Alerts'],
        summary='Obtenir les alertes SOS actives',
        description='Récupérer toutes les alertes SOS actuelles non résolues. Admin uniquement.',
        responses={200: SOSSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAdminUser])
    def active(self, request):
        """Obtenir toutes les alertes actives (Admin)"""
        active_sos = SOS.objects.filter(status='ACTIVE').select_related('user', 'location')
        
        serializer = self.get_serializer(active_sos, many=True)
        return Response(serializer.data)


class RatingViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les évaluations
    """
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return RatingCreateSerializer
        return RatingSerializer
    
    def get_queryset(self):
        """Filtrer les évaluations"""
        if getattr(self, 'swagger_fake_view', False):
            return Rating.objects.none()
        user = self.request.user
        
        # Admin voit tout
        if user.is_staff or (hasattr(user, 'role') and user.role == 'ADMIN'):
            return Rating.objects.all().select_related('rater', 'rated', 'ride', 'delivery')
        
        # Utilisateur voit ses évaluations données et reçues
        return Rating.objects.filter(
            Q(rater=user) | Q(rated=user)
        ).select_related('rater', 'rated', 'ride', 'delivery')
    
    @extend_schema(
        tags=['Notifications - Ratings'],
        summary='Create a rating',
        description='Create a rating for another user after a ride or delivery.',
        request=RatingCreateSerializer,
        responses={201: RatingSerializer}
    )
    def create(self, request, *args, **kwargs):
        """Créer une évaluation"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Déterminer le type d'évaluation
        rated_user = serializer.validated_data['rated']
        
        rating = serializer.save(rater=request.user, rating_type=rating_type)
        
        # Notifier l'utilisateur évalué
        Notification.objects.create(
            user=rated_user,
            type='SYSTEM',
            title='Nouvelle évaluation',
            message=f'Vous avez reçu une évaluation de {rating.score}/5'
        )
        
        return Response(
            RatingSerializer(rating).data,
            status=status.HTTP_201_CREATED
        )
    
    @extend_schema(
        tags=['Notifications - Ratings'],
        summary='Get my received ratings',
        description='Get all ratings received by the current user.',
        responses={200: RatingSerializer(many=True)}
    )
    @action(detail=False, methods=['get'])
    def my_ratings(self, request):
        """Obtenir mes évaluations reçues"""
        ratings = Rating.objects.filter(rated=request.user).select_related('rater', 'ride', 'delivery')
        
        serializer = self.get_serializer(ratings, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        tags=['Notifications - Ratings'],
        summary='Rating statistics',
        description='Get rating statistics (average, total, distribution) for a user. Defaults to current user if no user_id provided.',
        parameters=[OpenApiParameter('user_id', description='ID of the user to get stats for (optional)', required=False, type=int)],
        responses={200: RatingStatsSerializer}
    )
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques d'évaluation de l'utilisateur"""
        user_id = request.query_params.get('user_id', request.user.id)
        
        from users.models import User
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        ratings = Rating.objects.filter(rated=user)
        
        stats = {
            'average_rating': ratings.aggregate(Avg('score'))['score__avg'] or 0,
            'total_ratings': ratings.count(),
            'five_star': ratings.filter(score=5).count(),
            'four_star': ratings.filter(score=4).count(),
            'three_star': ratings.filter(score=3).count(),
            'two_star': ratings.filter(score=2).count(),
            'one_star': ratings.filter(score=1).count(),
            'recent_ratings': ratings.order_by('-created_at')[:5]
        }
        
        serializer = RatingStatsSerializer(stats)
        return Response(serializer.data)
