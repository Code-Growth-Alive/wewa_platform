from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse

from notifications.tasks import calculate_distance
from users.models import Driver


class NearbyDriversView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = None

    @extend_schema(
        tags=['Nearby'],
        summary='Find nearby drivers',
        parameters=[
            OpenApiParameter(name='latitude', type=float, location=OpenApiParameter.QUERY, required=True, description='Latitude'),
            OpenApiParameter(name='longitude', type=float, location=OpenApiParameter.QUERY, required=True, description='Longitude'),
            OpenApiParameter(name='radius', type=float, location=OpenApiParameter.QUERY, required=False, description='Radius in meters (default: 500)')
        ],
        responses={200: OpenApiResponse(description='List of nearby drivers')}
    )
    def get(self, request):
        latitude = request.query_params.get('latitude')
        longitude = request.query_params.get('longitude')
        radius = request.query_params.get('radius', 500)

        if latitude is None or longitude is None:
            return Response(
                {'error': 'latitude and longitude are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            latitude = float(latitude)
            longitude = float(longitude)
            radius_meters = float(radius)
        except (TypeError, ValueError):
            return Response(
                {'error': 'latitude, longitude, and radius must be valid numbers'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if radius_meters <= 0:
            return Response(
                {'error': 'radius must be greater than 0'},
                status=status.HTTP_400_BAD_REQUEST
            )

        radius_km = radius_meters / 1000
        drivers = Driver.objects.filter(
            is_available=True,
            user__is_active=True,
            current_latitude__isnull=False,
            current_longitude__isnull=False
        ).select_related('user')

        results = []
        for driver in drivers:
            distance_km = calculate_distance(
                latitude,
                longitude,
                driver.current_latitude,
                driver.current_longitude
            )
            if distance_km <= radius_km:
                results.append({
                    'id': driver.id,
                    'name': driver.user.username,
                    'phone': driver.user.phone,
                    'rating': str(driver.rating),
                    'latitude': str(driver.current_latitude),
                    'longitude': str(driver.current_longitude),
                    'distance_meters': round(distance_km * 1000, 2),
                })

        results.sort(key=lambda item: item['distance_meters'])
        return Response({
            'radius_meters': radius_meters,
            'count': len(results),
            'results': results
        })
