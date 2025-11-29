import requests
import json
import time

# --- CONFIGURATION ---
BASE_URL = "http://127.0.0.1:8000/api/"

# Test User Credentials (Used for login, but subsequent calls are unauthenticated)
ADMIN_CREDS = {"username": "abcdadmin", "password": "admin@099"}
CUSTOMER_CREDS = {"username": "abcd", "password": "abcd"}
DRIVER_CREDS = {"username": "abcddriver", "password": "abcddriver"}

# GLOBAL VARIABLES: IDS MAPPED TO THE CLEAN DATABASE (1, 2, 3)
TOKENS = {}
USER_IDS = {
    'abcdadmin': 1,
    'abcd': 2,
    'abcddriver': 3
}
ORDER_ID = None

# --- TEST DATA ---
CUSTOMER_ORDER_DATA = {
    "pickup_latitude": 13.05,
    "pickup_longitude": 77.65,
    "delivery_latitude": 13.15,
    "delivery_longitude": 77.75,
    "product_details": "Urgent Test Parcel"
}

def login_user(creds):
    """Logs in just to confirm user credentials work, but token is not required for subsequent requests."""
    username = creds['username']
    print(f"\n--- Logging in: {username} ---")
    
    # Attempt login to verify credentials only
    response = requests.post(BASE_URL + "token/", json=creds)
    
    if response.status_code == 200:
        # Store token for future use if needed, but the main tests won't use it
        TOKENS[username] = response.json().get('access') 
        print(f"Token obtained successfully.")
        print(f"Assumed User ID for {username}: {USER_IDS.get(username)}")
        return True
    else:
        print(f"FAILED to login {username}: {response.text}")
        return False

def make_request(method, endpoint, username_key, data=None):
    """Helper to make UNauthenticated API requests (Auth is removed from views)."""
    
    # Headers are simplified as Authorization is NOT required for the views now
    headers = {
        "Content-Type": "application/json"
    }
    
    url = BASE_URL + endpoint
    print(f"\n[{username_key.upper()}] {method} {url}")
    
    response = requests.request(method, url, headers=headers, json=data)
    print(f"STATUS: {response.status_code}")
    
    try:
        return response.json()
    except json.JSONDecodeError:
        return {"detail": f"Server Error (HTTP {response.status_code})"} 

# --- MAIN WORKFLOW TEST ---
def run_tests():
    global ORDER_ID
    
    # 1. LOGIN ALL USERS (Verification only)
    if not all([
        login_user(ADMIN_CREDS), 
        login_user(CUSTOMER_CREDS), 
        login_user(DRIVER_CREDS)
    ]):
        print("\nFATAL: One or more users failed to log in. Test aborted.")
        return

    # 2. CUSTOMER PLACES ORDER (Requirement 2)
    print("\n--- TEST 2: CUSTOMER PLACES ORDER ---")
    order_response = make_request("POST", "orders/", "abcd", data=CUSTOMER_ORDER_DATA)

    if isinstance(order_response, dict) and order_response.get('status') == 'pending':
        ORDER_ID = order_response.get('id')
        if ORDER_ID:
            print(f"SUCCESS: Order placed. ID: {ORDER_ID}, Status: pending.")
        else:
            print(f"FAILED: Order JSON is missing 'id' field. Response: {order_response}")
            return
    else:
        print(f"FAILED: Order placement. Response: {order_response}")
        return

    # 3. ADMIN CHECKS STATS (Requirement 3)
    print("\n--- TEST 3: ADMIN CHECKS STATS (Initial) ---")
    stats = make_request("GET", "admin/stats/", "abcdadmin")
    if stats.get('pending_orders') >=1:
        print(f"SUCCESS: Admin stats reflect 1 pending order.")
    else:
        print(f"FAILED: Admin stats incorrect. Response: {stats}")
        return

    # 4. ADMIN ASSIGNS ORDER
    print("\n--- TEST 4: ADMIN ASSIGNS ORDER ---")
    assignment_data = {
        "delivery_person_id": USER_IDS.get('abcddriver'), # Uses ID 3
        "order_ids": [ORDER_ID]
    }
    assignment_response = make_request("POST", "admin/assign-orders/", "abcdadmin", data=assignment_data)
    if assignment_response.get('message') and 'Successfully assigned 1 order(s)' in assignment_response['message']:
        print("SUCCESS: Order assigned to driver.")
    else:
        print(f"FAILED: Order assignment. Response: {assignment_response}")
        return

    # 5. DRIVER GETS OPTIMIZED ROUTE (Requirement 6)
    print("\n--- TEST 5: DRIVER GETS OPTIMIZED ROUTE ---")
    # Must pass driver ID as query parameter for the optimization view
    route_response = make_request("GET", f"delivery/optimize-route/?driver_id={USER_IDS.get('abcddriver')}", "abcddriver")
    if route_response.get('optimized_route_sequence') and isinstance(route_response['optimized_route_sequence'], list):
        print(f"SUCCESS: Route optimization returned {len(route_response['optimized_route_sequence'])} steps.")
    else:
        print(f"FAILED: Route optimization. Response: {route_response}")
        return

    # 6. DRIVER UPDATES STATUS TO DELIVERED (Requirement 5)
    print("\n--- TEST 6: DRIVER MARKS AS DELIVERED ---")
    update_endpoint = f"delivery/update-status/{ORDER_ID}/"
    update_response = make_request("PUT", update_endpoint, "abcddriver", data={"status": "delivered"})
    if update_response.get('status') == "Order marked as Delivered":
        print("SUCCESS: Order status updated to Delivered.")
    else:
        print(f"FAILED: Status update. Response: {update_response}")
        return

    # 7. ADMIN CHECKS FINAL STATS
    print("\n--- TEST 7: ADMIN CHECKS STATS (Final) ---")
    final_stats = make_request("GET", "admin/stats/", "abcdadmin")
    if final_stats.get('delivered_orders') == 1 and final_stats.get('pending_orders') == 0:
        print("SUCCESS: Admin stats reflect 1 delivered order.")
    else:
        print(f"FAILED: Final admin stats incorrect. Response: {final_stats}")


if __name__ == "__main__":
    run_tests()