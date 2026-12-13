import { createContext, useContext, useEffect, useState } from 'react';
import { apiRequest } from '../../services/api/client';

const AuthContext = createContext({
  user: null,
  token: null,
  login: async () => {},
  register: async () => {},
  logout: () => {},
  updateProfile: async () => {},
});

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('unspoken-token'));
  const [user, setUser] = useState(null);

  useEffect(() => {
    if (!token) return;
    apiRequest('/auth/me', { headers: { Authorization: `Bearer ${token}` } })
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('unspoken-token');
        setToken(null);
      });
  }, [token]);

  const login = async (username, password) => {
    const data = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    localStorage.setItem('unspoken-token', data.access_token);
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  };

  const register = async (username, email, password, displayName) => {
    const data = await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username, email, password, display_name: displayName }),
    });
    localStorage.setItem('unspoken-token', data.access_token);
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  };

  const updateProfile = async (updates) => {
    if (!token) return;
    const updated = await apiRequest('/auth/profile', {
      method: 'PATCH',
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(updates),
    });
    setUser(updated);
    return updated;
  };

  const logout = () => {
    localStorage.removeItem('unspoken-token');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, login, register, logout, updateProfile }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
