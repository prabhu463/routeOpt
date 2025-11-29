from django.urls import path
from .views import (
    UserRegistrationView, 
    OrderCreateListView, 
    AdminStatisticsView,
    DeliveryOrderListView,
    DeliveryStatusUpdateView,
    OrderAssignmentView,
    RouteOptimizationView,
)

urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='register'),
    
    # Customer Order URLs
    path('orders/', OrderCreateListView.as_view(), name='order-list-create'),

    # Admin Dashboard URLs
    path('admin/stats/', AdminStatisticsView.as_view(), name='admin-stats'),
    path('admin/assign-orders/', OrderAssignmentView.as_view(), name='admin-assign-orders'),
    
    # Delivery Person URLs
    path('delivery/my-orders/', DeliveryOrderListView.as_view(), name='delivery-order-list'),
    path('delivery/update-status/<int:id>/', DeliveryStatusUpdateView.as_view(), name='delivery-update-status'),
    
    # Route Optimization URL
    path('delivery/optimize-route/', RouteOptimizationView.as_view(), name='delivery-optimize-route'), 
]