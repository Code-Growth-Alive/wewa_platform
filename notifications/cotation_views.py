from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiResponse

from rides.models import Delivery, Ride
from .models import Rating
from .serializers import RatingSerializer


class CotationCreateView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RatingSerializer

    @extend_schema(
        tags=['Cotation'],
        summary='Create cotation/rating',
        request=RatingSerializer,
        responses={201: RatingSerializer}
    )
    def post(self, request):
        if request.user.role != 'CUSTOMER':
            return Response({'error': 'Only customers can rate drivers'}, status=status.HTTP_403_FORBIDDEN)

        score = request.data.get('score')
        ride_id = request.data.get('ride_id')
        delivery_id = request.data.get('delivery_id')
        if bool(ride_id) == bool(delivery_id):
            return Response({'error': 'Provide exactly one of ride_id or delivery_id'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            score = int(score)
        except (TypeError, ValueError):
            return Response({'error': 'score must be an integer from 1 to 5'}, status=status.HTTP_400_BAD_REQUEST)
        if score < 1 or score > 5:
            return Response({'error': 'score must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)

        ride = None
        delivery = None
        if ride_id:
            try:
                ride = Ride.objects.select_related('customer__user', 'driver__user', 'payment').get(
                    id=ride_id,
                    customer__user=request.user
                )
            except Ride.DoesNotExist:
                return Response({'error': 'Ride not found'}, status=status.HTTP_404_NOT_FOUND)
            driver = ride.driver
            payment = getattr(ride, 'payment', None)
            completed = ride.status == 'COMPLETED'
        else:
            try:
                delivery = Delivery.objects.select_related('customer__user', 'driver__user', 'payment').get(
                    id=delivery_id,
                    customer__user=request.user
                )
            except Delivery.DoesNotExist:
                return Response({'error': 'Delivery not found'}, status=status.HTTP_404_NOT_FOUND)
            driver = delivery.driver
            payment = getattr(delivery, 'payment', None)
            completed = delivery.status == 'DELIVERED'

        if not driver:
            return Response({'error': 'No driver assigned'}, status=status.HTTP_409_CONFLICT)
        if not completed or not payment or payment.status != 'COMPLETED':
            return Response({'error': 'Rating is available only after completion and payment'}, status=status.HTTP_409_CONFLICT)
        if Rating.objects.filter(rater=request.user, ride=ride, delivery=delivery).exists():
            return Response({'error': 'Rating already submitted'}, status=status.HTTP_409_CONFLICT)

        rating = Rating.objects.create(
            rater=request.user,
            rated=driver.user,
            rating_type='CUSTOMER_TO_DRIVER',
            score=score,
            comment=request.data.get('comment'),
            ride=ride,
            delivery=delivery
        )

        return Response({
            'id': rating.id,
            'score': rating.score,
            'comment': rating.comment,
            'driver_id': driver.id,
            'driver_rating': str(driver.rating),
            'ride_id': ride.id if ride else None,
            'delivery_id': delivery.id if delivery else None,
        }, status=status.HTTP_201_CREATED)
