import { create } from 'zustand';
import api from '@/services/api';

interface User {
  id: number;
  student_id: string;
  name: string;
  role: string;
  class_name?: string;
  department?: string;
  political_status?: string;
  avatar?: string;
}

interface AuthState {
  user: User | null;
  token: string | null;
  loading: boolean;
  login: (student_id: string, password: string) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
  isAuthenticated: () => boolean;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: JSON.parse(localStorage.getItem('user') || 'null'),
  token: localStorage.getItem('token'),
  loading: false,

  login: async (student_id: string, password: string) => {
    set({ loading: true });
    try {
      const res: any = await api.post('/auth/login', { student_id, password });
      const { access_token, user } = res.data;
      localStorage.setItem('token', access_token);
      localStorage.setItem('user', JSON.stringify(user));
      set({ user, token: access_token, loading: false });
    } catch {
      set({ loading: false });
      throw new Error('登录失败');
    }
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    set({ user: null, token: null });
    window.location.href = '/login';
  },

  loadUser: async () => {
    try {
      const res: any = await api.get('/auth/me');
      set({ user: res.data });
      localStorage.setItem('user', JSON.stringify(res.data));
    } catch {
      set({ user: null, token: null });
    }
  },

  isAuthenticated: () => {
    return !!get().token && !!get().user;
  },
}));
