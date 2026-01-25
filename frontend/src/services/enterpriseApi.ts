/**
 * 企业端API服务
 */
import { request } from './api';
import type { ApiResponse } from './api';
import type { DashboardStats, Alert } from '../types';

// 获取仪表板数据
export const getEnterpriseDashboard = async (): Promise<ApiResponse<DashboardStats>> => {
  return request<DashboardStats>({
    method: 'GET',
    url: '/api/v1/enterprise/dashboard',
  });
};

// 获取客户分析
export const getCustomerAnalytics = async (): Promise<
  ApiResponse<{
    customer_sources: Array<{ region: string; percentage: number }>;
    age_distribution: Array<{ range: string; percentage: number }>;
    preferences: Array<{ category: string; percentage: number }>;
    avg_stay_days: number;
    avg_spend: number;
  }>
> => {
  return request({
    method: 'GET',
    url: '/api/v1/enterprise/analytics/customers',
  });
};

// 获取营销分析
export const getMarketingAnalysis = async (): Promise<
  ApiResponse<{
    opportunities: Array<{
      title: string;
      potential: string;
      suggestion: string;
      expected_roi: string;
    }>;
    channel_performance: Array<{
      channel: string;
      conversion: number;
      trend: string;
    }>;
  }>
> => {
  return request({
    method: 'GET',
    url: '/api/v1/enterprise/analysis/marketing',
  });
};

// 获取运营报告
export const getOperationsReport = async (params?: {
  days?: number;
  format_type?: string;
}): Promise<ApiResponse<Record<string, unknown>>> => {
  return request({
    method: 'GET',
    url: '/api/v1/enterprise/reports/operations',
    params,
  });
};

// 获取预警信息
export const getEnterpriseAlerts = async (): Promise<ApiResponse<Alert[]>> => {
  return request<Alert[]>({
    method: 'GET',
    url: '/api/v1/enterprise/alerts',
  });
};
