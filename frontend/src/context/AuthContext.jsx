import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000/api/';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Create axios instance with interceptors
  const api = axios.create({ baseURL: API_BASE });

  // Request interceptor to add token
  api.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  // Response interceptor for token refresh
  api.interceptors.response.use(
    (response) => response,
    async (error) => {
      const originalRequest = error.config;
      
      if (error.response?.status === 401 && !originalRequest._retry) {
        originalRequest._retry = true;
        const refreshToken = localStorage.getItem('refresh_token');
        
        if (refreshToken) {
          try {
            const response = await axios.post(`${API_BASE}token/refresh/`, { 
              refresh: refreshToken 
            });
            
            const newAccessToken = response.data.access;
            localStorage.setItem('access_token', newAccessToken);
            
            // Retry the original request with new token
            originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
            return axios(originalRequest);
          } catch (refreshError) {
            console.error('Token refresh failed:', refreshError);
            logout();
          }
        } else {
          logout();
        }
      }
      return Promise.reject(error);
    }
  );

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      fetchProfile();
    } else {
      setLoading(false); // IMPORTANT: Set loading to false if no token
    }
  }, []);

  const fetchProfile = async () => {
    try {
      const { data } = await api.get('user/');
      setUser(data);
    } catch (err) {
      console.error('Profile fetch failed:', err);
      // Clear invalid tokens
      if (err.response?.status === 401) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
      }
    } finally {
      setLoading(false); // ALWAYS set loading to false when done
    }
  };

  const login = async (credentials) => {
    try {
      console.log('Login payload:', credentials);
      
      // Use axios directly for login to avoid circular interceptor issues
      const { data } = await axios.post(`${API_BASE}login/`, credentials);
      
      // Handle different response formats
      let accessToken, refreshToken;
      
      if (data.tokens) {
        accessToken = data.tokens.access;
        refreshToken = data.tokens.refresh;
      } else if (data.access && data.refresh) {
        accessToken = data.access;
        refreshToken = data.refresh;
      } else {
        accessToken = data.access_token || data.access;
        refreshToken = data.refresh_token || data.refresh;
      }
      
      if (!accessToken || !refreshToken) {
        throw new Error('Invalid response: tokens not found');
      }
      
      localStorage.setItem('access_token', accessToken);
      localStorage.setItem('refresh_token', refreshToken);
      
      // Fetch user profile after login
      await fetchProfile();
      return { success: true };
      
    } catch (err) {
      console.error('Login error:', err.response?.data || err);
      
      let errorMessage = 'Login failed';
      if (err.response?.data?.detail) {
        errorMessage = err.response.data.detail;
      } else if (err.response?.data?.non_field_errors) {
        errorMessage = err.response.data.non_field_errors[0];
      } else if (err.message) {
        errorMessage = err.message;
      }
      
      return { success: false, error: errorMessage };
    }
  };

  const register = async (userData) => {
    try {
      console.log('Register payload:', userData);
      
      // Use axios directly for register
      const { data } = await axios.post(`${API_BASE}register/`, userData);
      
      // Handle different response formats
      let accessToken, refreshToken;
      
      if (data.tokens) {
        accessToken = data.tokens.access;
        refreshToken = data.tokens.refresh;
      } else if (data.access && data.refresh) {
        accessToken = data.access;
        refreshToken = data.refresh;
      } else {
        accessToken = data.access_token || data.access;
        refreshToken = data.refresh_token || data.refresh;
      }
      
      if (!accessToken || !refreshToken) {
        throw new Error('Invalid response: tokens not found');
      }
      
      localStorage.setItem('access_token', accessToken);
      localStorage.setItem('refresh_token', refreshToken);
      
      await fetchProfile();
      return { success: true };
      
    } catch (err) {
      console.error('Register error:', err.response?.data || err);
      
      let errorMessage = 'Registration failed';
      if (err.response?.data?.email) {
        errorMessage = err.response.data.email[0];
      } else if (err.response?.data?.username) {
        errorMessage = err.response.data.username[0];
      } else if (err.response?.data?.detail) {
        errorMessage = err.response.data.detail;
      } else if (err.response?.data?.non_field_errors) {
        errorMessage = err.response.data.non_field_errors[0];
      }
      
      return { success: false, error: errorMessage };
    }
  };

  const logout = async () => {
    const refreshToken = localStorage.getItem('refresh_token');
    
    if (refreshToken) {
      try {
        await api.post('logout/', { refresh: refreshToken });
      } catch (err) {
        console.error('Logout API error (non-critical):', err);
      }
    }
    
    // Always clear client-side storage
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    setUser(null);
  };

  const value = {
    user,
    login,
    register,
    logout,
    loading,
    api
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};