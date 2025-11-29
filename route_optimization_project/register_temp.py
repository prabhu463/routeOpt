import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/"

def register_user(username, password, email, role):
    data = {"username": username, "password": password, "email": email, "role": role}
    response = requests.post(BASE_URL + "register/", json=data)
    print(f"User: {username} | Status: {response.status_code}")
    if response.status_code == 201:
        # User ID is returned upon successful registration
        return response.json().get('id')
    return None

# Register Customer
cust_id = register_user("cust1", "p", "cust1@example.com", "customer")

# Register Driver
driver_id = register_user("driver1", "p", "driver1@example.com", "delivery")

print(f"\n--- Registered IDs ---")
print(f"Customer ID: {cust_id}")
print(f"Driver ID: {driver_id}")