/**
 * 数据源状态管理 Store 测试
 */
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import { useDataSourceStore } from './dataSourceStore'

// Mock localStorage
const mockLocalStorage = {
  store: {} as Record<string, string>,
  getItem: vi.fn((key: string) => mockLocalStorage.store[key] || null),
  setItem: vi.fn((key: string, value: string) => {
    mockLocalStorage.store[key] = value
  }),
  removeItem: vi.fn((key: string) => {
    delete mockLocalStorage.store[key]
  }),
  clear: vi.fn(() => {
    mockLocalStorage.store = {}
  }),
}

describe('DataSourceStore', () => {
  beforeEach(() => {
    // 重置 localStorage mock
    mockLocalStorage.clear()
    vi.clearAllMocks()

    // Mock global localStorage
    Object.defineProperty(window, 'localStorage', {
      value: mockLocalStorage,
      writable: true,
    })

    // 重置 store 到初始状态
    useDataSourceStore.setState({
      dataSource: 'mock',
    })
  })

  describe('初始状态', () => {
    it('应该有正确的初始状态', () => {
      const { result } = renderHook(() => useDataSourceStore())

      expect(result.current.dataSource).toBe('mock')
    })

    it('应该默认使用 mock 数据源', () => {
      const { result } = renderHook(() => useDataSourceStore())

      expect(result.current.dataSource).toBe('mock')
    })
  })

  describe('setDataSource', () => {
    it('应该支持切换到 real 数据源', () => {
      const { result } = renderHook(() => useDataSourceStore())

      act(() => {
        result.current.setDataSource('real')
      })

      expect(result.current.dataSource).toBe('real')
    })

    it('应该支持切换到 mock 数据源', () => {
      const { result } = renderHook(() => useDataSourceStore())

      act(() => {
        result.current.setDataSource('real')
        result.current.setDataSource('mock')
      })

      expect(result.current.dataSource).toBe('mock')
    })

    it('应该将数据源状态同步到 localStorage', () => {
      const { result } = renderHook(() => useDataSourceStore())

      act(() => {
        result.current.setDataSource('real')
      })

      expect(mockLocalStorage.setItem).toHaveBeenCalledWith('dataSource', 'real')
    })

    it('应该支持切换所有有效的数据源类型', () => {
      const { result } = renderHook(() => useDataSourceStore())

      // 测试 'real'
      act(() => {
        result.current.setDataSource('real')
      })
      expect(result.current.dataSource).toBe('real')

      // 测试 'mock'
      act(() => {
        result.current.setDataSource('mock')
      })
      expect(result.current.dataSource).toBe('mock')
    })
  })

  describe('持久化', () => {
    it('应该将状态持久化到 localStorage', () => {
      const { result } = renderHook(() => useDataSourceStore())

      act(() => {
        result.current.setDataSource('real')
      })

      // 验证 localStorage 被调用
      expect(mockLocalStorage.setItem).toHaveBeenCalled()
    })

    it('应该使用正确的 localStorage key', () => {
      const { result } = renderHook(() => useDataSourceStore())

      act(() => {
        result.current.setDataSource('real')
      })

      // 验证使用了正确的 key
      const setItemCalls = mockLocalStorage.setItem.mock.calls
      const dataSourceCall = setItemCalls.find(call => call[0] === 'dataSource')
      expect(dataSourceCall).toBeTruthy()
      expect(dataSourceCall![1]).toBe('real')
    })
  })

  describe('多次状态变更', () => {
    it('应该支持多次切换数据源', () => {
      const { result } = renderHook(() => useDataSourceStore())

      act(() => {
        result.current.setDataSource('real')
      })
      expect(result.current.dataSource).toBe('real')

      act(() => {
        result.current.setDataSource('mock')
      })
      expect(result.current.dataSource).toBe('mock')

      act(() => {
        result.current.setDataSource('real')
      })
      expect(result.current.dataSource).toBe('real')
    })

    it('应该正确同步每次变更到 localStorage', () => {
      const { result } = renderHook(() => useDataSourceStore())

      act(() => {
        result.current.setDataSource('real')
      })
      expect(mockLocalStorage.setItem).toHaveBeenLastCalledWith('dataSource', 'real')

      act(() => {
        result.current.setDataSource('mock')
      })
      expect(mockLocalStorage.setItem).toHaveBeenLastCalledWith('dataSource', 'mock')
    })
  })
})
