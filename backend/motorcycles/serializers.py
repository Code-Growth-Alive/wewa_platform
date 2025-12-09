from rest_framework import serializers
from .models import Motorcycle
from users.serializers import DriverSerializer, OwnerSerializer


class MotorcycleSerializer(serializers.ModelSerializer):
    owner_details = OwnerSerializer(source='owner', read_only=True)
    driver_details = DriverSerializer(source='assigned_driver', read_only=True)
    
    class Meta:
        model = Motorcycle
        fields = [
            'id', 'owner', 'owner_details', 'assigned_driver', 'driver_details',
            'plate_number', 'brand', 'color', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_plate_number(self, value):
        """Valider l'unicité du numéro de plaque"""
        if Motorcycle.objects.filter(plate_number=value).exists():
            if not self.instance or self.instance.plate_number != value:
                raise serializers.ValidationError("Ce numéro de plaque existe déjà")
        return value.upper()


class MotorcycleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Motorcycle
        fields = ['plate_number', 'brand', 'color']

    def create(self, validated_data):
        # Owner sera ajouté dans la vue
        return Motorcycle.objects.create(**validated_data)


class MotorcycleAssignDriverSerializer(serializers.Serializer):
    driver_id = serializers.IntegerField()

    def validate_driver_id(self, value):
        from users.models import Driver
        try:
            driver = Driver.objects.get(id=value)
            if hasattr(driver, 'motorcycle') and driver.motorcycle:
                raise serializers.ValidationError("Ce chauffeur est déjà assigné à une moto")
            return value
        except Driver.DoesNotExist:
            raise serializers.ValidationError("Chauffeur introuvable")
