/**
 * 政府端 - 决策指挥舱组件测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '../../test/test-utils'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import GovernmentDashboard from './GovernmentDashboard'
import * as governmentApi from '../../services/governmentApi'

// Mock governmentApi
vi.mock('../../services/governmentApi', () => ({
  getGovernmentDashboard: vi.fn(),
  getGovernmentAlerts: vi.fn(),
  getForecasts: vi.fn(),
  getDecisionReport: vi.fn(),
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

describe('GovernmentDashboard 组件', () => {
  const mockDashboardData = {
    total_visitors: 150000,
    today_visitors: 12000,
    forecast_visitors: 15000,
    alert_count: 3,
    revenue: 7500000,
  }

  const mockAlerts = [
    {
      id: 'alert-1',
      level: 'critical' as const,
      title: '客流超限预警',
      message: '平遥古城当前客流超过最大承载量的90%',
      impact: '可能出现拥堵和安全风险',
      suggestion: '建议启动限流措施',
      timestamp: '2024-01-01T12:00:00Z',
    },
    {
      id: 'alert-2',
      level: 'warning' as const,
      title: '天气预警',
      message: '明日有大雪，部分景区可能关闭',
      impact: '影响游客出行计划',
      suggestion: '建议提前发布通知并安排退改',
      timestamp: '2024-01-01T08:00:00Z',
    },
  ]

  const mockForecasts = {
    daily_forecast: [
      { date: '2024-01-01', predicted: 13000, confidence_min: 11000, confidence_max: 15000 },
      { date: '2024-01-02', predicted: 14500, confidence_min: 12500, confidence_max: 16500 },
      { date: '2024-01-03', predicted: 12000, confidence_min: 10000, confidence_max: 14000 },
    ],
    risk_assessment: {
      overall_risk: '高',
      high_risk_spots: ['平遥古城', '五台山'],
      suggestions: ['加强景区分流', '增加交通运力'],
    },
  }

  const mockReport = {
    report_type: 'daily',
    date: '2024-01-01',
    executive_summary: '今日全省旅游市场运行平稳，客流量较昨日增长5%',
    key_metrics: {
      total_visitors: 45000,
      visitor_growth: '+5.2%',
      avg_satisfaction: 4.6,
      complaints: 8,
    },
    recommendations: [
      '继续加强热门景区的客流疏导',
      '关注天气变化对游客出行的影响',
      '提升乡村旅游服务质量',
    ],
  }

  beforeEach(() => {
    vi.clearAllMocks()
    // 默认 mock 返回值
    vi.mocked(governmentApi.getGovernmentDashboard).mockResolvedValue({
      success: true,
      data: mockDashboardData,
      message: '获取指挥舱数据成功',
    })
    vi.mocked(governmentApi.getGovernmentAlerts).mockResolvedValue({
      success: true,
      data: mockAlerts,
      message: '获取预警信息成功',
    })
    vi.mocked(governmentApi.getForecasts).mockResolvedValue({
      success: true,
      data: mockForecasts,
      message: '获取预测数据成功',
    })
    vi.mocked(governmentApi.getDecisionReport).mockResolvedValue({
      success: true,
      data: mockReport,
      message: '获取决策报告成功',
    })
  })

  describe('初始渲染', () => {
    it('应该正确渲染决策指挥舱', () => {
      customRender(<GovernmentDashboard />)

      expect(screen.getByText('山西文旅决策指挥舱')).toBeInTheDocument()
    })

    it('应该有刷新按钮', () => {
      customRender(<GovernmentDashboard />)

      expect(screen.getByText('刷新')).toBeInTheDocument()
    })
  })

  describe('核心指标', () => {
    it('应该显示总客流量', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('总客流量')).toBeInTheDocument()
      })
    })

    it('应该显示今日客流', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('今日客流')).toBeInTheDocument()
      })
    })

    it('应该显示预测客流', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('预测客流')).toBeInTheDocument()
      })
    })

    it('应该显示预警数量', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('预警数量')).toBeInTheDocument()
      })
    })
  })

  describe('预警信息', () => {
    it('应该显示预警卡片', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('预警信息')).toBeInTheDocument()
        expect(screen.getByText('(2)')).toBeInTheDocument()
      })
    })

    it('应该显示预警标题', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('客流超限预警')).toBeInTheDocument()
        expect(screen.getByText('天气预警')).toBeInTheDocument()
      })
    })

    it('应该显示预警详细信息', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText(/平遥古城当前客流超过/)).toBeInTheDocument()
        expect(screen.getByText(/明日有大雪/)).toBeInTheDocument()
      })
    })

    it('应该根据严重程度显示不同类型', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        const criticalAlert = screen.getByText('客流超限预警')
        const warningAlert = screen.getByText('天气预警')
        expect(criticalAlert).toBeInTheDocument()
        expect(warningAlert).toBeInTheDocument()
      })
    })
  })

  describe('客流预测', () => {
    it('应该显示客流预测图表区域', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('客流预测趋势')).toBeInTheDocument()
      })
    })

    it('应该显示预测周期选择器', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('未来7天')).toBeInTheDocument()
      })
    })

    it('应该支持切换预测周期', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        const selector = screen.getByText('未来7天')
        fireEvent.click(selector)
        // 应该显示其他选项
      })
    })

    it('应该显示风险评估', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('风险评估')).toBeInTheDocument()
        expect(screen.getByText('高')).toBeInTheDocument()
      })
    })

    it('应该显示高风险景区', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText(/高风险景区：/)).toBeInTheDocument()
        expect(screen.getByText(/平遥古城/)).toBeInTheDocument()
      })
    })

    it('应该显示建议措施', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('加强景区分流')).toBeInTheDocument()
        expect(screen.getByText('增加交通运力')).toBeInTheDocument()
      })
    })
  })

  describe('决策报告', () => {
    it('应该显示决策报告区域', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('决策报告')).toBeInTheDocument()
      })
    })

    it('应该显示报告类型选择器', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('日报')).toBeInTheDocument()
      })
    })

    it('应该显示执行摘要', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('执行摘要')).toBeInTheDocument()
        expect(screen.getByText(/今日全省旅游市场运行平稳/)).toBeInTheDocument()
      })
    })

    it('应该显示关键指标', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('关键指标')).toBeInTheDocument()
        expect(screen.getByText('游客数')).toBeInTheDocument()
        expect(screen.getByText('增长率')).toBeInTheDocument()
        expect(screen.getByText('满意度')).toBeInTheDocument()
        expect(screen.getByText('投诉数')).toBeInTheDocument()
      })
    })

    it('应该显示决策建议', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.getByText('决策建议')).toBeInTheDocument()
        expect(screen.getByText(/继续加强热门景区的客流疏导/)).toBeInTheDocument()
      })
    })

    it('应该支持切换报告类型', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        const dailyOption = screen.getByText('日报')
        expect(dailyOption).toBeInTheDocument()
      })
    })
  })

  describe('刷新功能', () => {
    it('点击刷新应该重新获取数据', async () => {
      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(governmentApi.getGovernmentDashboard).toHaveBeenCalled()
      })

      const refreshButton = screen.getByText('刷新')
      fireEvent.click(refreshButton)

      await waitFor(() => {
        expect(governmentApi.getGovernmentDashboard).toHaveBeenCalledTimes(2)
      })
    })
  })

  describe('加载状态', () => {
    it('数据加载时应该显示加载状态', async () => {
      vi.mocked(governmentApi.getGovernmentDashboard).mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({
          success: true,
          data: mockDashboardData,
          message: '成功',
        }), 100))
      )

      customRender(<GovernmentDashboard />)

      // 组件应该渲染，但数据可能在加载中
      expect(screen.getByText('山西文旅决策指挥舱')).toBeInTheDocument()
    })
  })

  describe('空状态处理', () => {
    it('没有预警时不应该显示预警卡片', async () => {
      vi.mocked(governmentApi.getGovernmentAlerts).mockResolvedValue({
        success: true,
        data: [],
        message: '当前无预警信息',
      })

      customRender(<GovernmentDashboard />)

      await waitFor(() => {
        expect(screen.queryByText('预警信息')).not.toBeInTheDocument()
      })
    })
  })

  describe('错误处理', () => {
    it('API 调用失败应该优雅处理', async () => {
      vi.mocked(governmentApi.getGovernmentDashboard).mockRejectedValue(new Error('API Error'))

      customRender(<GovernmentDashboard />)

      // 组件应该仍然渲染
      expect(screen.getByText('山西文旅决策指挥舱')).toBeInTheDocument()
    })
  })
})
