import React, { useState } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css'; 

// CRITICAL: Fix for default Leaflet icon paths in React 
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

const LocationMarker = ({ setLocation, locationType, position }) => {
  const map = useMapEvents({
    click(e) {
      setLocation(locationType, e.latlng);
    },
  });

  return position === null ? null : (
    <Marker position={position} />
  );
};

const MapInput = ({ onLocationChange, defaultLocation }) => {
  const initialCenter = defaultLocation || [12.9716, 77.5946];
  const [center, setCenter] = useState(initialCenter);
  const [pickup, setPickup] = useState(null);
  const [delivery, setDelivery] = useState(null);
  const [activeTool, setActiveTool] = useState('pickup');

  const handleLocationUpdate = (type, latlng) => {
    const newLocation = [latlng.lat, latlng.lng];
    
    if (type === 'pickup') {
      setPickup(newLocation);
      onLocationChange('pickup', newLocation);
      setActiveTool('delivery'); 
    } else {
      setDelivery(newLocation);
      onLocationChange('delivery', newLocation);
    }
    setCenter(newLocation); 
  };

  return (
    <div style={{border: '1px solid #ddd', padding: '15px', marginBottom: '20px', borderRadius: '8px'}}>
      <h3>1. Select Pickup & Delivery Points (Click on Map)</h3>
      <div className="map-tools" style={{marginBottom: '10px'}}>
        <button 
          onClick={() => setActiveTool('pickup')} 
          className={activeTool === 'pickup' ? 'active' : ''}
        >
          {pickup ? `Pickup Set: ${pickup[0].toFixed(4)}` : 'Select Pickup'}
        </button>
        <button 
          onClick={() => setActiveTool('delivery')} 
          className={activeTool === 'delivery' ? 'active' : ''}
        >
          {delivery ? `Delivery Set: ${delivery[0].toFixed(4)}` : 'Select Delivery'}
        </button>
      </div>
      
      <MapContainer 
        center={center} 
        zoom={13} 
        scrollWheelZoom={true}
        style={{ height: '400px', width: '100%', border: '1px solid #ccc', borderRadius: '4px' }}
      >
        <TileLayer
          attribution='&copy; <a href="http://osm.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {pickup && <Marker position={pickup} />} 
        {delivery && <Marker position={delivery} />} 
        
        <LocationMarker 
          setLocation={handleLocationUpdate} 
          locationType={activeTool} 
          position={activeTool === 'pickup' ? pickup : delivery} 
        />
      </MapContainer>
    </div>
  );
};

export default MapInput;