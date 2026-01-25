/**
 * 游客端API服务
 */
import { request } from './api';
import type { ApiResponse } from './api';
import type { Attraction, ChatRequest, ChatResponse, ItineraryRequest } from '../types';

// 获取景点列表
export const getAttractions = async (params?: {
  city?: string;
  tags?: string;
  limit?: number;
}): Promise<ApiResponse<Attraction[]>> => {
  return request<Attraction[]>({
    method: 'GET',
    url: '/api/v1/tourist/attractions',
    params,
  });
};

// 获取景点详情
export const getAttractionDetail = async (
  id: string
): Promise<ApiResponse<Attraction>> => {
  return request<Attraction>({
    method: 'GET',
    url: `/api/v1/tourist/attractions/${id}`,
  });
};

// 智能对话
export const touristChat = async (
  data: ChatRequest
): Promise<ApiResponse<ChatResponse>> => {
  return request<ChatResponse>({
    method: 'POST',
    url: '/api/v1/tourist/chat',
    data,
  });
};

// 行程规划
export const planItinerary = async (
  data: ItineraryRequest
): Promise<ApiResponse<{ days: number; plans: unknown[]; tips: string[] }>> => {
  return request({
    method: 'POST',
    url: '/api/v1/tourist/plan',
    data,
  });
};

// 个性化推荐
export const getRecommendations = async (params?: {
  preferences?: string;
  limit?: number;
}): Promise<ApiResponse<Attraction[]>> => {
  return request<Attraction[]>({
    method: 'GET',
    url: '/api/v1/tourist/recommendations',
    params,
  });
};

// 获取实时信息
export const getRealtimeInfo = async (): Promise<
  ApiResponse<{
    weather: Record<string, unknown>;
    crowd_level: Record<string, unknown>;
    alerts: unknown[];
  }>
> => {
  return request({
    method: 'GET',
    url: '/api/v1/tourist/realtime',
  });
};
