/**
 * 企业端 API 服务测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import * as enterpriseApi from './enterpriseApi'

// Mock API 模块
vi.mock('./api', () => ({
  request: vi.fn()
}))

import { request } from './api'

describe('企业端 API 服务', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('getEnterpriseDashboard', () => {
    it('应该成功获取仪表板数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          total_visitors: 50000,
          today_visitors: 5000,
          forecast_visitors: 6000,
          alert_count: 2,
          revenue: 2500000,
        },
        message: '获取仪表板数据成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getEnterpriseDashboard()

      expect(result.success).toBe(true)
      expect(result.data?.total_visitors).toBe(50000)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/enterprise/dashboard',
      })
    })

    it('应该处理 API 错误响应', async () => {
      const mockResponse = {
        success: false,
        data: null,
        message: '服务器错误'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getEnterpriseDashboard()

      expect(result.success).toBe(false)
      expect(result.data).toBe(null)
    })
  })

  describe('getCustomerAnalytics', () => {
    it('应该成功获取客户分析数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          customer_sources: [
            { region: '华东', percentage: 35 },
            { region: '华北', percentage: 28 },
            { region: '华南', percentage: 22 },
            { region: '其他', percentage: 15 },
          ],
          age_distribution: [
            { range: '18-25', percentage: 15 },
            { range: '26-35', percentage: 35 },
            { range: '36-50', percentage: 30 },
            { range: '50+', percentage: 20 },
          ],
          preferences: [
            { category: '文化古迹', percentage: 40 },
            { category: '自然风光', percentage: 35 },
            { category: '美食体验', percentage: 25 },
          ],
          avg_stay_days: 3.5,
          avg_spend: 1500,
        },
        message: '获取客户分析成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getCustomerAnalytics()

      expect(result.success).toBe(true)
      expect(result.data?.customer_sources).toHaveLength(4)
      expect(result.data?.avg_stay_days).toBe(3.5)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/enterprise/analytics/customers',
      })
    })

    it('应该包含客户来源分布数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          customer_sources: [
            { region: '北京', percentage: 20 },
            { region: '上海', percentage: 18 },
          ],
          age_distribution: [],
          preferences: [],
          avg_stay_days: 2,
          avg_spend: 1000,
        },
        message: '成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getCustomerAnalytics()

      expect(result.data?.customer_sources[0].region).toBe('北京')
    })
  })

  describe('getMarketingAnalysis', () => {
    it('应该成功获取营销分析数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          opportunities: [
            {
              title: '节庆营销活动',
              potential: '高',
              suggestion: '建议在传统节日推出主题套餐',
              expected_roi: '25%'
            },
            {
              title: '社交媒体推广',
              potential: '中',
              suggestion: '加强短视频平台内容投放',
              expected_roi: '18%'
            },
          ],
          channel_performance: [
            { channel: 'OTA平台', conversion: 12.5, trend: '上升' },
            { channel: '官方网站', conversion: 8.3, trend: '稳定' },
            { channel: '微信小程序', conversion: 15.2, trend: '上升' },
          ],
        },
        message: '获取营销分析成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getMarketingAnalysis()

      expect(result.success).toBe(true)
      expect(result.data?.opportunities).toHaveLength(2)
      expect(result.data?.channel_performance).toHaveLength(3)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/enterprise/analysis/marketing',
      })
    })

    it('应该包含营销机会和渠道性能数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          opportunities: [
            { title: '春节促销', potential: '高', suggestion: '提前一个月开始', expected_roi: '30%' }
          ],
          channel_performance: [
            { channel: '线上', conversion: 10, trend: '上升' }
          ],
        },
        message: '成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getMarketingAnalysis()

      expect(result.data?.opportunities[0].title).toBe('春节促销')
      expect(result.data?.channel_performance[0].channel).toBe('线上')
    })
  })

  describe('getOperationsReport', () => {
    it('应该成功获取运营报告', async () => {
      const mockResponse = {
        success: true,
        data: {
          period: '最近7天',
          metrics: {
            total_bookings: 1250,
            total_revenue: 625000,
            avg_daily_revenue: 89286,
            cancellation_rate: 5.2,
          },
          trends: {
            bookings_change: '+12.5%',
            revenue_change: '+15.3%',
          },
        },
        message: '获取运营报告成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getOperationsReport()

      expect(result.success).toBe(true)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/enterprise/reports/operations',
        params: undefined,
      })
    })

    it('应该支持传递查询参数', async () => {
      const mockResponse = {
        success: true,
        data: {},
        message: '成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      await enterpriseApi.getOperationsReport({
        days: 14,
        format_type: 'detailed'
      })

      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/enterprise/reports/operations',
        params: { days: 14, format_type: 'detailed' },
      })
    })

    it('应该支持自定义天数参数', async () => {
      const mockResponse = {
        success: true,
        data: {},
        message: '成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      await enterpriseApi.getOperationsReport({ days: 30 })

      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/enterprise/reports/operations',
        params: { days: 30 },
      })
    })
  })

  describe('getEnterpriseAlerts', () => {
    it('应该成功获取预警信息', async () => {
      const mockResponse = {
        success: true,
        data: [
          {
            id: 'alert-1',
            level: 'warning',
            title: '预订量下降',
            message: '近3天预订量较上周下降15%',
            timestamp: '2024-01-01T10:00:00Z',
          },
          {
            id: 'alert-2',
            level: 'info',
            title: '新用户增长',
            message: '本周新用户注册量增长20%',
            timestamp: '2024-01-01T14:00:00Z',
          },
        ],
        message: '获取预警信息成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getEnterpriseAlerts()

      expect(result.success).toBe(true)
      expect(result.data).toHaveLength(2)
      expect(result.data?.[0].level).toBe('warning')
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/enterprise/alerts',
      })
    })

    it('应该处理空预警列表', async () => {
      const mockResponse = {
        success: true,
        data: [],
        message: '当前无预警信息'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await enterpriseApi.getEnterpriseAlerts()

      expect(result.success).toBe(true)
      expect(result.data).toEqual([])
    })
  })
})
