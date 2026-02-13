import React, { StrictMode, Component, ReactNode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import './i18n/config' // 导入i18n配置
import App from './App.tsx'

// 错误边界
class ErrorBoundary extends Component<
  { children: ReactNode },
  { hasError: boolean; error: Error | null }
> {
  constructor(props: { children: ReactNode }) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          height: '100vh',
          fontFamily: 'system-ui, sans-serif',
          backgroundColor: '#f5f5f5'
        }}>
          <h1 style={{ color: '#ff4d4f' }}>出错了</h1>
          <p style={{ color: '#666', marginBottom: 16 }}>
            应用程序遇到了错误
          </p>
          <details style={{
            backgroundColor: '#fff',
            padding: 16,
            borderRadius: 4,
            maxWidth: 600,
            width: '100%'
          }}>
            <summary style={{ cursor: 'pointer', marginBottom: 8 }}>
              错误详情
            </summary>
            <pre style={{
              overflow: 'auto',
              backgroundColor: '#f6f6f6',
              padding: 12,
              borderRadius: 4,
              fontSize: 12
            }}>
              {this.state.error?.toString()}
            </pre>
          </details>
          <button
            onClick={() => window.location.reload()}
            style={{
              marginTop: 16,
              padding: '8px 16px',
              backgroundColor: '#1890ff',
              color: '#fff',
              border: 'none',
              borderRadius: 4,
              cursor: 'pointer'
            }}
          >
            刷新页面
          </button>
        </div>
      )
    }

    return this.props.children
  }
}

const rootElement = document.getElementById('root')
if (!rootElement) {
  throw new Error('Root element not found!')
}

const root = createRoot(rootElement)
root.render(
  <StrictMode>
    <ErrorBoundary>
      <App />
    </ErrorBoundary>
  </StrictMode>,
)
