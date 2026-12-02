import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { authApi } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const stored = localStorage.getItem('ais_user');
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem('ais_token'));
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('ais_token')));

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }
    let active = true;
    authApi
      .me()
      .then((res) => {
        if (!active) return;
        setUser(res.data.user);
        localStorage.setItem('ais_user', JSON.stringify(res.data.user));
      })
      .catch(() => {
        if (!active) return;
        localStorage.removeItem('ais_token');
        localStorage.removeItem('ais_user');
        setToken(null);
        setUser(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [token]);

  const loginSuccess = useCallback((nextToken, nextUser) => {
    localStorage.setItem('ais_token', nextToken);
    localStorage.setItem('ais_user', JSON.stringify(nextUser));
    setToken(nextToken);
    setUser(nextUser);
  }, []);

  const updateUserState = useCallback((nextUser) => {
    localStorage.setItem('ais_user', JSON.stringify(nextUser));
    setUser(nextUser);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('ais_token');
    localStorage.removeItem('ais_user');
    setToken(null);
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        isAuthenticated: Boolean(token && user),
        loginSuccess,
        updateUserState,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
