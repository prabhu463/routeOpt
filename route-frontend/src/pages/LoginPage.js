import React, { useContext, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import AuthContext from '../context/AuthContext';

const LoginPage = () => {
    const { loginUser } = useContext(AuthContext); 
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        const result = await loginUser(username, password);

        if (result.success) {
            if (result.role === 'admin') navigate('/admin');
            else if (result.role === 'delivery') navigate('/driver');
            else navigate('/customer');
        } else {
            setError(result.error);
        }
    };

    return (
        <div className="login-container">
            <div className="login-box">
                <h2 style={{ color: '#2563eb', marginBottom: '10px' }}>🚀 Route Optima</h2>
                <p style={{ color: '#6b7280', marginBottom: '30px' }}>Log in to manage your deliveries</p>
                
                <form onSubmit={handleSubmit}>
                    <div style={{ textAlign: 'left' }}>
                        <label style={{ fontSize: '14px', fontWeight: '600' }}>Username</label>
                        <input
                            type="text"
                            placeholder="e.g. abcdadmin"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            required
                        />
                    </div>
                    <div style={{ textAlign: 'left', marginTop: '15px' }}>
                        <label style={{ fontSize: '14px', fontWeight: '600' }}>Password</label>
                        <input
                            type="password"
                            placeholder="••••••••"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>
                    <button type="submit" className="primary-btn">Log In</button>
                </form>
                
                {error && <div className="status-message error">{error}</div>}
                <div style={{ marginTop: '20px', fontSize: '0.85rem', color: '#9ca3af' }}>
                    System v1.0 &copy; 2025
                </div>
            </div>
        </div>
    );
};

export default LoginPage;