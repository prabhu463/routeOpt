import React, { createContext, useState, useEffect } from 'react';
import axios from 'axios';
import { jwtDecode } from 'jwt-decode';

const AuthContext = createContext();
const BASE_URL = 'http://127.0.0.1:8000/api/';

export const AuthProvider = ({ children }) => {
  const [authTokens, setAuthTokens] = useState(() =>
    localStorage.getItem('authTokens') ? JSON.parse(localStorage.getItem('authTokens')) : null
  );
  const [user, setUser] = useState(null); 
  const [loading, setLoading] = useState(true);

  const getAuthHeader = () => {
    return {
      Authorization: `Bearer ${authTokens?.access}`,
      'Content-Type': 'application/json',
    };
  };

  // --- CRITICAL FIX: Map Username to Role AND Database ID ---
  const deriveUser = (username) => {
    // Matches the IDs created in your database shell script
    if (username.includes('admin')) return { username, role: 'admin', id: 1 };
    if (username.includes('driver')) return { username, role: 'delivery', id: 3 }; 
    return { username, role: 'customer', id: 2 };
  }
  // ----------------------------------------------------------

  const loginUser = async (username, password) => {
    try {
      const response = await axios.post(`${BASE_URL}token/`, { username, password });
      
      if (response.status === 200) {
        const data = response.data;
        setAuthTokens(data);
        
        // Set user state immediately with ID and Role
        const userInfo = deriveUser(username);
        setUser(userInfo); 

        localStorage.setItem('authTokens', JSON.stringify(data));
        // Save user info to local storage to persist ID on refresh
        localStorage.setItem('userInfo', JSON.stringify(userInfo)); 

        return { success: true, role: userInfo.role }; 
      }
    } catch (error) {
      console.error('Login Failed:', error.response?.data);
      return { success: false, error: error.response?.data?.detail || 'Login failed' };
    }
  };

  const logoutUser = () => {
    setAuthTokens(null);
    setUser(null);
    localStorage.removeItem('authTokens');
    localStorage.removeItem('userInfo'); // Clear user info too
  };

  useEffect(() => {
    // Restore session on page refresh
    const storedTokens = localStorage.getItem('authTokens');
    const storedUser = localStorage.getItem('userInfo');
    
    if (storedTokens && storedUser) {
      setAuthTokens(JSON.parse(storedTokens));
      setUser(JSON.parse(storedUser));
    }
    setLoading(false);
  }, []);

  const contextData = {
    user,
    authTokens,
    loginUser,
    logoutUser,
    getAuthHeader,
  };

  return (
    <AuthContext.Provider value={contextData}>
      {loading ? <p>Loading...</p> : children}
    </AuthContext.Provider>
  );
};

export default AuthContext;