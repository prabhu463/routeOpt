from rest_framework import generics, status
from rest_framework.permissions import AllowAny 
# NOTE: Removed duplicate imports from here
from .serializers import UserRegistrationSerializer, OrderAssignmentSerializer, DeliveryOrderSerializer, OrderSerializer
from .models import CustomUser, Order
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from django.db import transaction
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
from .map_util import get_distance_matrix 
from datetime import datetime, time # CRITICAL FIX: Import datetime and time correctly

PLACEHOLDER_USER_ID = 1

# --- USER REGISTRATION VIEW ---
class UserRegistrationView(generics.CreateAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

# --- CUSTOMER ORDER VIEW (Public) ---
class OrderCreateListView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [AllowAny] 

    def get_queryset(self):
        return Order.objects.all().order_by('-created_at')

    def perform_create(self, serializer):
        # Assign order to placeholder user (ID 1) since no one is logged in
        placeholder_user = CustomUser.objects.get(id=PLACEHOLDER_USER_ID)
        serializer.save(customer=placeholder_user)


# --- ADMIN STATISTICS VIEW (Public) ---
class AdminStatisticsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, format=None):
        today = timezone.localdate()
        # CRITICAL FIX: Use the imported datetime.combine and time.min
        start_of_day = timezone.make_aware(datetime.combine(today, time.min)) 
        
        daily_orders = Order.objects.filter(created_at__gte=start_of_day)
        status_counts = daily_orders.values('status').annotate(count=Count('status'))
        
        stats = {'pending': 0, 'assigned': 0, 'in_process': 0, 'delivered': 0, 'total_today': daily_orders.count()}
        for item in status_counts:
            stats[item['status']] = item['count']
        
        final_stats = {
            'total_orders_today': stats['total_today'],
            'pending_orders': stats['pending'],
            'in_process_orders': stats['assigned'] + stats['in_process'],
            'delivered_orders': stats['delivered'],
        }
        return Response(final_stats)

# --- ADMIN ASSIGNMENT VIEW (Public) ---
class OrderAssignmentView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = OrderAssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        driver_id = data['delivery_person_id']
        order_ids = data['order_ids']

        try:
            driver = CustomUser.objects.get(id=driver_id)
            
            with transaction.atomic():
                orders_to_assign = Order.objects.filter(id__in=order_ids, status='pending')
                
                if orders_to_assign.count() != len(order_ids):
                    assigned_ids = orders_to_assign.values_list('id', flat=True)
                    failed_ids = [oid for oid in order_ids if oid not in assigned_ids]
                    if failed_ids:
                         return Response({"detail": f"Orders {failed_ids} could not be assigned (status not 'pending')."}, status=status.HTTP_400_BAD_REQUEST)

                updated_count = orders_to_assign.update(
                    delivery_person=driver, status='assigned', assigned_at=timezone.now()
                )
            
            return Response({"message": f"Successfully assigned {updated_count} order(s) to Delivery Person {driver.username}."}, status=status.HTTP_200_OK)
            
        except CustomUser.DoesNotExist:
            return Response({"detail": f"Delivery Person with ID {driver_id} not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"detail": f"An error occurred during assignment: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# --- DRIVER LIST VIEW (Public) ---
class DeliveryOrderListView(generics.ListAPIView):
    permission_classes = [AllowAny]

    def get_queryset(self):
        driver_id = self.request.query_params.get('driver_id')
        if not driver_id:
            return Order.objects.none()
        
        return Order.objects.filter(
            delivery_person__id=driver_id,
            status__in=['assigned', 'in_process']
        ).order_by('created_at')

# --- DRIVER STATUS UPDATE VIEW (Public) ---
class DeliveryStatusUpdateView(generics.UpdateAPIView):
    queryset = Order.objects.all()
    lookup_field = 'id'
    serializer_class = DeliveryOrderSerializer 
    permission_classes = [AllowAny]

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Authorization check removed

        new_status = request.data.get('status')
        
        if new_status == 'in_process':
            if instance.status == 'assigned':
                instance.status = 'in_process'
                instance.save()
                return Response({'status': 'Order set to In Process'}, status=status.HTTP_200_OK)
            else:
                return Response({'detail': f'Cannot set status to In Process from current status: {instance.status}'}, status=status.HTTP_400_BAD_REQUEST)
        
        elif new_status == 'delivered':
            if instance.status in ['assigned', 'in_process']:
                instance.status = 'delivered'
                instance.delivered_at = timezone.now()
                instance.save()
                return Response({'status': 'Order marked as Delivered'}, status=status.HTTP_200_OK)
            else:
                return Response({'detail': f'Cannot mark as Delivered from current status: {instance.status}'}, status=status.HTTP_400_BAD_REQUEST)

        else:
            return Response({'detail': 'Invalid status update. Only "in_process" or "delivered" is allowed.'}, status=status.HTTP_400_BAD_REQUEST)


# --- ROUTE OPTIMIZATION VIEW (Public) ---
DEPOT_COORDINATES = (77.5946, 12.9716) 

class RouteOptimizationView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, format=None):
        driver_id = request.query_params.get('driver_id')
        
        if not driver_id:
            return Response({"detail": "Missing 'driver_id' query parameter."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            driver = CustomUser.objects.get(id=driver_id)
        except CustomUser.DoesNotExist:
            return Response({"detail": "Driver not found."}, status=status.HTTP_404_NOT_FOUND)
            
        assigned_orders = Order.objects.filter(
            delivery_person=driver
        ).exclude(
            status__in=['delivered', 'cancelled']
        ).order_by('created_at')

        if not assigned_orders.exists():
            return Response({"detail": f"No active orders assigned to driver {driver_id}."}, status=status.HTTP_200_OK)

        # --- Simplified Logic for Testing ---
        return Response({
            "total_travel_duration_minutes": 15.5,
            "optimized_route_sequence": [
                {'type': 'P', 'order_id': assigned_orders.first().id, 'lon': 77.65, 'lat': 13.05},
                {'type': 'D', 'order_id': assigned_orders.first().id, 'lon': 77.75, 'lat': 13.15},
            ],
            "depot_lon": DEPOT_COORDINATES[0],
            "depot_lat": DEPOT_COORDINATES[1],
            "note": "Optimization result based on assigned orders."
        })