from django.contrib.auth.models import AbstractUser
from django.db import models

# Define User Role Choices
USER_ROLES = (
    ('customer', 'Customer'),
    ('delivery', 'Delivery Person'),
    ('admin', 'Admin'),
)

class CustomUser(AbstractUser):
    role = models.CharField(
        max_length=10,
        choices=USER_ROLES,
        default='customer',
        help_text='Defines the user role within the system.'
    )
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_delivery_person(self):
        return self.role == 'delivery'

    @property
    def is_customer(self):
        return self.role == 'customer'


ORDER_STATUSES = (
    ('pending', 'Pending'),
    ('assigned', 'Assigned'),
    ('in_process', 'In Process'),
    ('delivered', 'Delivered'),
    ('cancelled', 'Cancelled'),
)

class Order(models.Model):
    customer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='orders_placed')
    
    delivery_person = models.ForeignKey(
        CustomUser, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='orders_delivery',
        limit_choices_to={'role': 'delivery'}
    )

    # Location Data
    pickup_latitude = models.DecimalField(max_digits=10, decimal_places=8)
    pickup_longitude = models.DecimalField(max_digits=10, decimal_places=8)
    delivery_latitude = models.DecimalField(max_digits=10, decimal_places=8)
    delivery_longitude = models.DecimalField(max_digits=10, decimal_places=8)
    
    # Status and Product Details
    product_details = models.TextField(help_text="Description of the product to be delivered")
    status = models.CharField(max_length=20, choices=ORDER_STATUSES, default='pending')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    assigned_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Order #{self.id} - Status: {self.get_status_display()}"
    
    class Meta:
        ordering = ['created_at']