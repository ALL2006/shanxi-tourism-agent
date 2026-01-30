/**
 * 测试工具函数
 * 提供Mock组件、Provider和辅助函数
 */
import { render, RenderOptions } from '@testing-library/react'
import { ReactElement } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import type { UserRole } from '../types'
import { vi } from 'vitest'

// 从 appStore 导入类型
type AppState = {
  currentRole: UserRole
  setCurrentRole: (role: UserRole) => void
  sidebarCollapsed: boolean
  toggleSidebar: () => void
  isLoading: boolean
  setLoading: (loading: boolean) => void
  message: string | null
  setMessage: (message: string | null) => void
  sessionId: string | null
  setSessionId: (sessionId: string) => void
  clearSession: () => void
  initSession: () => void
}

// ==================== 类型定义 ====================

interface CustomRenderOptions extends Omit<RenderOptions, 'wrapper'> {
  queryClient?: QueryClient
  initialState?: Partial<AppState>
}

// ==================== Mock TanStack Query ====================

/**
 * 创建测试用的 QueryClient
 */
export function createMockQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        gcTime: 0,
      },
      mutations: {
        retry: false,
      },
    },
  })
}

/**
 * 带 QueryClient Provider 的渲染函数
 */
export function renderWithQueryClient(
  ui: ReactElement,
  options?: Omit<CustomRenderOptions, 'queryClient'>
) {
  const queryClient = options?.queryClient ?? createMockQueryClient()

  const wrapper = ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  )

  return render(ui, { wrapper, ...options })
}

// ==================== Mock Zustand Store ====================

/**
 * 创建 Mock Store 状态
 */
export function createMockStore(initialState?: Partial<AppState>): AppState {
  return {
    currentRole: initialState?.currentRole ?? 'tourist',
    setCurrentRole: vi.fn(),
    sidebarCollapsed: initialState?.sidebarCollapsed ?? false,
    toggleSidebar: vi.fn(),
    isLoading: initialState?.isLoading ?? false,
    setLoading: vi.fn(),
    message: initialState?.message ?? null,
    setMessage: vi.fn(),
    sessionId: initialState?.sessionId ?? 'test-session-123',
    setSessionId: vi.fn(),
    clearSession: vi.fn(),
    initSession: vi.fn(),
  }
}

// ==================== Mock API 响应 ====================

/**
 * Mock API 成功响应
 */
export function mockApiResponse<T>(data: T, message = 'Success') {
  return {
    success: true,
    data,
    message,
  }
}

/**
 * Mock API 错误响应
 */
export function mockApiError(message = 'Error occurred') {
  return {
    success: false,
    data: null,
    message,
  }
}

/**
 * Mock Axios 错误
 */
export function mockAxiosError(message: string, status = 500) {
  const error = new Error(message)
  ;(error as any).response = {
    status,
    data: { message },
  }
  return error
}

// ==================== Mock localStorage ====================

/**
 * 创建 Mock localStorage
 */
export function createMockLocalStorage() {
  let store: Record<string, string> = {}

  return {
    getItem: (key: string) => store[key] || null,
    setItem: (key: string, value: string) => {
      store[key] = value
    },
    removeItem: (key: string) => {
      delete store[key]
    },
    clear: () => {
      store = {}
    },
    getStore: () => ({ ...store }),
  }
}

/**
 * 设置全局 Mock localStorage
 */
export function setupMockLocalStorage() {
  const mockStorage = createMockLocalStorage()

  Object.defineProperty(window, 'localStorage', {
    value: mockStorage,
    writable: true,
  })

  return mockStorage
}

// ==================== 自定义渲染函数 ====================

/**
 * 自定义渲染函数（可扩展添加Provider）
 */
export function renderWithProviders(ui: ReactElement, options?: CustomRenderOptions) {
  const queryClient = options?.queryClient ?? createMockQueryClient()

  const wrapper = ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  )

  return render(ui, { wrapper, ...options })
}

// ==================== 重新导出 testing-library 工具 ====================

export * from '@testing-library/react'
export { default as userEvent } from '@testing-library/user-event'
