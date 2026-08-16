import React, { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const initAuth = async () => {
      try {
        const savedToken = localStorage.getItem('ddas_token');
        const savedUserStr = localStorage.getItem('ddas_user');

        if (savedToken && savedUserStr) {
          const parsedUser = JSON.parse(savedUserStr);
          setToken(savedToken);
          setUser(parsedUser);
          setIsAuthenticated(true);
        }
      } catch (err) {
        console.error('Failed to restore authentication state:', err);
        localStorage.removeItem('ddas_token');
        localStorage.removeItem('ddas_user');
      } finally {
        setLoading(false);
      }
    };

    initAuth();
  }, []);

  const login = async (credentials) => {
    try {
      const response = await authAPI.login(credentials);
      if (response.success && response.token && response.user) {
        setToken(response.token);
        setUser(response.user);
        setIsAuthenticated(true);

        localStorage.setItem('ddas_token', response.token);
        localStorage.setItem('ddas_user', JSON.stringify(response.user));
        return response;
      } else {
        throw new Error(response.message || 'Login failed');
      }
    } catch (err) {
      console.error('Login error:', err);
      throw err;
    }
  };

  const signup = async (userData) => {
    try {
      const response = await authAPI.signup(userData);
      if (response.success && response.token && response.user) {
        setToken(response.token);
        setUser(response.user);
        setIsAuthenticated(true);

        localStorage.setItem('ddas_token', response.token);
        localStorage.setItem('ddas_user', JSON.stringify(response.user));
        return response;
      } else {
        throw new Error(response.message || 'Signup failed');
      }
    } catch (err) {
      console.error('Signup error:', err);
      throw err;
    }
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    setIsAuthenticated(false);
    localStorage.removeItem('ddas_token');
    localStorage.removeItem('ddas_user');
  };

  const value = {
    user,
    token,
    isAuthenticated,
    isAdmin: user?.role === 'ADMIN',
    loading,
    login,
    signup,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
