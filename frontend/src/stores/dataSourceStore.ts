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
      setDataSource: (source) => set({ dataSource: source }),
    }),
    {
      name: 'shanxi-tourism-datasource', // localStorage key
    }
  )
);
