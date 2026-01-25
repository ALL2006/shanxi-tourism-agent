/**
 * 游客端API服务测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import * as touristApi from './touristApi'

// Mock API模块
vi.mock('./api', () => ({
  request: vi.fn()
}))

import { request } from './api'

describe('游客端API服务', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('getAttractions', () => {
    it('应该成功获取景点列表', async () => {
      const mockResponse = {
        success: true,
        data: [
          {
            id: 'pingyao',
            name: '平遥古城',
            city: '晋中',
            description: '世界文化遗产',
            rating: 4.8,
            tags: ['古建筑', '世界遗产']
          }
        ],
        message: '获取到1个景点'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await touristApi.getAttractions()

      expect(result.success).toBe(true)
      expect(result.data).toHaveLength(1)
      expect(result.data?.[0].name).toBe('平遥古城')
      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/tourist/attractions',
        params: undefined
      })
    })

    it('应该支持城市筛选', async () => {
      const mockResponse = {
        success: true,
        data: [],
        message: '获取到0个景点'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      await touristApi.getAttractions({ city: '太原', limit: 10 })

      expect(request).toHaveBeenCalledWith({
        method: 'GET',
        url: '/api/v1/tourist/attractions',
        params: { city: '太原', limit: 10 }
      })
    })
  })

  describe('touristChat', () => {
    it('应该成功发送聊天消息', async () => {
      const mockResponse = {
        success: true,
        data: {
          reply: '您好！我可以帮您规划行程',
          suggestions: ['推荐景点', '规划行程']
        }
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await touristApi.touristChat({
        message: '帮我规划行程',
        role: 'tourist'
      })

      expect(result.success).toBe(true)
      expect(result.data?.reply).toContain('规划行程')
    })
  })

  describe('planItinerary', () => {
    it('应该成功生成行程规划', async () => {
      const mockResponse = {
        success: true,
        data: {
          days: 3,
          plans: [
            { day: 1, city: '太原', attractions: ['晋祠'] },
            { day: 2, city: '晋中', attractions: ['平遥古城'] },
            { day: 3, city: '大同', attractions: ['云冈石窟'] }
          ],
          tips: ['建议提前预订']
        }
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await touristApi.planItinerary({
        days: 3,
        start_city: '太原',
        preferences: ['古建筑']
      })

      expect(result.success).toBe(true)
      expect(result.data?.days).toBe(3)
      expect(result.data?.plans).toHaveLength(3)
    })
  })

  describe('getRecommendations', () => {
    it('应该成功获取推荐景点', async () => {
      const mockResponse = {
        success: true,
        data: [
          { id: 'wutaishan', name: '五台山', rating: 4.9 }
        ],
        message: '为您推荐1个景点'
      }

      vi.mocked(request).mockResolvedValue(mockResponse)

      const result = await touristApi.getRecommendations({
        preferences: '佛教',
        limit: 5
      })

      expect(result.success).toBe(true)
      expect(result.data).toHaveLength(1)
    })
  })
})
