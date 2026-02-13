/**
 * 应用全局状态管理
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { UserRole } from '../types';
import i18n from '../i18n/config';

interface AppState {
  // 当前用户角色
  currentRole: UserRole;
  setCurrentRole: (role: UserRole) => void;

  // 侧边栏折叠状态
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;

  // 加载状态
  isLoading: boolean;
  setLoading: (loading: boolean) => void;

  // 全局消息
  message: string | null;
  setMessage: (message: string | null) => void;

  // 会话管理
  sessionId: string | null;
  setSessionId: (sessionId: string) => void;
  clearSession: () => void;
  initSession: () => void;

  // 语言设置
  language: 'zh' | 'en';
  setLanguage: (lang: 'zh' | 'en') => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set, get) => ({
      // 默认游客角色
      currentRole: 'tourist',
      setCurrentRole: (role) => set({ currentRole: role }),

      // 侧边栏
      sidebarCollapsed: false,
      toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),

      // 加载状态
      isLoading: false,
      setLoading: (loading) => set({ isLoading: loading }),

      // 消息
      message: null,
      setMessage: (message) => set({ message }),

      // 会话管理
      sessionId: null,
      setSessionId: (sessionId) => set({ sessionId }),
      clearSession: () => set({ sessionId: null }),
      initSession: () => {
        try {
          const { sessionId } = get();
          if (!sessionId) {
            set({ sessionId: `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}` });
          }
        } catch (e) {
          console.error('Session init error:', e);
        }
      },

      // 语言设置
      language: 'zh',
      setLanguage: (lang) => {
        set({ language: lang });
        // 同步到i18n
        i18n.changeLanguage(lang);
      },
    }),
    {
      name: 'shanxi-tourism-storage', // localStorage key
      partialize: (state) => ({
        sessionId: state.sessionId,
        currentRole: state.currentRole,
        language: state.language,
      }), // 只持久化部分字段
      storage: typeof window !== 'undefined' ? {
        getItem: (name) => {
          try {
            const str = localStorage.getItem(name);
            return str ? JSON.parse(str) : null;
          } catch {
            return null;
          }
        },
        setItem: (name, value) => {
          try {
            localStorage.setItem(name, JSON.stringify(value));
          } catch (e) {
            console.error('LocalStorage setItem error:', e);
          }
        },
        removeItem: (name) => {
          try {
            localStorage.removeItem(name);
          } catch (e) {
            console.error('LocalStorage removeItem error:', e);
          }
        },
      } : undefined,
    }
  )
);
