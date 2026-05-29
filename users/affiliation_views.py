from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Owner, OwnerDriverRelation
from .serializers import OwnerDriverRelationSerializer, OwnerSearchSerializer
from notifications.tasks import send_notification_async


class OwnerSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can search owners for affiliation'},
                status=status.HTTP_403_FORBIDDEN
            )

        phone = request.query_params.get('phone')
        if not phone:
            return Response(
                {'error': 'phone query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        owners = Owner.objects.select_related('user').filter(user__phone=phone)
        if not owners.exists():
            return Response(
                {'error': 'No owner found for this phone number'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = OwnerSearchSerializer(owners, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AffiliationCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can request an affiliation'},
                status=status.HTTP_403_FORBIDDEN
            )

        owner_id = request.data.get('owner_id')
        if not owner_id:
            return Response(
                {'error': 'owner_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            driver = request.user.driver_profile
        except Exception:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            owner = Owner.objects.select_related('user').get(id=owner_id)
        except Owner.DoesNotExist:
            return Response(
                {'error': 'Owner not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        relation, created = OwnerDriverRelation.objects.get_or_create(
            owner=owner,
            driver=driver,
            defaults={'accepted': False}
        )
        if not created:
            message = 'Affiliation request already pending'
            if relation.accepted:
                message = 'Driver is already affiliated with this owner'
            return Response({'error': message}, status=status.HTTP_409_CONFLICT)

        try:
            send_notification_async.delay(
                owner.user.id,
                'DRIVER_ASSIGNED',
                'Nouvelle demande affiliation',
                f'{driver.user.username} souhaite rejoindre votre flotte.'
            )
        except Exception:
            pass

        serializer = OwnerDriverRelationSerializer(relation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
