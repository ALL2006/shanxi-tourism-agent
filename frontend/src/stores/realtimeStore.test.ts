/**
 * 实时数据状态管理 Store 测试
 */
import { describe, it, expect, beforeEach } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import { useRealtimeStore, useDashboardData, useIsConnected, useAlerts, useHistory } from './realtimeStore'
import type { DashboardRealtimeData, AlertRealtimeData } from '../types/3d'

describe('RealtimeStore', () => {
  const mockDashboardData: DashboardRealtimeData = {
    timestamp: '2024-01-01T12:00:00Z',
    totalVisitors: 10000,
    predictedVisitors: 12000,
    revenue: 500000,
    alerts: [
      {
        id: 'alert-1',
        severity: 'warning',
        category: 'crowd',
        title: '客流预警',
        message: '平遥古城客流接近上限',
        affectedCities: ['晋中'],
      },
    ],
    heatmapData: [],
    cityData: [],
  }

  beforeEach(() => {
    // 重置 store 到初始状态
    useRealtimeStore.setState({
      isConnected: false,
      lastUpdate: null,
      dashboardData: null,
      history: [],
      error: null,
    })
  })

  describe('初始状态', () => {
    it('应该有正确的初始状态', () => {
      const { result } = renderHook(() => useRealtimeStore())

      expect(result.current.isConnected).toBe(false)
      expect(result.current.lastUpdate).toBe(null)
      expect(result.current.dashboardData).toBe(null)
      expect(result.current.history).toEqual([])
      expect(result.current.error).toBe(null)
    })
  })

  describe('setConnected', () => {
    it('应该支持设置连接状态为 true', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.setConnected(true)
      })

      expect(result.current.isConnected).toBe(true)
    })

    it('应该支持设置连接状态为 false', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.setConnected(true)
        result.current.setConnected(false)
      })

      expect(result.current.isConnected).toBe(false)
    })
  })

  describe('updateDashboard', () => {
    it('应该更新仪表板数据', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.updateDashboard(mockDashboardData)
      })

      expect(result.current.dashboardData).toEqual(mockDashboardData)
      expect(result.current.lastUpdate).toBeTruthy()
    })

    it('应该将更新添加到历史记录', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.updateDashboard(mockDashboardData)
      })

      expect(result.current.history).toHaveLength(1)
      expect(result.current.history[0]).toEqual(mockDashboardData)
    })

    it('应该保留最近 100 条历史记录', () => {
      const { result } = renderHook(() => useRealtimeStore())

      // 添加 105 条数据
      act(() => {
        for (let i = 0; i < 105; i++) {
          result.current.updateDashboard({
            ...mockDashboardData,
            timestamp: `2024-01-01T${i.toString().padStart(2, '0')}:00:00Z`,
            totalVisitors: i,
          })
        }
      })

      expect(result.current.history).toHaveLength(100)
      expect(result.current.history[0].totalVisitors).toBe(5) // 前 5 条被移除
      expect(result.current.history[99].totalVisitors).toBe(104)
    })

    it('应该清除错误状态', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.setError('Connection failed')
        result.current.updateDashboard(mockDashboardData)
      })

      expect(result.current.error).toBe(null)
    })
  })

  describe('setError', () => {
    it('应该设置错误信息', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.setError('Connection failed')
      })

      expect(result.current.error).toBe('Connection failed')
    })

    it('应该清除错误信息', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.setError('Connection failed')
        result.current.setError(null)
      })

      expect(result.current.error).toBe(null)
    })
  })

  describe('clearHistory', () => {
    it('应该清除所有历史数据', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.updateDashboard(mockDashboardData)
        result.current.updateDashboard({
          ...mockDashboardData,
          totalVisitors: 20000,
        })
        result.current.clearHistory()
      })

      expect(result.current.history).toEqual([])
    })

    it('清除历史不应影响当前仪表板数据', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.updateDashboard(mockDashboardData)
        result.current.clearHistory()
      })

      expect(result.current.dashboardData).toEqual(mockDashboardData)
    })
  })

  describe('getAlerts', () => {
    it('应该从仪表板数据中获取预警信息', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        result.current.updateDashboard(mockDashboardData)
      })

      const alerts = result.current.getAlerts()
      expect(alerts).toEqual(mockDashboardData.alerts)
      expect(alerts).toHaveLength(1)
      expect(alerts[0].title).toBe('客流预警')
    })

    it('当仪表板数据为空时应该返回空数组', () => {
      const { result } = renderHook(() => useRealtimeStore())

      const alerts = result.current.getAlerts()
      expect(alerts).toEqual([])
    })
  })

  describe('getHistory', () => {
    it('应该返回所有历史数据', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        for (let i = 0; i < 5; i++) {
          result.current.updateDashboard({
            ...mockDashboardData,
            totalVisitors: i * 1000,
          })
        }
      })

      const history = result.current.getHistory()
      expect(history).toHaveLength(5)
      expect(history[0].totalVisitors).toBe(0)
      expect(history[4].totalVisitors).toBe(4000)
    })

    it('应该支持限制返回数量', () => {
      const { result } = renderHook(() => useRealtimeStore())

      act(() => {
        for (let i = 0; i < 10; i++) {
          result.current.updateDashboard({
            ...mockDashboardData,
            totalVisitors: i * 1000,
          })
        }
      })

      const history = result.current.getHistory(3)
      expect(history).toHaveLength(3)
      expect(history[0].totalVisitors).toBe(7000)
      expect(history[2].totalVisitors).toBe(9000)
    })
  })

  describe('便捷选择器', () => {
    it('useDashboardData 应该返回仪表板数据', () => {
      const { result } = renderHook(() => {
        const data = useDashboardData()
        const isConnected = useIsConnected()
        return { data, isConnected }
      })

      expect(result.current.data).toBe(null)
      expect(result.current.isConnected).toBe(false)

      act(() => {
        useRealtimeStore.getState().setConnected(true)
        useRealtimeStore.getState().updateDashboard(mockDashboardData)
      })

      expect(result.current.data).toEqual(mockDashboardData)
      expect(result.current.isConnected).toBe(true)
    })
  })
})
