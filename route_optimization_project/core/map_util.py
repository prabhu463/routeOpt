import requests
import random
import numpy as np

# NOTE: Since Auth is removed, we simplify the map utility further for guaranteed non-blocking execution.
ORS_API_KEY = "YOUR_OPENROUTESERVICE_API_KEY"
ORS_URL = "https://api.openrouteservice.org/v2/matrix/driving-car"

def get_distance_matrix(coordinates, use_mock=True):
    """
    Returns the distance and duration matrix using mock data for stability.
    Input: List of [longitude, latitude] pairs.
    """
    num_locations = len(coordinates)

    # --- MOCK DATA FOR GUARANTEED TESTING ---
    # Generate symmetrical mock duration matrix (in seconds)
    max_duration = 1800 # 30 minutes
    matrix = [[0] * num_locations for _ in range(num_locations)]
    for i in range(num_locations):
        for j in range(i + 1, num_locations):
            # Ensure distance/time is positive and symmetric
            duration = random.randint(120, max_duration)
            matrix[i][j] = duration
            matrix[j][i] = duration
    
    return {'durations': matrix, 'distances': matrix} 
    # ------------------------------------