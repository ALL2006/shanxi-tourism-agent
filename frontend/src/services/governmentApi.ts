/**
 * 政府端API服务
 */
import { request } from './api';
import type { ApiResponse } from './api';
import type { DashboardStats, HeatmapPoint, Alert } from '../types';

// 获取指挥舱数据
export const getGovernmentDashboard = async (): Promise<ApiResponse<DashboardStats>> => {
  return request<DashboardStats>({
    method: 'GET',
    url: '/api/v1/government/dashboard',
  });
};

// 获取热力图数据
export const getHeatmapData = async (): Promise<
  ApiResponse<{
    city_level: HeatmapPoint[];
    spot_level: HeatmapPoint[];
  }>
> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/heatmap',
  });
};

// 获取客流预测
export const getForecasts = async (params?: {
  days?: number;
}): Promise<ApiResponse<Record<string, unknown>>> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/forecasts',
    params,
  });
};

// 获取区域分析
export const getRegionalAnalysis = async (): Promise<ApiResponse<Record<string, unknown>>> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/analysis/regional',
  });
};

// 获取预警信息
export const getGovernmentAlerts = async (): Promise<ApiResponse<Alert[]>> => {
  return request<Alert[]>({
    method: 'GET',
    url: '/api/v1/government/alerts',
  });
};

// 获取决策报告
export const getDecisionReport = async (params?: {
  report_type?: string;
  date?: string;
}): Promise<ApiResponse<Record<string, unknown>>> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/reports/decision',
    params,
  });
};
