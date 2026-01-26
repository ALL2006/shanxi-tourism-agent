/**
 * 游客端API服务
 */
import { request } from './api';
import type { ApiResponse } from './api';
import type {
  Attraction, ChatRequest, ChatResponse, ItineraryRequest,
  Hotel, HotelDetail, HotelSearchParams, BookingParams, BookingResult, AvailabilityResult
} from '../types';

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

// ========== 酒店预订API ==========

// 搜索酒店
export const getHotels = async (
  params?: HotelSearchParams
): Promise<ApiResponse<Hotel[]>> => {
  return request<Hotel[]>({
    method: 'GET',
    url: '/api/v1/tourist/hotels',
    params,
  });
};

// 获取酒店详情
export const getHotelDetail = async (
  id: string
): Promise<ApiResponse<HotelDetail>> => {
  return request<HotelDetail>({
    method: 'GET',
    url: `/api/v1/tourist/hotels/${id}`,
  });
};

// 检查酒店可用性
export const checkHotelAvailability = async (
  id: string,
  params: {
    check_in: string;
    check_out: string;
    guests?: number;
  }
): Promise<ApiResponse<AvailabilityResult>> => {
  return request<AvailabilityResult>({
    method: 'POST',
    url: `/api/v1/tourist/hotels/${id}/check`,
    params,
  });
};

// 预订酒店
export const bookHotel = async (
  id: string,
  data: BookingParams
): Promise<ApiResponse<BookingResult>> => {
  return request<BookingResult>({
    method: 'POST',
    url: `/api/v1/tourist/hotels/${id}/book`,
    data,
  });
};
