import React, { useContext, useState } from 'react';
import AuthContext from '../context/AuthContext';
import MapInput from '../components/MapInput';
import axios from 'axios';
import { useNavigate } from 'react-router-dom'; // <-- CRITICAL IMPORT

const BASE_URL = 'http://127.0.0.1:8000/api/';

const CustomerDashboard = () => {
    const { user, logoutUser, getAuthHeader } = useContext(AuthContext);
    const navigate = useNavigate(); // <-- Initialize navigation

    const [locations, setLocations] = useState({ pickup: null, delivery: null });
    const [productDetails, setProductDetails] = useState('');
    const [message, setMessage] = useState('');

    const defaultCenter = [12.9716, 77.5946]; 

    // Logout handler that redirects
    const handleLogout = () => {
        logoutUser();
        navigate('/'); // Redirect to login page
    };

    if (!user || user.role !== 'customer') {
        // Simple client-side redirection to prevent errors if role is wrong
    }

    const handleLocationChange = (type, newLocation) => {
        setLocations(prev => ({ ...prev, [type]: newLocation }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setMessage('');

        if (!locations.pickup || !locations.delivery || !productDetails) {
            setMessage('Error: Please select both locations and enter product details.');
            return;
        }

        const orderData = {
            pickup_latitude: locations.pickup[0].toFixed(8),
            pickup_longitude: locations.pickup[1].toFixed(8),
            delivery_latitude: locations.delivery[0].toFixed(8),
            delivery_longitude: locations.delivery[1].toFixed(8),
            product_details: productDetails,
        };
        
        try {
            // AUTH REMOVED: No headers needed
            const response = await axios.post(
                `${BASE_URL}orders/`,
                orderData
            );
            
            if (response.status === 201) {
                setMessage(`Success! Order #${response.data.id} placed. Status: ${response.data.status}`);
                setProductDetails('');
                setLocations({ pickup: null, delivery: null });
            }
        } catch (error) {
            console.error("Order Submission Failed:", error.response || error);
            setMessage(`Failed to submit order: ${error.response?.data?.detail || 'Server error.'}`);
        }
    };

    return (
        <div className="dashboard-container">
            <header style={{borderBottom: '2px solid #f0f0f0', paddingBottom: '15px', marginBottom: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                <h1>Customer Dashboard</h1>
                <div>
                    <span style={{marginRight: '15px', fontWeight: 'bold'}}>User: {user?.username || 'Guest'}</span>
                    <button onClick={handleLogout} style={{background: '#dc3545', color: 'white'}}>Logout</button>
                </div>
            </header>

            <section className="order-placement" style={{marginTop: '20px'}}>
                <h2>📦 Place New Delivery Order</h2>
                
                <MapInput 
                    onLocationChange={handleLocationChange} 
                    defaultLocation={defaultCenter} 
                />

                <form onSubmit={handleSubmit} className="order-form">
                    <h3>2. Order Details</h3>
                    <label>
                        Product Details:
                        <textarea
                            value={productDetails}
                            onChange={(e) => setProductDetails(e.target.value)}
                            required
                        />
                    </label>
                    <div className="location-summary" style={{padding: '10px', backgroundColor: '#e9ecef', borderRadius: '4px'}}>
                        <p>Pickup: <b>{locations.pickup ? `${locations.pickup[0].toFixed(4)}, ${locations.pickup[1].toFixed(4)}` : 'N/A'}</b></p>
                        <p>Delivery: <b>{locations.delivery ? `${locations.delivery[0].toFixed(4)}, ${locations.delivery[1].toFixed(4)}` : 'N/A'}</b></p>
                    </div>
                    
                    <button type="submit" style={{background: '#28a745', color: 'white', marginTop: '10px'}}>Submit Order</button>
                </form>

                {message && <p className={`status-message ${message.includes('Success') ? 'success' : 'error'}`}>{message}</p>}
            </section>
        </div>
    );
};

export default CustomerDashboard;