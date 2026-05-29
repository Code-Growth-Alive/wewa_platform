from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Owner
from .serializers import OwnerSearchSerializer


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
