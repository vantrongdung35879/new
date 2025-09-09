import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { authAPI } from '../lib/api';
import toast from 'react-hot-toast';

const useAuthStore = create(
  persist(
    (set, get) => ({
      // State
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      // Actions
      login: async (credentials) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await authAPI.login(credentials);
          const { user, access_token, refresh_token } = response.data.data;
          
          // Store tokens
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);
          
          set({
            user,
            isAuthenticated: true,
            isLoading: false,
            error: null,
          });
          
          toast.success('Đăng nhập thành công!');
          return { success: true };
          
        } catch (error) {
          const errorMessage = error.response?.data?.message || 'Đăng nhập thất bại';
          set({
            isLoading: false,
            error: errorMessage,
          });
          toast.error(errorMessage);
          return { success: false, error: errorMessage };
        }
      },

      register: async (userData) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await authAPI.register(userData);
          const { user, access_token, refresh_token } = response.data.data;
          
          // Store tokens
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);
          
          set({
            user,
            isAuthenticated: true,
            isLoading: false,
            error: null,
          });
          
          toast.success('Đăng ký thành công!');
          return { success: true };
          
        } catch (error) {
          const errorMessage = error.response?.data?.message || 'Đăng ký thất bại';
          set({
            isLoading: false,
            error: errorMessage,
          });
          toast.error(errorMessage);
          return { success: false, error: errorMessage };
        }
      },

      logout: async () => {
        try {
          await authAPI.logout();
        } catch (error) {
          console.error('Logout error:', error);
        } finally {
          // Clear tokens and state
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          
          set({
            user: null,
            isAuthenticated: false,
            isLoading: false,
            error: null,
          });
          
          toast.success('Đăng xuất thành công!');
        }
      },

      updateProfile: async (userData) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await authAPI.updateProfile(userData);
          const { user } = response.data.data;
          
          set({
            user,
            isLoading: false,
            error: null,
          });
          
          toast.success('Cập nhật thông tin thành công!');
          return { success: true };
          
        } catch (error) {
          const errorMessage = error.response?.data?.message || 'Cập nhật thất bại';
          set({
            isLoading: false,
            error: errorMessage,
          });
          toast.error(errorMessage);
          return { success: false, error: errorMessage };
        }
      },

      changePassword: async (passwordData) => {
        set({ isLoading: true, error: null });
        
        try {
          await authAPI.changePassword(passwordData);
          
          set({
            isLoading: false,
            error: null,
          });
          
          toast.success('Đổi mật khẩu thành công!');
          return { success: true };
          
        } catch (error) {
          const errorMessage = error.response?.data?.message || 'Đổi mật khẩu thất bại';
          set({
            isLoading: false,
            error: errorMessage,
          });
          toast.error(errorMessage);
          return { success: false, error: errorMessage };
        }
      },

      fetchProfile: async () => {
        const token = localStorage.getItem('access_token');
        if (!token) return;

        set({ isLoading: true });
        
        try {
          const response = await authAPI.getProfile();
          const { user } = response.data.data;
          
          set({
            user,
            isAuthenticated: true,
            isLoading: false,
            error: null,
          });
          
        } catch (error) {
          console.error('Fetch profile error:', error);
          // If token is invalid, clear auth state
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          
          set({
            user: null,
            isAuthenticated: false,
            isLoading: false,
            error: null,
          });
        }
      },

      clearError: () => set({ error: null }),

      // Initialize auth state on app start
      initialize: () => {
        const token = localStorage.getItem('access_token');
        if (token) {
          get().fetchProfile();
        } else {
          set({ isLoading: false });
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

export default useAuthStore;

