from rest_framework import serializers
from .models import CustomUser, Order 

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'password', 'email', 'role')

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password'],
            role=validated_data.get('role', 'customer')
        )
        return user

class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for customers to place a new order. Includes 'id' for confirmation.
    """
    class Meta:
        model = Order
        fields = (
            'id', 
            'pickup_latitude', 
            'pickup_longitude', 
            'delivery_latitude', 
            'delivery_longitude', 
            'product_details',
            'status', 
        )
        read_only_fields = ('status',) 

class DeliveryOrderSerializer(serializers.ModelSerializer):
    """
    Serializer for the Delivery Person's view of assigned orders.
    """
    customer_username = serializers.CharField(source='customer.username', read_only=True)

    class Meta:
        model = Order
        fields = (
            'id', 
            'customer_username', 
            'product_details',
            'status',
            'pickup_latitude', 
            'pickup_longitude', 
            'delivery_latitude', 
            'delivery_longitude', 
        )
        read_only_fields = fields 

class OrderAssignmentSerializer(serializers.Serializer):
    """
    Serializer for the data required by the Admin Assignment View.
    """
    delivery_person_id = serializers.IntegerField()
    order_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
    )
from rest_framework import serializers
from .models import CustomUser, Order 

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'password', 'email', 'role')

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password'],
            role=validated_data.get('role', 'customer')
        )
        return user

class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for customers to place a new order. Includes 'id'.
    """
    class Meta:
        model = Order
        fields = (
            'id', 
            'pickup_latitude', 
            'pickup_longitude', 
            'delivery_latitude', 
            'delivery_longitude', 
            'product_details',
            'status', 
        )
        read_only_fields = ('status',) 

class DeliveryOrderSerializer(serializers.ModelSerializer):
    """
    Serializer for the Delivery Person's view of assigned orders.
    """
    customer_username = serializers.CharField(source='customer.username', read_only=True)

    class Meta:
        model = Order
        fields = (
            'id', 
            'customer_username', 
            'product_details',
            'status',
            'pickup_latitude', 
            'pickup_longitude', 
            'delivery_latitude', 
            'delivery_longitude', 
        )
        read_only_fields = fields 

class OrderAssignmentSerializer(serializers.Serializer):
    """
    Serializer for the data required by the Admin Assignment View.
    """
    delivery_person_id = serializers.IntegerField()
    order_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
    )