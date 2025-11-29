import React, { useContext, useState, useEffect } from 'react';
import AuthContext from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const BASE_URL = 'http://127.0.0.1:8000/api/';

const AdminDashboard = () => {
    const { user, logoutUser } = useContext(AuthContext);
    const navigate = useNavigate();
    const [stats, setStats] = useState(null);
    const [message, setMessage] = useState('');

    const handleLogout = () => {
        logoutUser();
        navigate('/');
    };

    useEffect(() => {
        const fetchStats = async () => {
            try {
                const response = await axios.get(`${BASE_URL}admin/stats/`);
                if (response.status === 200) {
                    setStats(response.data);
                }
            } catch (error) {
                setMessage('Failed to load statistics.');
            }
        };
        fetchStats();
    }, []);

    return (
        <div className="dashboard-container">
            <header>
                <div>
                    <h1>Admin Overview</h1>
                    <p style={{color: '#6b7280'}}>Welcome back, {user?.username}</p>
                </div>
                <div className="user-info">
                    <button onClick={handleLogout} className="logout-btn">Sign Out</button>
                </div>
            </header>

            {message && <p className="status-message error">{message}</p>}

            {stats ? (
                <div className="stats-grid">
                    <div className="stat-card">
                        <div className="stat-label">Total Orders</div>
                        <div className="stat-number" style={{color: '#2563eb'}}>{stats.total_orders_today}</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-label">Pending</div>
                        <div className="stat-number" style={{color: '#f59e0b'}}>{stats.pending_orders}</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-label">In Transit</div>
                        <div className="stat-number" style={{color: '#10b981'}}>{stats.in_process_orders}</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-label">Completed</div>
                        <div className="stat-number" style={{color: '#6b7280'}}>{stats.delivered_orders}</div>
                    </div>
                </div>
            ) : (
                <p style={{textAlign: 'center', marginTop: '50px', color: '#6b7280'}}>Loading dashboard data...</p>
            )}
        </div>
    );
};

export default AdminDashboard;