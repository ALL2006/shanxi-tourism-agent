/**
 * 政府端 API 服务测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import * as governmentApi from './governmentApi'

// Mock API 模块
vi.mock('./api', () => ({
  request: vi.fn()
}))

import { request } from './api'

describe('政府端 API 服务', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('getGovernmentDashboard', () => {
    it('应该成功获取指挥舱数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          total_visitors: 150000,
          today_visitors: 12000,
          forecast_visitors: 15000,
          alert_count: 3,
          revenue: 7500000,
        },
        message: '获取指挥舱数据成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getGovernmentDashboard()

      expect(result.success).toBe(true)
      expect(result.data?.total_visitors).toBe(150000)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/dashboard',
      })
    })

    it('应该处理 API 错误响应', async () => {
      const mockResponse = {
        success: false,
        data: null,
        message: '服务器错误'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getGovernmentDashboard()

      expect(result.success).toBe(false)
      expect(result.data).toBe(null)
    })
  })

  describe('getHeatmapData', () => {
    it('应该成功获取热力图数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          city_level: [
            { lon: 112.55, lat: 37.87, value: 8500, city: '太原' },
            { lon: 112.19, lat: 37.54, value: 6200, city: '晋中' },
          ],
          spot_level: [
            { lon: 112.19, lat: 37.16, value: 4500, name: '平遥古城' },
            { lon: 113.31, lat: 40.05, value: 3800, name: '云冈石窟' },
          ],
        },
        message: '获取热力图数据成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getHeatmapData()

      expect(result.success).toBe(true)
      expect(result.data?.city_level).toHaveLength(2)
      expect(result.data?.spot_level).toHaveLength(2)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/heatmap',
      })
    })
  })

  describe('getForecasts', () => {
    it('应该成功获取客流预测数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          daily_forecast: [
            { date: '2024-01-01', predicted: 13000, confidence_min: 11000, confidence_max: 15000 },
            { date: '2024-01-02', predicted: 14500, confidence_min: 12500, confidence_max: 16500 },
            { date: '2024-01-03', predicted: 12000, confidence_min: 10000, confidence_max: 14000 },
          ],
          risk_assessment: {
            overall_risk: '中',
            high_risk_spots: ['平遥古城', '五台山'],
            suggestions: ['加强景区分流', '增加交通运力'],
          },
        },
        message: '获取预测数据成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getForecasts()

      expect(result.success).toBe(true)
      expect(result.data?.daily_forecast).toHaveLength(3)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/forecasts',
        params: undefined,
      })
    })

    it('应该支持传递天数参数', async () => {
      const mockResponse = {
        success: true,
        data: { daily_forecast: [] },
        message: '成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      await governmentApi.getForecasts({ days: 14 })

      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/forecasts',
        params: { days: 14 },
      })
    })
  })

  describe('getRegionalAnalysis', () => {
    it('应该成功获取区域分析数据', async () => {
      const mockResponse = {
        success: true,
        data: {
          regions: [
            {
              name: '太原',
              visitors: 35000,
              revenue: 1750000,
              growth: '+12.5%',
              attractions: ['晋祠', '双塔寺'],
            },
            {
              name: '大同',
              visitors: 28000,
              revenue: 1400000,
              growth: '+18.3%',
              attractions: ['云冈石窟', '悬空寺'],
            },
          ],
        },
        message: '获取区域分析成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getRegionalAnalysis()

      expect(result.success).toBe(true)
      expect(result.data?.regions).toHaveLength(2)
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/analysis/regional',
      })
    })
  })

  describe('getGovernmentAlerts', () => {
    it('应该成功获取预警信息', async () => {
      const mockResponse = {
        success: true,
        data: [
          {
            id: 'alert-1',
            level: 'critical',
            title: '客流超限预警',
            message: '平遥古城当前客流超过最大承载量的90%',
            impact: '可能出现拥堵和安全风险',
            suggestion: '建议启动限流措施',
            timestamp: '2024-01-01T12:00:00Z',
          },
          {
            id: 'alert-2',
            level: 'warning',
            title: '天气预警',
            message: '明日有大雪，部分景区可能关闭',
            impact: '影响游客出行计划',
            suggestion: '建议提前发布通知并安排退改',
            timestamp: '2024-01-01T08:00:00Z',
          },
        ],
        message: '获取预警信息成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getGovernmentAlerts()

      expect(result.success).toBe(true)
      expect(result.data).toHaveLength(2)
      expect(result.data?.[0].level).toBe('critical')
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/alerts',
      })
    })

    it('应该处理空预警列表', async () => {
      const mockResponse = {
        success: true,
        data: [],
        message: '当前无预警信息'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getGovernmentAlerts()

      expect(result.success).toBe(true)
      expect(result.data).toEqual([])
    })
  })

  describe('getDecisionReport', () => {
    it('应该成功获取决策报告', async () => {
      const mockResponse = {
        success: true,
        data: {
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
        },
        message: '获取决策报告成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await governmentApi.getDecisionReport()

      expect(result.success).toBe(true)
      expect(result.data?.executive_summary).toBeTruthy()
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/reports/decision',
        params: undefined,
      })
    })

    it('应该支持传递报告类型参数', async () => {
      const mockResponse = {
        success: true,
        data: {},
        message: '成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      await governmentApi.getDecisionReport({ report_type: 'weekly' })

      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/reports/decision',
        params: { report_type: 'weekly' },
      })
    })

    it('应该支持传递日期参数', async () => {
      const mockResponse = {
        success: true,
        data: {},
        message: '成功'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      await governmentApi.getDecisionReport({
        report_type: 'daily',
        date: '2024-01-15'
      })

      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/government/reports/decision',
        params: { report_type: 'daily', date: '2024-01-15' },
      })
    })
  })

  describe('3D 可视化 API', () => {
    describe('get3DHeatmapData', () => {
      it('应该成功获取 3D 热力图数据', async () => {
        const mockResponse = {
          success: true,
          data: {
            points: [
              { x: 100, y: 50, z: 0, value: 8500 },
              { x: 120, y: 60, z: 0, value: 6200 },
            ],
            metadata: {
              max_value: 10000,
              min_value: 1000,
            },
          },
          message: '获取 3D 热力图数据成功'
        }

        vi.mocked(request).mockResolvedValue(mockResponse)

        const result = await governmentApi.get3DHeatmapData()

        expect(result.success).toBe(true)
        expect(request).toHaveBeenCalledWith({
          method: 'GET',
          url: '/api/v1/government/heatmap-3d',
          params: undefined,
        })
      })

      it('应该支持传递日期和级别参数', async () => {
        const mockResponse = {
          success: true,
          data: {},
          message: '成功'
        }

        vi.mocked(request).mockResolvedValue(mockResponse)

        await governmentApi.get3DHeatmapData({
          date: '2024-01-01',
          level: 'city'
        })

        expect(request).toHaveBeenCalledWith({
          method: 'GET',
          url: '/api/v1/government/heatmap-3d',
          params: { date: '2024-01-01', level: 'city' },
        })
      })
    })

    describe('getHeatmapTimeSeries', () => {
      it('应该成功获取热力图时间序列数据', async () => {
        const mockResponse = {
          success: true,
          data: {
            time_slices: [
              {
                timestamp: '2024-01-01T00:00:00Z',
                index: 0,
                heatmapData: []
              },
              {
                timestamp: '2024-01-01T01:00:00Z',
                index: 1,
                heatmapData: []
              },
            ],
          },
          message: '获取时间序列数据成功'
        }

        vi.mocked(request).mockResolvedValue(mockResponse)

        const result = await governmentApi.getHeatmapTimeSeries({
          start_date: '2024-01-01',
          end_date: '2024-01-31',
          interval: 'day'
        })

        expect(result.success).toBe(true)
        expect(request).toHaveBeenCalledWith({
          method: 'GET',
          url: '/api/v1/government/heatmap-timeseries',
          params: { start_date: '2024-01-01', end_date: '2024-01-31', interval: 'day' },
        })
      })
    })

    describe('getWebSocketStats', () => {
      it('应该成功获取 WebSocket 连接统计', async () => {
        const mockResponse = {
          success: true,
          data: {
            active_connections: 15,
            total_messages_sent: 4500,
            total_messages_received: 120,
            avg_message_frequency: 5, // 秒
          },
          message: '获取 WebSocket 统计成功'
        }

        vi.mocked(request).mockResolvedValue(mockResponse)

        const result = await governmentApi.getWebSocketStats()

        expect(result.success).toBe(true)
        expect(result.data?.active_connections).toBe(15)
        expect(request).toHaveBeenCalledWith({
          method: 'GET',
          url: '/api/v1/ws/stats',
        })
      })
    })
  })
})
