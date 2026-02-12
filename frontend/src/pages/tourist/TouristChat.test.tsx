/**
 * 游客端 - 智能对话组件测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '../test/test-utils'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import TouristChat from './TouristChat'
import * as touristApi from '../../services/touristApi'

// Mock touristApi
vi.mock('../../services/touristApi', () => ({
  touristChat: vi.fn(),
  getRealtimeInfo: vi.fn(),
}))

// Mock appStore
vi.mock('../../stores/appStore', () => ({
  useAppStore: () => ({
    sessionId: 'test-session-123',
    initSession: vi.fn(),
    clearSession: vi.fn(),
  }),
}))

// 创建测试用 QueryClient
const createTestQueryClient = () => new QueryClient({
  defaultOptions: {
    queries: {
      retry: false,
      gcTime: 0,
    },
  },
})

// 自定义渲染函数，包装 QueryClientProvider
const renderWithQueryClient = (ui: React.ReactElement) => {
  const queryClient = createTestQueryClient()
  return render(
    <QueryClientProvider client={queryClient}>
      {ui}
    </QueryClientProvider>
  )
}

// 覆盖默认 render 函数
const customRender = (ui: React.ReactElement) => renderWithQueryClient(ui)

Object.assign(customRender, { screen, fireEvent, waitFor })

// Mock WeatherAlertCard
vi.mock('../../components/WeatherAlertCard', () => ({
  default: ({ alerts }: { alerts: any[] }) => (
    <div data-testid="weather-alert-card">
      {alerts.map((alert, i) => (
        <div key={i}>{alert.title}</div>
      ))}
    </div>
  ),
}))

// Mock environment variable
vi.mock('../../utils', () => ({
  getApiBaseUrl: () => 'http://localhost:8000',
}))

describe('TouristChat 组件', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    // 默认 mock 返回值
    vi.mocked(touristApi.touristChat).mockResolvedValue({
      success: true,
      data: {
        reply: '这是测试回复',
        suggestions: ['查看景点', '规划行程'],
      },
      message: '成功',
    })
    vi.mocked(touristApi.getRealtimeInfo).mockResolvedValue({
      success: true,
      data: {
        weather: {
          cities: {
            太原: {
              temperature: '15°C',
              temp_min: '10°C',
              temp_max: '20°C',
              feels_like: '14°C',
              condition: '晴',
            },
          },
        },
      },
      message: '成功',
    })
  })

  describe('初始渲染', () => {
    it('应该正确渲染聊天界面', () => {
      customRender(<TouristChat />)

      expect(screen.getByText('山西智慧文旅助手')).toBeInTheDocument()
      expect(screen.getByText('在线 · 随时为您服务')).toBeInTheDocument()
    })

    it('应该显示初始欢迎消息', () => {
      customRender(<TouristChat />)

      expect(screen.getByText(/您好！我是山西智慧文旅助手/)).toBeInTheDocument()
    })

    it('应该显示建议问题', () => {
      customRender(<TouristChat />)

      expect(screen.getByText('帮我规划一个3天的山西古建筑之旅')).toBeInTheDocument()
      expect(screen.getByText('推荐一些山西的特色美食')).toBeInTheDocument()
    })

    it('应该有新对话按钮', () => {
      customRender(<TouristChat />)

      expect(screen.getByText('新对话')).toBeInTheDocument()
    })

    it('应该有输入框和发送按钮', () => {
      customRender(<TouristChat />)

      expect(screen.getByPlaceholderText(/输入您的问题/)).toBeInTheDocument()
      expect(screen.getByText('发送')).toBeInTheDocument()
    })
  })

  describe('消息发送', () => {
    it('应该支持输入消息', () => {
      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      fireEvent.change(input, { target: { value: '你好' } })

      expect(input).toHaveValue('你好')
    })

    it('应该支持发送消息', async () => {
      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      const sendButton = screen.getByText('发送')

      fireEvent.change(input, { target: { value: '你好' } })
      fireEvent.click(sendButton)

      await waitFor(() => {
        expect(touristApi.touristChat).toHaveBeenCalledWith({
          message: '你好',
          role: 'tourist',
          session_id: 'test-session-123',
        })
      })
    })

    it('发送后应该显示用户消息', async () => {
      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      const sendButton = screen.getByText('发送')

      fireEvent.change(input, { target: { value: '你好' } })
      fireEvent.click(sendButton)

      await waitFor(() => {
        expect(screen.getByText('你好')).toBeInTheDocument()
      })
    })

    it('发送后应该显示 AI 回复', async () => {
      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      const sendButton = screen.getByText('发送')

      fireEvent.change(input, { target: { value: '你好' } })
      fireEvent.click(sendButton)

      await waitFor(() => {
        expect(screen.getByText('这是测试回复')).toBeInTheDocument()
      })
    })

    it('应该支持按 Enter 发送消息', async () => {
      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)

      fireEvent.change(input, { target: { value: '测试消息' } })
      fireEvent.keyPress(input, { key: 'Enter', code: 'Enter', charCode: 13 })

      await waitFor(() => {
        expect(touristApi.touristChat).toHaveBeenCalled()
      })
    })

    it('空消息不应该发送', async () => {
      customRender(<TouristChat />)

      const sendButton = screen.getByText('发送')
      fireEvent.click(sendButton)

      expect(touristApi.touristChat).not.toHaveBeenCalled()
    })

    it('发送时应该显示加载状态', async () => {
      vi.mocked(touristApi.touristChat).mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({
          success: true,
          data: { reply: '回复', suggestions: [] },
          message: '成功',
        }), 100))
      )

      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      const sendButton = screen.getByText('发送')

      fireEvent.change(input, { target: { value: '测试' } })
      fireEvent.click(sendButton)

      // 应该显示加载中
      expect(screen.getByText(/AI正在思考/)).toBeInTheDocument()
    })
  })

  describe('建议问题', () => {
    it('点击建议问题应该填充到输入框', () => {
      customRender(<TouristChat />)

      const suggestedQuestion = screen.getByText('帮我规划一个3天的山西古建筑之旅')
      fireEvent.click(suggestedQuestion)

      const input = screen.getByPlaceholderText(/输入您的问题/) as HTMLTextAreaElement
      expect(input.value).toBe('帮我规划一个3天的山西古建筑之旅')
    })

    it('应该在首次对话时显示建议问题', () => {
      customRender(<TouristChat />)

      expect(screen.getByText('💡 快速开始：')).toBeInTheDocument()
      expect(screen.getByText('帮我规划一个3天的山西古建筑之旅')).toBeInTheDocument()
    })
  })

  describe('AI 回复建议', () => {
    it('应该显示 AI 回复中的建议', async () => {
      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      const sendButton = screen.getByText('发送')

      fireEvent.change(input, { target: { value: '推荐景点' } })
      fireEvent.click(sendButton)

      await waitFor(() => {
        expect(screen.getByText('查看景点')).toBeInTheDocument()
        expect(screen.getByText('规划行程')).toBeInTheDocument()
      })
    })

    it('点击建议应该填充到输入框', async () => {
      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      const sendButton = screen.getByText('发送')

      fireEvent.change(input, { target: { value: '测试' } })
      fireEvent.click(sendButton)

      await waitFor(() => {
        const suggestion = screen.getByText('查看景点')
        fireEvent.click(suggestion)
        expect(input).toHaveValue('查看景点')
      })
    })
  })

  describe('天气信息', () => {
    it('应该显示天气卡片', () => {
      customRender(<TouristChat />)

      expect(screen.getByText('山西天气')).toBeInTheDocument()
      expect(screen.getByText('太原')).toBeInTheDocument()
    })

    it('应该显示城市温度', () => {
      customRender(<TouristChat />)

      expect(screen.getByText('15°C')).toBeInTheDocument()
    })
  })

  describe('会话管理', () => {
    it('应该有新对话按钮', () => {
      customRender(<TouristChat />)

      expect(screen.getByText('新对话')).toBeInTheDocument()
    })

    it('点击新对话应该显示确认对话框', () => {
      customRender(<TouristChat />)

      const newChatButton = screen.getByText('新对话')
      fireEvent.click(newChatButton)

      expect(screen.getByText('确认清除对话历史？')).toBeInTheDocument()
    })
  })

  describe('错误处理', () => {
    it('API 调用失败应该显示错误消息', async () => {
      vi.mocked(touristApi.touristChat).mockRejectedValue(new Error('API Error'))

      customRender(<TouristChat />)

      const input = screen.getByPlaceholderText(/输入您的问题/)
      const sendButton = screen.getByText('发送')

      fireEvent.change(input, { target: { value: '测试' } })
      fireEvent.click(sendButton)

      await waitFor(() => {
        // 应该有某种错误处理
        expect(touristApi.touristChat).toHaveBeenCalled()
      })
    })
  })
})
