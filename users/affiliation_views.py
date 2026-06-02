from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import Driver, Owner, OwnerDriverRelation
from .serializers import DriverProfileSerializer, OwnerDriverRelationSerializer, OwnerSearchSerializer
from motorcycles.models import Motorcycle
from notifications.tasks import send_notification_async

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiExample

class OwnerSearchView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Affiliation"],
        summary="Search owner by phone number",
        parameters=[
            OpenApiParameter(
                name="phone",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=True,
                description="Owner phone number (with or without leading '+').",
            )
        ],
        responses={200: OwnerSearchSerializer(many=True)},
    )
    def get(self, request):
        phone = request.query_params.get("phone")

        if not phone:
            return Response(
                {"detail": "The 'phone' query parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Normalize phone number
        phone = phone.strip()
        if not phone.startswith("+"):
            phone = f"+{phone}"

        owner = get_object_or_404(
            Owner.objects.select_related("user"),
            user__phone=phone
        )

        if not owner:
            return Response(
                {"detail": f"No owner found with phone number {phone}."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = OwnerSearchSerializer(owner)

        return Response(serializer.data, status=status.HTTP_200_OK)

class AffiliationCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Affiliation"],
        summary="Create an affiliation request",
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "owner_id": {"type": "integer"}
                },
                "required": ["owner_id"],
            }
        },
        responses={
            201: OwnerDriverRelationSerializer,
        },
        examples=[
            OpenApiExample(
                "Request Example",
                value={"owner_id": 1},
                request_only=True,
            )
        ],
    )
    def post(self, request):
        if request.user.role != "DRIVER":
            return Response(
                {"detail": "Only drivers can request an affiliation."},
                status=status.HTTP_403_FORBIDDEN,
            )

        owner_id = request.data.get("owner_id")
        if not owner_id:
            return Response(
                {"detail": "owner_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        driver = getattr(request.user, "driver_profile", None)
        if driver is None:
            return Response(
                {"detail": "Driver profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        owner = Owner.objects.select_related("user").filter(
            pk=owner_id
        ).first()

        if owner is None:
            return Response(
                {"detail": "Owner not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        with transaction.atomic():
            relation, created = OwnerDriverRelation.objects.get_or_create(
                owner=owner,
                driver=driver,
                defaults={"accepted": False},
            )

        if not created:
            return Response(
                {
                    "detail": (
                        "Driver is already affiliated with this owner."
                        if relation.accepted
                        else "Affiliation request already pending."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )

        try:
            send_notification_async.delay(
                owner.user.id,
                "DRIVER_ASSIGNED",
                "Nouvelle demande d'affiliation",
                f"{driver.user.username} souhaite rejoindre votre flotte.",
            )
        except Exception:
            # Optional: log the exception
            pass

        serializer = OwnerDriverRelationSerializer(relation)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )

class AffiliationRespondView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OwnerDriverRelationSerializer

    @extend_schema(
        tags=['Affiliation'],
        summary='Respond to affiliation request',
        responses={200: OwnerDriverRelationSerializer}
    )
    def patch(self, request, affiliation_id):
        if request.user.role != 'OWNER':
            return Response(
                {'error': 'Only the concerned owner can respond to an affiliation'},
                status=status.HTTP_403_FORBIDDEN
            )

        if 'accepted' not in request.data:
            return Response(
                {'error': 'accepted is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        accepted = request.data.get('accepted')
        if not isinstance(accepted, bool):
            return Response(
                {'error': 'accepted must be a boolean'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            owner = request.user.owner_profile
            relation = OwnerDriverRelation.objects.select_related(
                'owner__user',
                'driver__user',
                'moto_assigned'
            ).get(id=affiliation_id, owner=owner)
        except OwnerDriverRelation.DoesNotExist:
            return Response(
                {'error': 'Affiliation not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception:
            return Response(
                {'error': 'Owner profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        relation.accepted = accepted
        if not accepted:
            relation.moto_assigned = None
        relation.save()

        title = 'Affiliation acceptee' if accepted else 'Affiliation refusee'
        message = (
            f'{owner.user.username} a accepte votre demande affiliation.'
            if accepted
            else f'{owner.user.username} a refuse votre demande affiliation.'
        )
        try:
            send_notification_async.delay(relation.driver.user.id, 'DRIVER_ASSIGNED', title, message)
        except Exception:
            pass

        serializer = OwnerDriverRelationSerializer(relation)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AffiliationAssignMotoView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OwnerDriverRelationSerializer

    @extend_schema(
        tags=['Affiliation'],
        summary='Assign motorcycle to affiliation',
        responses={200: OwnerDriverRelationSerializer}
    )
    def patch(self, request, affiliation_id):
        if request.user.role != 'OWNER':
            return Response(
                {'error': 'Only the concerned owner can assign motorcycles'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            owner = request.user.owner_profile
            relation = OwnerDriverRelation.objects.select_related(
                'owner__user',
                'driver__user',
                'moto_assigned'
            ).get(id=affiliation_id, owner=owner)
        except OwnerDriverRelation.DoesNotExist:
            return Response(
                {'error': 'Affiliation not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception:
            return Response(
                {'error': 'Owner profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        if not relation.accepted:
            return Response(
                {'error': 'Affiliation must be accepted before assigning a motorcycle'},
                status=status.HTTP_409_CONFLICT
            )

        moto_id = request.data.get('moto_id', request.data.get('moto_assigned'))
        motorcycle = None
        if moto_id not in (None, ''):
            try:
                motorcycle = Motorcycle.objects.get(id=moto_id, owner=owner, is_active=True)
            except Motorcycle.DoesNotExist:
                return Response(
                    {'error': 'Motorcycle not found for this owner'},
                    status=status.HTTP_404_NOT_FOUND
                )

            if motorcycle.assigned_driver and motorcycle.assigned_driver_id != relation.driver_id:
                return Response(
                    {'error': 'Motorcycle is already assigned to another driver'},
                    status=status.HTTP_409_CONFLICT
                )

        with transaction.atomic():
            previous_motorcycle = relation.moto_assigned
            if previous_motorcycle and previous_motorcycle.id != getattr(motorcycle, 'id', None):
                previous_motorcycle.assigned_driver = None
                previous_motorcycle.save(update_fields=['assigned_driver', 'updated_at'])

            relation.moto_assigned = motorcycle
            relation.save(update_fields=['moto_assigned', 'updated_at'])

            if motorcycle:
                motorcycle.assign_driver(relation.driver)
            elif previous_motorcycle:
                relation.driver.plate_number = None
                relation.driver.save(update_fields=['plate_number'])

        notification_type = 'MOTORCYCLE_ASSIGNED' if motorcycle else 'MOTORCYCLE_UNASSIGNED'
        title = 'Moto assignee' if motorcycle else 'Moto retiree'
        message = (
            f'Une moto vous a ete assignee par {owner.user.username}.'
            if motorcycle
            else f'{owner.user.username} a retire la moto assignee.'
        )
        try:
            send_notification_async.delay(relation.driver.user.id, notification_type, title, message)
        except Exception:
            pass

        serializer = OwnerDriverRelationSerializer(relation)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AffiliationDeleteView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OwnerDriverRelationSerializer

    @extend_schema(
        tags=['Affiliation'],
        summary='Delete affiliation',
        responses={200: OpenApiResponse(description='Affiliation ended')}
    )
    def delete(self, request, affiliation_id):
        relation = OwnerDriverRelation.objects.select_related(
            'owner__user',
            'driver__user',
            'moto_assigned'
        ).filter(id=affiliation_id).first()
        if not relation:
            return Response(
                {'error': 'Affiliation not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        is_owner = request.user.role == 'OWNER' and relation.owner.user_id == request.user.id
        is_driver = request.user.role == 'DRIVER' and relation.driver.user_id == request.user.id
        if not (is_owner or is_driver):
            return Response(
                {'error': 'Only the related owner or driver can end this affiliation'},
                status=status.HTTP_403_FORBIDDEN
            )

        owner_user_id = relation.owner.user_id
        driver_user_id = relation.driver.user_id
        owner_name = relation.owner.user.username
        driver_name = relation.driver.user.username

        with transaction.atomic():
            motorcycle = relation.moto_assigned
            if motorcycle and motorcycle.assigned_driver_id == relation.driver_id:
                motorcycle.assigned_driver = None
                motorcycle.save(update_fields=['assigned_driver', 'updated_at'])
                relation.driver.plate_number = None
                relation.driver.save(update_fields=['plate_number'])

            relation.moto_assigned = None
            relation.save(update_fields=['moto_assigned', 'updated_at'])
            relation.delete()

        try:
            send_notification_async.delay(
                owner_user_id,
                'DRIVER_UNASSIGNED',
                'Affiliation terminee',
                f"L'affiliation avec {driver_name} est terminee."
            )
            send_notification_async.delay(
                driver_user_id,
                'DRIVER_UNASSIGNED',
                'Affiliation terminee',
                f"L'affiliation avec {owner_name} est terminee."
            )
        except Exception:
            pass

        return Response({'detail': 'Affiliation ended'}, status=status.HTTP_200_OK)


class OwnerAffiliationListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Affiliation'],
        summary='List affiliations for current owner',
        description='Returns all affiliation requests for the authenticated owner. '
                    'Filter by ?accepted=true or ?accepted=false.',
        parameters=[
            OpenApiParameter(
                name='accepted',
                type=OpenApiTypes.BOOL,
                location=OpenApiParameter.QUERY,
                required=False,
                description='Filter by accepted status (true/false)',
            )
        ],
        responses={200: OwnerDriverRelationSerializer(many=True)}
    )
    def get(self, request):
        if request.user.role != 'OWNER':
            return Response(
                {'detail': 'Only owners can view their affiliations.'},
                status=status.HTTP_403_FORBIDDEN
            )

        owner = getattr(request.user, 'owner_profile', None)
        if owner is None:
            return Response(
                {'detail': 'Owner profile not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        queryset = OwnerDriverRelation.objects.filter(owner=owner).select_related(
            'owner__user', 'driver__user', 'moto_assigned'
        )

        accepted = request.query_params.get('accepted')
        if accepted is not None:
            if accepted.lower() in ('true', '1'):
                queryset = queryset.filter(accepted=True)
            elif accepted.lower() in ('false', '0'):
                queryset = queryset.filter(accepted=False)
            else:
                return Response(
                    {'detail': 'accepted must be true or false.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        serializer = OwnerDriverRelationSerializer(queryset, many=True)
        return Response(serializer.data)


class DriverProfilePatchView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DriverProfileSerializer

    @extend_schema(
        tags=['Affiliation'],
        summary='Patch driver profile fields',
        responses={200: DriverProfileSerializer}
    )
    def patch(self, request, driver_id):
        if request.user.role not in ('DRIVER', 'ADMIN'):
            return Response(
                {'error': 'Only the driver or an admin can update this profile'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            driver = Driver.objects.select_related('user').get(id=driver_id)
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        if request.user.role == 'DRIVER' and driver.user_id != request.user.id:
            return Response(
                {'error': 'Drivers can only update their own profile'},
                status=status.HTTP_403_FORBIDDEN
            )

        field_aliases = {
            'plate_number': 'plate_number',
            'driver_license': 'driver_license',
            'license_number': 'driver_license',
            'national_id': 'national_id',
            'card_id_number': 'national_id',
        }
        changed_fields = []
        for payload_field, model_field in field_aliases.items():
            if payload_field in request.data:
                setattr(driver, model_field, request.data.get(payload_field) or None)
                if model_field not in changed_fields:
                    changed_fields.append(model_field)

        if not changed_fields:
            return Response(
                {'error': 'At least one profile field is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            driver.save(update_fields=changed_fields)
        except Exception:
            return Response(
                {'error': 'Driver profile values must be unique'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = DriverProfileSerializer(driver)
        return Response(serializer.data, status=status.HTTP_200_OK)
