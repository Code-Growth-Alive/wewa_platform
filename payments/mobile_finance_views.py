"""
Mobile Finance API Views for WEWA Platform
Driver earnings and platform revenue tracking
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample, OpenApiParameter
from django.utils import timezone
from django.db.models import Sum, Count, Q
from datetime import timedelta, date
from decimal import Decimal

from payments.models import Revenue, Payment
from payments.serializers import RevenueSerializer
from rides.models import Ride, Delivery
from users.models import Driver, Owner
import logging

logger = logging.getLogger(__name__)


class MobileRoleRevenueSummaryView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RevenueSerializer

    @extend_schema(
        tags=['Mobile Finance'],
        summary='Get revenue summary by role',
        parameters=[
            OpenApiParameter(name='period', type=str, location=OpenApiParameter.QUERY, required=False, description='Period: daily or monthly (default: daily)'),
            OpenApiParameter(name='date', type=str, location=OpenApiParameter.QUERY, required=False, description='Date for daily period: YYYY-MM-DD'),
            OpenApiParameter(name='year', type=int, location=OpenApiParameter.QUERY, required=False, description='Year for monthly period'),
            OpenApiParameter(name='month', type=int, location=OpenApiParameter.QUERY, required=False, description='Month for monthly period (1-12)')
        ],
        responses={200: OpenApiResponse(description='Revenue summary retrieved')}
    )
    def get(self, request):
        period = request.query_params.get('period', 'daily')
        if period not in ['daily', 'monthly']:
            return Response(
                {'error': 'period must be daily or monthly'},
                status=status.HTTP_400_BAD_REQUEST
            )

        today = timezone.now().date()
        if period == 'daily':
            date_str = request.query_params.get('date')
            if date_str:
                try:
                    target_date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
                except ValueError:
                    return Response({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=status.HTTP_400_BAD_REQUEST)
            else:
                target_date = today
            revenues = Revenue.objects.filter(period=target_date)
            period_payload = {'period': 'daily', 'date': str(target_date)}
        else:
            try:
                year = int(request.query_params.get('year', today.year))
                month = int(request.query_params.get('month', today.month))
                if month < 1 or month > 12:
                    raise ValueError
            except (TypeError, ValueError):
                return Response({'error': 'Invalid year or month'}, status=status.HTTP_400_BAD_REQUEST)
            revenues = Revenue.objects.filter(period__year=year, period__month=month)
            period_payload = {'period': 'monthly', 'year': year, 'month': month}

        user = request.user
        role = user.role
        amount_field = 'amount'

        if role == 'DRIVER':
            try:
                driver = user.driver_profile
            except Driver.DoesNotExist:
                return Response({'error': 'Driver profile not found'}, status=status.HTTP_404_NOT_FOUND)
            revenues = revenues.filter(driver=driver)
            amount_field = 'driver_amount'
        elif role == 'OWNER':
            try:
                owner = user.owner_profile
            except Owner.DoesNotExist:
                return Response({'error': 'Owner profile not found'}, status=status.HTTP_404_NOT_FOUND)
            revenues = revenues.filter(owner=owner)
            amount_field = 'owner_amount'
        elif role != 'ADMIN' and not user.is_staff:
            return Response(
                {'error': 'Only drivers, owners, and admins can view revenues'},
                status=status.HTTP_403_FORBIDDEN
            )

        totals = revenues.aggregate(
            total_amount=Sum(amount_field),
            driver_amount=Sum('driver_amount'),
            owner_amount=Sum('owner_amount'),
            platform_amount=Sum('platform_amount'),
            count=Count('id'),
        )

        recent = revenues.select_related('driver__user', 'owner__user', 'ride', 'delivery').order_by('-created_at')[:20]
        return Response({
            **period_payload,
            'role': role,
            'total': str(totals['total_amount'] or Decimal('0')),
            'count': totals['count'] or 0,
            'breakdown': {
                'driver_amount': str(totals['driver_amount'] or Decimal('0')),
                'owner_amount': str(totals['owner_amount'] or Decimal('0')),
                'platform_amount': str(totals['platform_amount'] or Decimal('0')),
            },
            'results': [{
                'id': revenue.id,
                'type': revenue.type,
                'period': str(revenue.period),
                'amount': str(getattr(revenue, amount_field)),
                'driver_id': revenue.driver_id,
                'owner_id': revenue.owner_id,
                'ride_id': revenue.ride_id,
                'delivery_id': revenue.delivery_id,
                'created_at': revenue.created_at,
            } for revenue in recent]
        })


class MobileDriverDailyEarningsView(APIView):
    """Get driver's daily earnings"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Finance'],
        summary='Get driver daily earnings',
        description='Get driver\'s earnings for today. Driver only.',
        parameters=[
            {
                'name': 'date',
                'in': 'query',
                'description': 'Date in YYYY-MM-DD format (optional, defaults to today)',
                'required': False,
                'schema': {'type': 'string', 'format': 'date'}
            }
        ],
        responses={
            200: OpenApiResponse(
                description='Daily earnings retrieved',
                response={
                    'type': 'object',
                    'properties': {
                        'date': {'type': 'string'},
                        'total_earnings': {'type': 'string'},
                        'total_rides': {'type': 'integer'},
                        'total_deliveries': {'type': 'integer'},
                        'completed_rides': {'type': 'integer'},
                        'revenue_breakdown': {
                            'type': 'object',
                            'properties': {
                                'driver_amount': {'type': 'string'},
                                'owner_amount': {'type': 'string'},
                                'platform_amount': {'type': 'string'}
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description='Only drivers can view earnings'),
            404: OpenApiResponse(description='Driver profile not found')
        }
    )
    def get(self, request):
        user = request.user
        
        # Only drivers can view their earnings
        if user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can view earnings'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = user.driver_profile
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get date from query params or use today
        date_str = request.query_params.get('date')
        if date_str:
            try:
                target_date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response(
                    {'error': 'Invalid date format. Use YYYY-MM-DD'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            target_date = timezone.now().date()
        
        # Calculate daily revenue
        revenues = Revenue.objects.filter(
            driver=driver,
            period=target_date
        )
        
        total_driver_amount = revenues.aggregate(total=Sum('driver_amount'))['total'] or Decimal('0')
        total_owner_amount = revenues.aggregate(total=Sum('owner_amount'))['total'] or Decimal('0')
        total_platform_amount = revenues.aggregate(total=Sum('platform_amount'))['total'] or Decimal('0')
        
        # Count rides and deliveries
        completed_rides = Ride.objects.filter(
            driver=driver,
            status='COMPLETED',
            end_time__date=target_date
        ).count()
        
        completed_deliveries = Delivery.objects.filter(
            driver=driver,
            status='DELIVERED',
            delivery_time__date=target_date
        ).count()
        
        return Response({
            'date': str(target_date),
            'total_earnings': str(total_driver_amount),
            'total_rides': completed_rides,
            'total_deliveries': completed_deliveries,
            'total_trips': completed_rides + completed_deliveries,
            'revenue_breakdown': {
                'driver_amount': str(total_driver_amount),
                'owner_amount': str(total_owner_amount),
                'platform_amount': str(total_platform_amount),
                'total_revenue': str(total_driver_amount + total_owner_amount + total_platform_amount)
            }
        })


class MobileDriverWeeklyEarningsView(APIView):
    """Get driver's weekly earnings"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Finance'],
        summary='Get driver weekly earnings',
        description='Get driver\'s earnings for the current week (last 7 days). Driver only.',
        responses={
            200: OpenApiResponse(
                description='Weekly earnings retrieved',
                response={
                    'type': 'object',
                    'properties': {
                        'week_start': {'type': 'string'},
                        'week_end': {'type': 'string'},
                        'total_earnings': {'type': 'string'},
                        'total_trips': {'type': 'integer'},
                        'completed_rides': {'type': 'integer'},
                        'completed_deliveries': {'type': 'integer'},
                        'daily_breakdown': {'type': 'array'}
                    }
                }
            ),
            403: OpenApiResponse(description='Only drivers can view earnings'),
            404: OpenApiResponse(description='Driver profile not found')
        }
    )
    def get(self, request):
        user = request.user
        
        # Only drivers can view their earnings
        if user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can view earnings'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = user.driver_profile
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calculate for last 7 days
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=6)  # 7 days including today
        
        # Get weekly revenue
        revenues = Revenue.objects.filter(
            driver=driver,
            period__gte=start_date,
            period__lte=end_date
        )
        
        total_driver_amount = revenues.aggregate(total=Sum('driver_amount'))['total'] or Decimal('0')
        
        # Count rides and deliveries
        completed_rides = Ride.objects.filter(
            driver=driver,
            status='COMPLETED',
            end_time__date__gte=start_date,
            end_time__date__lte=end_date
        ).count()
        
        completed_deliveries = Delivery.objects.filter(
            driver=driver,
            status='DELIVERED',
            delivery_time__date__gte=start_date,
            delivery_time__date__lte=end_date
        ).count()
        
        # Daily breakdown
        daily_breakdown = []
        current_date = start_date
        while current_date <= end_date:
            day_revenues = revenues.filter(period=current_date)
            day_amount = day_revenues.aggregate(total=Sum('driver_amount'))['total'] or Decimal('0')
            
            day_rides = Ride.objects.filter(
                driver=driver,
                status='COMPLETED',
                end_time__date=current_date
            ).count()
            
            daily_breakdown.append({
                'date': str(current_date),
                'earnings': str(day_amount),
                'trips': day_rides
            })
            
            current_date += timedelta(days=1)
        
        return Response({
            'week_start': str(start_date),
            'week_end': str(end_date),
            'total_earnings': str(total_driver_amount),
            'total_rides': completed_rides,
            'total_deliveries': completed_deliveries,
            'total_trips': completed_rides + completed_deliveries,
            'daily_breakdown': daily_breakdown
        })


class MobileDriverMonthlyEarningsView(APIView):
    """Get driver's monthly earnings"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Finance'],
        summary='Get driver monthly earnings',
        description='Get driver\'s earnings for current month. Driver only.',
        parameters=[
            {
                'name': 'year',
                'in': 'query',
                'description': 'Year (optional, defaults to current year)',
                'required': False,
                'schema': {'type': 'integer'}
            },
            {
                'name': 'month',
                'in': 'query',
                'description': 'Month (1-12, optional, defaults to current month)',
                'required': False,
                'schema': {'type': 'integer'}
            }
        ],
        responses={
            200: OpenApiResponse(
                description='Monthly earnings retrieved',
                response={
                    'type': 'object',
                    'properties': {
                        'year': {'type': 'integer'},
                        'month': {'type': 'integer'},
                        'month_name': {'type': 'string'},
                        'total_earnings': {'type': 'string'},
                        'total_trips': {'type': 'integer'},
                        'completed_rides': {'type': 'integer'},
                        'completed_deliveries': {'type': 'integer'},
                        'average_daily_earnings': {'type': 'string'}
                    }
                }
            ),
            403: OpenApiResponse(description='Only drivers can view earnings'),
            404: OpenApiResponse(description='Driver profile not found')
        }
    )
    def get(self, request):
        user = request.user
        
        # Only drivers can view their earnings
        if user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can view earnings'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = user.driver_profile
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get year and month from query params or use current
        year = request.query_params.get('year')
        month = request.query_params.get('month')
        
        if year:
            year = int(year)
        else:
            year = timezone.now().year
        
        if month:
            month = int(month)
            if month < 1 or month > 12:
                return Response(
                    {'error': 'Month must be between 1 and 12'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            month = timezone.now().month
        
        # Get monthly revenue
        revenues = Revenue.objects.filter(
            driver=driver,
            period__year=year,
            period__month=month
        )
        
        total_driver_amount = revenues.aggregate(total=Sum('driver_amount'))['total'] or Decimal('0')
        
        # Count rides and deliveries
        completed_rides = Ride.objects.filter(
            driver=driver,
            status='COMPLETED',
            end_time__year=year,
            end_time__month=month
        ).count()
        
        completed_deliveries = Delivery.objects.filter(
            driver=driver,
            status='DELIVERED',
            delivery_time__year=year,
            delivery_time__month=month
        ).count()
        
        # Calculate average daily earnings
        import calendar
        days_in_month = calendar.monthrange(year, month)[1]
        avg_daily = total_driver_amount / Decimal(str(days_in_month)) if total_driver_amount > 0 else Decimal('0')
        
        # Get month name
        month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                       'July', 'August', 'September', 'October', 'November', 'December']
        
        return Response({
            'year': year,
            'month': month,
            'month_name': month_names[month],
            'total_earnings': str(total_driver_amount),
            'total_rides': completed_rides,
            'total_deliveries': completed_deliveries,
            'total_trips': completed_rides + completed_deliveries,
            'average_daily_earnings': str(avg_daily.quantize(Decimal('0.01')))
        })


class MobilePlatformTotalRevenueView(APIView):
    """Get platform's total revenue"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Finance'],
        summary='Get platform total revenue',
        description='Get platform\'s total cumulative revenue. Admin only.',
        responses={
            200: OpenApiResponse(
                description='Total revenue retrieved',
                response={
                    'type': 'object',
                    'properties': {
                        'total_platform_revenue': {'type': 'string'},
                        'total_payments_processed': {'type': 'integer'},
                        'total_completed_rides': {'type': 'integer'},
                        'total_completed_deliveries': {'type': 'integer'},
                        'total_drivers': {'type': 'integer'},
                        'total_customers': {'type': 'integer'}
                    }
                }
            ),
            403: OpenApiResponse(description='Admin access required')
        }
    )
    def get(self, request):
        user = request.user
        
        # Only admins can view platform revenue
        if user.role != 'ADMIN':
            return Response(
                {'error': 'Admin access required to view platform revenue'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Calculate total platform revenue
        total_platform_amount = Revenue.objects.aggregate(
            total=Sum('platform_amount')
        )['total'] or Decimal('0')
        
        # Count completed payments
        total_payments = Payment.objects.filter(status='COMPLETED').count()
        
        # Count completed rides and deliveries
        total_rides = Ride.objects.filter(status='COMPLETED').count()
        total_deliveries = Delivery.objects.filter(status='DELIVERED').count()
        
        # Count active drivers and customers
        from users.models import Customer
        total_drivers = Driver.objects.filter(user__is_active=True).count()
        total_customers = Customer.objects.filter(user__is_active=True).count()
        
        return Response({
            'total_platform_revenue': str(total_platform_amount),
            'total_payments_processed': total_payments,
            'total_completed_rides': total_rides,
            'total_completed_deliveries': total_deliveries,
            'total_trips': total_rides + total_deliveries,
            'total_drivers': total_drivers,
            'total_customers': total_customers
        })


class MobilePlatformDailyRevenueView(APIView):
    """Get platform's daily revenue"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Finance'],
        summary='Get platform daily revenue',
        description='Get platform\'s revenue for a specific day. Admin only.',
        parameters=[
            {
                'name': 'date',
                'in': 'query',
                'description': 'Date in YYYY-MM-DD format (optional, defaults to today)',
                'required': False,
                'schema': {'type': 'string', 'format': 'date'}
            }
        ],
        responses={
            200: OpenApiResponse(
                description='Daily revenue retrieved',
                response={
                    'type': 'object',
                    'properties': {
                        'date': {'type': 'string'},
                        'platform_revenue': {'type': 'string'},
                        'total_revenue': {'type': 'string'},
                        'completed_rides': {'type': 'integer'},
                        'completed_deliveries': {'type': 'integer'},
                        'revenue_breakdown': {
                            'type': 'object',
                            'properties': {
                                'driver_total': {'type': 'string'},
                                'owner_total': {'type': 'string'},
                                'platform_total': {'type': 'string'}
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description='Admin access required')
        }
    )
    def get(self, request):
        user = request.user
        
        # Only admins can view platform revenue
        if user.role != 'ADMIN':
            return Response(
                {'error': 'Admin access required to view platform revenue'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get date from query params or use today
        date_str = request.query_params.get('date')
        if date_str:
            try:
                target_date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response(
                    {'error': 'Invalid date format. Use YYYY-MM-DD'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            target_date = timezone.now().date()
        
        # Get daily revenues
        revenues = Revenue.objects.filter(period=target_date)
        
        platform_amount = revenues.aggregate(total=Sum('platform_amount'))['total'] or Decimal('0')
        driver_amount = revenues.aggregate(total=Sum('driver_amount'))['total'] or Decimal('0')
        owner_amount = revenues.aggregate(total=Sum('owner_amount'))['total'] or Decimal('0')
        total_amount = platform_amount + driver_amount + owner_amount
        
        # Count daily rides and deliveries
        completed_rides = Ride.objects.filter(
            status='COMPLETED',
            end_time__date=target_date
        ).count()
        
        completed_deliveries = Delivery.objects.filter(
            status='DELIVERED',
            delivery_time__date=target_date
        ).count()
        
        return Response({
            'date': str(target_date),
            'platform_revenue': str(platform_amount),
            'total_revenue': str(total_amount),
            'completed_rides': completed_rides,
            'completed_deliveries': completed_deliveries,
            'total_trips': completed_rides + completed_deliveries,
            'revenue_breakdown': {
                'driver_total': str(driver_amount),
                'owner_total': str(owner_amount),
                'platform_total': str(platform_amount)
            }
        })
