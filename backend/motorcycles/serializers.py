from rest_framework import serializers
from .models import Motorcycle, Maintenance
from users.models import Driver


class MotorcycleSerializer(serializers.ModelSerializer):
    # Éviter la référence circulaire - utiliser des champs simples
    owner_email = serializers.EmailField(source='owner.user.email', read_only=True)
    owner_company = serializers.CharField(source='owner.company_name', read_only=True, allow_null=True)
    
    driver_email = serializers.EmailField(source='assigned_driver.user.email', read_only=True, allow_null=True)
    driver_phone = serializers.CharField(source='assigned_driver.user.phone', read_only=True, allow_null=True)
    driver_rating = serializers.DecimalField(source='assigned_driver.rating', read_only=True, max_digits=3, decimal_places=2, allow_null=True)
    
    class Meta:
        model = Motorcycle
        fields = [
            'id', 'owner', 'owner_email', 'owner_company',
            'assigned_driver', 'driver_email', 'driver_phone', 'driver_rating',
            'plate_number', 'brand', 'color', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']

    def validate_plate_number(self, value):
        """Valider l'unicité du numéro de plaque"""
        plate_upper = value.upper()
        
        # Vérifier si la plaque existe déjà
        existing = Motorcycle.objects.filter(plate_number=plate_upper)
        
        # Si on est en update, exclure l'instance actuelle
        if self.instance:
            existing = existing.exclude(id=self.instance.id)
        
        if existing.exists():
            raise serializers.ValidationError("Ce numéro de plaque existe déjà")
        
        return plate_upper


class MotorcycleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Motorcycle
        fields = ['plate_number', 'brand', 'color']

    def validate_plate_number(self, value):
        """Valider l'unicité du numéro de plaque"""
        plate_upper = value.upper()
        
        if Motorcycle.objects.filter(plate_number=plate_upper).exists():
            raise serializers.ValidationError("Ce numéro de plaque existe déjà")
        
        return plate_upper


class MotorcycleAssignDriverSerializer(serializers.Serializer):
    driver_id = serializers.IntegerField()

    def validate_driver_id(self, value):
        try:
            driver = Driver.objects.get(id=value)
            
            # Vérifier si le chauffeur a déjà une moto
            if hasattr(driver, 'motorcycle') and driver.motorcycle:
                raise serializers.ValidationError("Ce chauffeur est déjà assigné à une moto")
            
            return value
        except Driver.DoesNotExist:
            raise serializers.ValidationError(f"Chauffeur avec l'ID {value} introuvable. Vérifiez que l'ID existe.")


class DriverBasicSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    
    class Meta:
        model = Driver
        fields = ['id', 'email', 'phone', 'rating', 'is_available', 'total_rides']


class MaintenanceSerializer(serializers.ModelSerializer):
    motorcycle_plate = serializers.CharField(source='motorcycle.plate_number', read_only=True)
    
    class Meta:
        model = Maintenance
        fields = [
            'id', 'motorcycle', 'motorcycle_plate', 'type', 'status',
            'description', 'cost', 'scheduled_date', 'completed_date',
            'mechanic_name', 'garage_name', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FleetStatsSerializer(serializers.Serializer):
    total_motorcycles = serializers.IntegerField()
    active_motorcycles = serializers.IntegerField()
    assigned_motorcycles = serializers.IntegerField()
    available_motorcycles = serializers.IntegerField()
    maintenance_pending = serializers.IntegerField()