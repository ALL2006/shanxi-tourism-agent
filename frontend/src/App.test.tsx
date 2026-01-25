/**
 * App组件测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from './test/test-utils'
import App from './App'

// Mock路由组件
vi.mock('./pages/tourist', () => ({
  default: () => <div data-testid="tourist-page">游客端页面</div>
}))
vi.mock('./pages/enterprise', () => ({
  default: () => <div data-testid="enterprise-page">企业端页面</div>
}))
vi.mock('./pages/government', () => ({
  default: () => <div data-testid="government-page">政府端页面</div>
}))

describe('App组件', () => {
  beforeEach(() => {
    // 重置store状态
    vi.clearAllMocks()
  })

  it('应该正确渲染主应用结构', () => {
    render(<App />)

    // 检查侧边栏标题
    expect(screen.getByText('山西文旅智能体')).toBeInTheDocument()
  })

  it('应该显示游客端菜单项', () => {
    render(<App />)

    expect(screen.getByText('游客端')).toBeInTheDocument()
    expect(screen.getByText('企业端')).toBeInTheDocument()
    expect(screen.getByText('政府端')).toBeInTheDocument()
  })

  it('应该默认显示游客端页面', () => {
    render(<App />)

    expect(screen.getByTestId('tourist-page')).toBeInTheDocument()
    expect(screen.getByText('游客智能助手')).toBeInTheDocument()
  })

  it('应该支持切换到企业端', () => {
    render(<App />)

    // 点击企业端菜单
    const enterpriseMenu = screen.getByText('企业端')
    fireEvent.click(enterpriseMenu)

    // 检查标题和页面变化
    expect(screen.getByText('企业经营分析')).toBeInTheDocument()
    expect(screen.getByTestId('enterprise-page')).toBeInTheDocument()
  })

  it('应该支持切换到政府端', () => {
    render(<App />)

    // 点击政府端菜单
    const governmentMenu = screen.getByText('政府端')
    fireEvent.click(governmentMenu)

    // 检查标题和页面变化
    expect(screen.getByText('政府决策指挥舱')).toBeInTheDocument()
    expect(screen.getByTestId('government-page')).toBeInTheDocument()
  })

  it('应该支持侧边栏折叠', () => {
    render(<App />)

    // 点击折叠按钮
    const toggleButton = screen.getByRole('button')
    fireEvent.click(toggleButton)

    // 检查标题是否变为简短版本（这需要根据实际实现调整）
    expect(screen.getByText('文旅')).toBeInTheDocument()
  })
})
