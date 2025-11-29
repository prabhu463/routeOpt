import React, { useContext, useEffect, useState } from 'react';
import AuthContext from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { MapContainer, TileLayer, Marker, Popup, Polyline } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

const BASE_URL = 'http://127.0.0.1:8000/api/';

const DriverDashboard = () => {
    const { user, logoutUser } = useContext(AuthContext);
    const navigate = useNavigate();
    const [routeData, setRouteData] = useState(null);
    const [addresses, setAddresses] = useState({});
    const [message, setMessage] = useState('Loading assignments...');

    const handleLogout = () => {
        logoutUser();
        navigate('/');
    };

    useEffect(() => {
        const fetchRoute = async () => {
            if (!user || !user.id) return;
            try {
                const response = await axios.get(`${BASE_URL}delivery/optimize-route/?driver_id=${user.id}`);
                if (response.status === 200) {
                    setRouteData(response.data);
                    setMessage('');
                }
            } catch (error) {
                setMessage(error.response?.data?.detail || "No active assignments found.");
            }
        };
        fetchRoute();
    }, [user]);

    useEffect(() => {
        const fetchAddress = async (lat, lon, key) => {
            try {
                const res = await axios.get(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}`);
                setAddresses(prev => ({ ...prev, [key]: res.data.display_name.split(',')[0] })); 
            } catch (e) {
                setAddresses(prev => ({ ...prev, [key]: `${lat}, ${lon}` }));
            }
        };

        if (routeData) {
            fetchAddress(routeData.depot_lat, routeData.depot_lon, 'depot');
            routeData.optimized_route_sequence.forEach((stop, index) => {
                fetchAddress(stop.lat, stop.lon, index);
            });
        }
    }, [routeData]);

    const getPolyline = () => {
        if (!routeData) return [];
        const points = [[routeData.depot_lat, routeData.depot_lon]];
        routeData.optimized_route_sequence.forEach(stop => points.push([stop.lat, stop.lon]));
        points.push([routeData.depot_lat, routeData.depot_lon]); 
        return points;
    };

    return (
        <div className="dashboard-container" style={{maxWidth: '1400px'}}>
            <header>
                <div>
                    <h1>Driver Console</h1>
                    <p style={{color: '#6b7280'}}>Driver: {user?.username} (ID: {user?.id})</p>
                </div>
                <button onClick={handleLogout} className="logout-btn">Logout</button>
            </header>

            {message && <div className="status-message error">{message}</div>}

            {routeData && (
                <div className="map-layout">
                    {/* MAP */}
                    <div className="map-container-box">
                         <MapContainer center={[routeData.depot_lat, routeData.depot_lon]} zoom={13} style={{ height: '100%', width: '100%' }}>
                            <TileLayer
                                attribution='&copy; OpenStreetMap'
                                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                            />
                            <Marker position={[routeData.depot_lat, routeData.depot_lon]}>
                                <Popup>🏭 Depot</Popup>
                            </Marker>
                            {routeData.optimized_route_sequence.map((stop, index) => (
                                <Marker key={index} position={[stop.lat, stop.lon]}>
                                    <Popup>Stop {index + 1}</Popup>
                                </Marker>
                            ))}
                            <Polyline positions={getPolyline()} color="#2563eb" weight={5} opacity={0.7} />
                        </MapContainer>
                    </div>

                    {/* LIST */}
                    <div className="route-sidebar">
                        <div style={{padding: '15px', background: '#e0f2fe', borderRadius: '8px', marginBottom: '10px'}}>
                            <h3 style={{margin: 0, color: '#0284c7'}}>Trip Time: {routeData.total_travel_duration_minutes} mins</h3>
                        </div>

                        <div className="route-item start">
                            <strong>🏭 START: DEPOT</strong>
                            <div style={{fontSize: '0.85rem', color: '#666'}}>{addresses['depot'] || 'Loading...'}</div>
                        </div>

                        {routeData.optimized_route_sequence.map((stop, index) => (
                            <div key={index} className={`route-item ${stop.type === 'P' ? 'pickup' : 'delivery'}`}>
                                <div style={{fontWeight: 'bold', marginBottom: '4px', color: stop.type === 'P' ? '#b45309' : '#1d4ed8'}}>
                                    {stop.type === 'P' ? '📦 PICKUP' : '🏠 DELIVERY'} (Stop {index + 1})
                                </div>
                                <div style={{fontSize: '0.9rem', color: '#333'}}>
                                    {addresses[index] || 'Loading...'}
                                </div>
                                <div style={{fontSize: '0.8rem', color: '#9ca3af', marginTop: '4px'}}>Order #{stop.order_id}</div>
                            </div>
                        ))}
                         <div className="route-item start">
                            <strong>🏁 END: RETURN TO DEPOT</strong>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default DriverDashboard;