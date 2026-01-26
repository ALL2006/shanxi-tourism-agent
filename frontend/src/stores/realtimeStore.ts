/**
 * 实时数据状态管理Store
 */
import { create } from 'zustand';
import { devtools } from 'zustand/middleware';
import type { DashboardRealtimeData, AlertRealtimeData } from '../types/3d';

interface RealtimeState {
  /** WebSocket连接状态 */
  isConnected: boolean;
  /** 最后更新时间 */
  lastUpdate: string | null;
  /** 当前仪表板数据 */
  dashboardData: DashboardRealtimeData | null;
  /** 历史数据（最近100条） */
  history: DashboardRealtimeData[];
  /** 连接错误 */
  error: string | null;

  /** 设置连接状态 */
  setConnected: (status: boolean) => void;
  /** 更新仪表板数据 */
  updateDashboard: (data: DashboardRealtimeData) => void;
  /** 设置错误 */
  setError: (error: string | null) => void;
  /** 清除历史数据 */
  clearHistory: () => void;
  /** 获取预警信息 */
  getAlerts: () => AlertRealtimeData[];
  /** 获取历史数据 */
  getHistory: (limit?: number) => DashboardRealtimeData[];
}

export const useRealtimeStore = create<RealtimeState>()(
  devtools(
    (set, get) => ({
      // 初始状态
      isConnected: false,
      lastUpdate: null,
      dashboardData: null,
      history: [],
      error: null,

      // 设置连接状态
      setConnected: (status: boolean) => {
        set({ isConnected: status }, false, 'setConnected');
      },

      // 更新仪表板数据
      updateDashboard: (data: DashboardRealtimeData) => {
        const { history } = get();
        const newHistory = [...history, data].slice(-100); // 保留最近100条

        set(
          {
            dashboardData: data,
            lastUpdate: new Date().toISOString(),
            history: newHistory,
            error: null,
          },
          false,
          'updateDashboard'
        );
      },

      // 设置错误
      setError: (error: string | null) => {
        set({ error }, false, 'setError');
      },

      // 清除历史数据
      clearHistory: () => {
        set({ history: [] }, false, 'clearHistory');
      },

      // 获取预警信息
      getAlerts: () => {
        const { dashboardData } = get();
        return dashboardData?.alerts || [];
      },

      // 获取历史数据
      getHistory: (limit?: number) => {
        const { history } = get();
        if (limit) {
          return history.slice(-limit);
        }
        return history;
      },
    }),
    { name: 'RealtimeStore' }
  )
);

// 便捷选择器
export const useDashboardData = () => useRealtimeStore((state) => state.dashboardData);
export const useIsConnected = () => useRealtimeStore((state) => state.isConnected);
export const useAlerts = () => useRealtimeStore((state) => state.getAlerts());
export const useHistory = (limit?: number) => useRealtimeStore((state) => state.getHistory(limit));
