/**
 * API服务层
 */
import axios from 'axios';
import type { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';

// API基础配置
// 开发环境使用空字符串，通过 Vite proxy；生产环境使用完整URL
const BASE_URL = import.meta.env.MODE === 'development' ? '' : (import.meta.env.VITE_API_BASE_URL || '');

// 创建axios实例
const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 90000, // 增加到90秒，适应LLM API调用时间
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    // 自动添加当前选择的数据源（从localStorage读取，保持与zustand同步）
    const dataSource = localStorage.getItem('dataSource') || 'mock';
    if (config.params) {
      config.params.source = dataSource;
    } else {
      config.params = { source: dataSource };
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    return response.data;
  },
  (error) => {
    // 统一错误处理
    const message = error.response?.data?.message || error.message || '请求失败';
    console.error('API Error:', message);
    return Promise.reject(error);
  }
);

// 通用API响应类型
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  error?: string;
  meta?: {
    data_source?: string;
    timestamp?: string;
  };
}

// API请求封装
export const request = async <T>(
  config: AxiosRequestConfig
): Promise<ApiResponse<T>> => {
  try {
    const response = await apiClient.request<ApiResponse<T>>(config);
    return response;
  } catch (error) {
    throw error;
  }
};

export default apiClient;
