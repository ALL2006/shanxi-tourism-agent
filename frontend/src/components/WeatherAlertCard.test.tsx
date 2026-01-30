/**
 * 天气预警卡片组件测试
 */
import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import WeatherAlertCard from './WeatherAlertCard'
import { mockWeatherAlerts, emptyWeatherAlerts } from '../test/mocks/data'

describe('WeatherAlertCard', () => {
  describe('空状态', () => {
    it('应该在无预警时显示成功提示', () => {
      render(<WeatherAlertCard alerts={emptyWeatherAlerts} />)

      expect(screen.getByText('当前无预警')).toBeInTheDocument()
      expect(screen.getByText('天气状况良好，适宜出行')).toBeInTheDocument()
    })

    it('应该在传入空数组时显示成功提示', () => {
      render(<WeatherAlertCard alerts={[]} />)

      expect(screen.getByText('当前无预警')).toBeInTheDocument()
    })

    it('应该在传入undefined时显示成功提示', () => {
      render(<WeatherAlertCard alerts={undefined as unknown as []} />)

      expect(screen.getByText('当前无预警')).toBeInTheDocument()
    })
  })

  describe('预警列表渲染', () => {
    it('应该正确渲染单个预警', () => {
      const singleAlert = [mockWeatherAlerts[0]]
      render(<WeatherAlertCard alerts={singleAlert} />)

      expect(screen.getByText('暴雨黄色预警')).toBeInTheDocument()
      expect(screen.getByText(/暴雨/)).toBeInTheDocument()
    })

    it('应该正确渲染多个预警', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      expect(screen.getByText('暴雨黄色预警')).toBeInTheDocument()
      expect(screen.getByText('天气提示')).toBeInTheDocument()
    })

    it('应该显示预警消息', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      const alert = mockWeatherAlerts[0]
      expect(screen.getByText(/预计未来24小时内/)).toBeInTheDocument()
    })
  })

  describe('严重程度样式', () => {
    it('应该为warning级别显示正确的标签', () => {
      const warningAlert = [mockWeatherAlerts[0]] // severity: 'warning'
      render(<WeatherAlertCard alerts={warningAlert} />)

      expect(screen.getByText('警告')).toBeInTheDocument()
    })

    it('应该为info级别显示正确的标签', () => {
      const infoAlert = [mockWeatherAlerts[1]] // severity: 'info'
      render(<WeatherAlertCard alerts={infoAlert} />)

      expect(screen.getByText('提示')).toBeInTheDocument()
    })

    it('应该根据严重程度显示不同颜色的标签', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      // 警告级别应该有警告标签
      const warningTags = screen.getAllByText('警告')
      expect(warningTags.length).toBeGreaterThan(0)

      // 提示级别应该有提示标签
      const infoTags = screen.getAllByText('提示')
      expect(infoTags.length).toBeGreaterThan(0)
    })
  })

  describe('预警类别标签', () => {
    it('应该显示正确的类别标签', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      // weather_severe 应该显示为 "恶劣天气"
      expect(screen.getByText('恶劣天气')).toBeInTheDocument()
    })

    it('应该处理未知类别', () => {
      const unknownCategoryAlert = [
        {
          ...mockWeatherAlerts[0],
          category: 'unknown_category',
        },
      ]
      render(<WeatherAlertCard alerts={unknownCategoryAlert} />)

      // 未知类别应该显示原始字符串
      expect(screen.getByText('unknown_category')).toBeInTheDocument()
    })
  })

  describe('受影响城市', () => {
    it('应该显示受影响的城市列表', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      expect(screen.getByText('太原')).toBeInTheDocument()
      expect(screen.getByText('晋中')).toBeInTheDocument()
      expect(screen.getByText('阳泉')).toBeInTheDocument()
    })

    it('应该显示"影响区域"标签', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      expect(screen.getByText('影响区域:')).toBeInTheDocument()
    })

    it('应该为所有城市显示蓝色标签', () => {
      const { container } = render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      // 检查城市标签是否存在
      const cityTags = container.querySelectorAll('.ant-tag-blue')
      expect(cityTags.length).toBeGreaterThan(0)
    })
  })

  describe('旅游影响', () => {
    it('应该显示旅游影响信息', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      expect(screen.getByText('旅游影响:')).toBeInTheDocument()
    })

    it('应该显示具体的旅游影响描述', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      expect(screen.getByText(/山区景区可能关闭/)).toBeInTheDocument()
    })
  })

  describe('可执行建议', () => {
    it('应该显示"建议"标题', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      expect(screen.getByText('建议:')).toBeInTheDocument()
    })

    it('应该显示所有建议条目', () => {
      render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      const alert = mockWeatherAlerts[0]
      alert.actionable_advice.forEach((advice) => {
        expect(screen.getByText(advice)).toBeInTheDocument()
      })
    })

    it('应该正确渲染建议列表', () => {
      const { container } = render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      // 检查列表项是否存在
      const listItems = container.querySelectorAll('li')
      expect(listItems.length).toBeGreaterThan(0)
    })
  })

  describe('图标显示', () => {
    it('应该显示预警图标', () => {
      const { container } = render(<WeatherAlertCard alerts={mockWeatherAlerts} />)

      // 检查图标元素是否存在
      const icons = container.querySelectorAll('.anticon')
      expect(icons.length).toBeGreaterThan(0)
    })
  })
})
