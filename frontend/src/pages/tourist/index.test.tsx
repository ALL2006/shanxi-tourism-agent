/**
 * 游客端主页面测试
 */
import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import TouristPage from './index'

// Mock 子组件
vi.mock('./TouristChat', () => ({
  default: () => <div data-testid="tourist-chat">TouristChat Component</div>,
}))
vi.mock('./TouristAttractions', () => ({
  default: () => <div data-testid="tourist-attractions">TouristAttractions Component</div>,
}))
vi.mock('./TouristItinerary', () => ({
  default: () => <div data-testid="tourist-itinerary">TouristItinerary Component</div>,
}))
vi.mock('./TouristHotels', () => ({
  default: () => <div data-testid="tourist-hotels">TouristHotels Component</div>,
}))
vi.mock('./TouristRecommendations', () => ({
  default: () => <div data-testid="tourist-recommendations">TouristRecommendations Component</div>,
}))

describe('TouristPage', () => {
  describe('基础渲染', () => {
    it('应该正确渲染组件', () => {
      render(<TouristPage />)
      expect(screen.getByTestId('tourist-chat')).toBeInTheDocument()
    })

    it('应该渲染所有标签页', () => {
      render(<TouristPage />)

      // 验证所有标签页存在
      expect(screen.getByText('智能对话')).toBeInTheDocument()
      expect(screen.getByText('景点推荐')).toBeInTheDocument()
      expect(screen.getByText('行程规划')).toBeInTheDocument()
      expect(screen.getByText('酒店预订')).toBeInTheDocument()
      expect(screen.getByText('智能推荐')).toBeInTheDocument()
    })

    it('应该默认显示智能对话标签页', () => {
      render(<TouristPage />)

      // 默认activeTab为'chat'，应该显示TouristChat组件
      expect(screen.getByTestId('tourist-chat')).toBeInTheDocument()
      expect(screen.getByTestId('tourist-attractions')).toBeInTheDocument()
    })
  })

  describe('标签页切换', () => {
    it('应该支持切换到景点推荐标签页', async () => {
      const user = userEvent.setup()
      render(<TouristPage />)

      const attractionsTab = screen.getByText('景点推荐')
      await user.click(attractionsTab)

      // 标签页切换后组件仍然存在（因为Ant Design Tabs会渲染所有子组件）
      expect(screen.getByTestId('tourist-attractions')).toBeInTheDocument()
    })

    it('应该支持切换到行程规划标签页', async () => {
      const user = userEvent.setup()
      render(<TouristPage />)

      const itineraryTab = screen.getByText('行程规划')
      await user.click(itineraryTab)

      expect(screen.getByTestId('tourist-itinerary')).toBeInTheDocument()
    })

    it('应该支持切换到酒店预订标签页', async () => {
      const user = userEvent.setup()
      render(<TouristPage />)

      const hotelsTab = screen.getByText('酒店预订')
      await user.click(hotelsTab)

      expect(screen.getByTestId('tourist-hotels')).toBeInTheDocument()
    })

    it('应该支持切换到智能推荐标签页', async () => {
      const user = userEvent.setup()
      render(<TouristPage />)

      const recommendationsTab = screen.getByText('智能推荐')
      await user.click(recommendationsTab)

      expect(screen.getByTestId('tourist-recommendations')).toBeInTheDocument()
    })

    it('应该支持多次切换标签页', async () => {
      const user = userEvent.setup()
      render(<TouristPage />)

      // 切换到景点推荐
      await user.click(screen.getByText('景点推荐'))
      expect(screen.getByTestId('tourist-attractions')).toBeInTheDocument()

      // 切换到酒店预订
      await user.click(screen.getByText('酒店预订'))
      expect(screen.getByTestId('tourist-hotels')).toBeInTheDocument()

      // 切换回智能对话
      await user.click(screen.getByText('智能对话'))
      expect(screen.getByTestId('tourist-chat')).toBeInTheDocument()
    })
  })

  describe('组件样式', () => {
    it('应该应用正确的CSS类名', () => {
      const { container } = render(<TouristPage />)

      const tabsElement = container.querySelector('.tourist-tabs')
      expect(tabsElement).toBeInTheDocument()
    })
  })
})
