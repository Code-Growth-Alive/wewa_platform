from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import Notification, Message, SOS, Rating
from users.serializers import UserSerializer


class NotificationSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    ride_id = serializers.IntegerField(source='ride.id', read_only=True, allow_null=True)
    delivery_id = serializers.IntegerField(source='delivery.id', read_only=True, allow_null=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'user_email', 'type', 'title', 'message',
            'is_read', 'sent_at', 'read_at', 'ride_id', 'delivery_id', 'created_at'
        ]
        read_only_fields = ['id', 'sent_at', 'read_at', 'created_at']


class MessageSerializer(serializers.ModelSerializer):
    sender_email = serializers.EmailField(source='sender.email', read_only=True)
    sender_name = serializers.SerializerMethodField()
    recipient_email = serializers.EmailField(source='recipient.email', read_only=True)
    recipient_name = serializers.SerializerMethodField()
    ride_id = serializers.IntegerField(source='ride.id', read_only=True, allow_null=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'sender_email', 'sender_name',
            'recipient', 'recipient_email', 'recipient_name',
            'content', 'is_read', 'sent_at', 'read_at', 'ride_id'
        ]
        read_only_fields = ['id', 'sender', 'sent_at', 'read_at']
    
    @extend_schema_field(serializers.CharField())
    def get_sender_name(self, obj):
        return obj.sender.email
    
    @extend_schema_field(serializers.CharField())
    def get_recipient_name(self, obj):
        return obj.recipient.email


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['recipient', 'content', 'ride']
    
    def validate_recipient(self, value):
        """Valider que le destinataire existe et n'est pas l'expéditeur"""
        request = self.context.get('request')
        if request and value == request.user:
            raise serializers.ValidationError("Vous ne pouvez pas vous envoyer un message à vous-même")
        return value


class ConversationSerializer(serializers.Serializer):
    """Serializer pour les conversations (liste de messages entre deux utilisateurs)"""
    other_user = UserSerializer()
    last_message = MessageSerializer()
    unread_count = serializers.IntegerField()


class SOSSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.SerializerMethodField()
    location_address = serializers.CharField(source='location.address', read_only=True)
    responder_name = serializers.SerializerMethodField()
    ride_id = serializers.IntegerField(source='ride.id', read_only=True, allow_null=True)
    delivery_id = serializers.IntegerField(source='delivery.id', read_only=True, allow_null=True)
    
    class Meta:
        model = SOS
        fields = [
            'id', 'user', 'user_email', 'user_name', 'location', 'location_address',
            'status', 'description', 'triggered_at', 'resolved_at',
            'ride_id', 'delivery_id', 'responder', 'responder_name',
            'resolution_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'triggered_at', 'resolved_at', 'created_at', 'updated_at']
    
    @extend_schema_field(serializers.CharField())
    def get_user_name(self, obj):
        return obj.user.email
    
    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_responder_name(self, obj):
        if obj.responder:
            return obj.responder.user.email
        return None


class SOSCreateSerializer(serializers.ModelSerializer):
    latitude = serializers.FloatField(write_only=True)
    longitude = serializers.FloatField(write_only=True)
    address = serializers.CharField(write_only=True, required=False, allow_blank=True)
    
    class Meta:
        model = SOS
        fields = ['latitude', 'longitude', 'address', 'description', 'ride', 'delivery']
    
    def create(self, validated_data):
        from core.models import Location
        
        # Extraire les données de localisation
        latitude = validated_data.pop('latitude')
        longitude = validated_data.pop('longitude')
        address = validated_data.pop('address', '')
        
        # Créer la location
        location = Location.objects.create(
            latitude=latitude,
            longitude=longitude,
            address=address
        )
        
        # Créer l'alerte SOS
        sos = SOS.objects.create(
            location=location,
            **validated_data
        )
        
        # Déclencher l'alerte
        sos.trigger_alert()
        
        return sos


class SOSResolveSerializer(serializers.Serializer):
    notes = serializers.CharField(required=False, allow_blank=True)


class RatingSerializer(serializers.ModelSerializer):
    rater_email = serializers.EmailField(source='rater.email', read_only=True)
    rater_name = serializers.SerializerMethodField()
    rated_email = serializers.EmailField(source='rated.email', read_only=True)
    rated_name = serializers.SerializerMethodField()
    ride_id = serializers.IntegerField(source='ride.id', read_only=True, allow_null=True)
    delivery_id = serializers.IntegerField(source='delivery.id', read_only=True, allow_null=True)
    
    class Meta:
        model = Rating
        fields = [
            'id', 'rater', 'rater_email', 'rater_name',
            'rated', 'rated_email', 'rated_name',
            'rating_type', 'score', 'comment',
            'punctuality', 'courtesy', 'safety', 'vehicle_condition',
            'ride_id', 'delivery_id', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'rater', 'rating_type', 'created_at', 'updated_at']
    
    @extend_schema_field(serializers.CharField())
    def get_rater_name(self, obj):
        return obj.rater.email
    
    @extend_schema_field(serializers.CharField())
    def get_rated_name(self, obj):
        return obj.rated.email


class RatingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = [
            'rated', 'score', 'comment',
            'punctuality', 'courtesy', 'safety', 'vehicle_condition',
            'ride', 'delivery'
        ]
    
    def validate(self, data):
        """Valider qu'il y a une course ou livraison"""
        if not data.get('ride') and not data.get('delivery'):
            raise serializers.ValidationError("Une course ou livraison doit être associée")
        
        # Valider le score
        if not 1 <= data.get('score', 0) <= 5:
            raise serializers.ValidationError({'score': 'Le score doit être entre 1 et 5'})
        
        return data


class RatingStatsSerializer(serializers.Serializer):
    """Statistiques d'évaluation"""
    average_rating = serializers.FloatField()
    total_ratings = serializers.IntegerField()
    five_star = serializers.IntegerField()
    four_star = serializers.IntegerField()
    three_star = serializers.IntegerField()
    two_star = serializers.IntegerField()
    one_star = serializers.IntegerField()
    recent_ratings = RatingSerializer(many=True)
