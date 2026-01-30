import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react({
      // 使用新的 JSX 转换，不需要在文件中导入 React
      jsxImportSource: 'react',
      babel: {
        plugins: []
      }
    })
  ],
  server: {
    port: 5178,
    proxy: {
      '/api': {
        // 使用环境变量配置后端地址，默认8000
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
    },
  },
  optimizeDeps: {
    include: ['react', 'react-dom']
  }
})
