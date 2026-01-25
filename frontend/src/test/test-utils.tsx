import { render } from '@testing-library/react'
import { ReactElement } from 'react'

// 创建自定义render函数，可添加Provider等
export function renderWithProviders(ui: ReactElement) {
  return render(ui)
}

// 重新导出testing-library工具
export * from '@testing-library/react'
