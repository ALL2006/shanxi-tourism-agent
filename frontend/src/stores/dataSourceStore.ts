/**
 * 数据源状态管理
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type DataSource = 'mock' | 'real';

interface DataSourceState {
  dataSource: DataSource;
  setDataSource: (source: DataSource) => void;
}

export const useDataSourceStore = create<DataSourceState>()(
  persist(
    (set) => ({
      dataSource: 'mock', // 默认使用模拟数据
      setDataSource: (source) => {
        // 更新zustand state
        set({ dataSource: source });
        // 同步更新localStorage，供API拦截器使用
        localStorage.setItem('dataSource', source);
      },
    }),
    {
      name: 'shanxi-tourism-datasource', // localStorage key
    }
  )
);

// 初始化时同步dataSource到localStorage
if (typeof window !== 'undefined') {
  const storedState = localStorage.getItem('shanxi-tourism-datasource');
  if (storedState) {
    try {
      const parsed = JSON.parse(storedState);
      if (parsed.state?.dataSource && !localStorage.getItem('dataSource')) {
        localStorage.setItem('dataSource', parsed.state.dataSource);
      }
    } catch (e) {
      console.error('Failed to parse stored dataSource:', e);
    }
  }
}
