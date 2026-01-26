/**
 * 类型定义
 */
import type { ReactNode } from 'react';

// 景点类型
export interface Attraction {
  id: string;
  name: string;
  city: string;
  description: string;
  rating: number;
  tags: string[];
  image_url?: string;
}

// 聊天请求
export interface ChatRequest {
  message: string;
  role: 'tourist' | 'enterprise' | 'government';
  session_id?: string;
}

// 聊天响应
export interface ChatResponse {
  reply: string;
  suggestions: string[];
  data?: Record<string, unknown>;
}

// 聊天消息
export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  suggestions?: string[];
}

// 行程规划请求
export interface ItineraryRequest {
  days: number;
  preferences: string[];
  start_city: string;
}

// 行程计划
export interface ItineraryPlan {
  days: number;
  overview?: string;
  plans: Array<{
    day: number;
    city: string;
    route?: string;
    morning: {
      attraction: string;
      description: string;
      duration: string;
      tips?: string;
    };
    lunch: {
      restaurant: string;
      specialty: string;
    };
    afternoon: {
      attraction: string;
      description: string;
      duration: string;
      tips?: string;
    };
    dinner: {
      restaurant: string;
      specialty: string;
    };
    accommodation: {
      area: string;
      type: string;
      price_range: string;
    };
    transportation: {
      method: string;
      distance: string;
      time: string;
    };
  }>;
  tips: string[];
  budget?: {
    tickets: string;
    accommodation: string;
    dining: string;
    transportation: string;
  };
}

// 仪表板统计
export interface DashboardStats {
  total_visitors: number;
  today_visitors: number;
  forecast_visitors: number;
  alert_count: number;
  popular_spots: Array<{
    name: string;
    visitors: number;
    trend: string;
  }>;
}

// 热力图数据点
export interface HeatmapPoint {
  lat: number;
  lon: number;
  value: number;
  name?: string;
  level?: string;
}

// 预警信息
export interface Alert {
  level: 'critical' | 'warning' | 'info';
  title: string;
  message: string;
  suggestion?: string;
  time: string;
}

// 用户角色
export type UserRole = 'tourist' | 'enterprise' | 'government';

// 路由配置
export interface RouteConfig {
  path: string;
  element: ReactNode;
  title: string;
  icon?: string;
}

// 酒店类型
export interface Hotel {
  id: string;
  name: string;
  city: string;
  district: string;
  address: string;
  star_rating: number;
  hotel_type: string;
  description: string;
  price_per_night: number;
  price_range: string;
  amenities: string[];
  room_types: Array<{
    type: string;
    price: number;
    area: string;
  }>;
  check_in_time: string;
  check_out_time: string;
  rating: number;
  review_count: number;
  cleanliness?: number;
  service?: number;
  location_score?: number;
  image_url: string;
  images?: string[];
  phone: string;
  tags: string[];
  recommendation?: string;
  distance_to_attraction?: number;
}

// 酒店详情
export interface HotelDetail extends Hotel {
  nearby_attractions?: Array<{
    name: string;
    distance: string;
    driving_time?: string;
  }>;
  policies?: {
    check_in_policy: string;
    check_out_policy: string;
    cancellation_policy: string;
    payment_policy: string;
  };
  reviews?: Array<{
    user: string;
    rating: number;
    date: string;
    content: string;
  }>;
}

// 酒店搜索参数
export interface HotelSearchParams {
  city?: string;
  check_in?: string;
  check_out?: string;
  guests?: number;
  price_min?: number;
  price_max?: number;
  hotel_type?: string;
  limit?: number;
}

// 预订参数
export interface BookingParams {
  check_in: string;
  check_out: string;
  guest_name: string;
  guest_phone: string;
  room_type: string;
  guests?: number;
  special_requests?: string;
}

// 预订结果
export interface BookingResult {
  success: boolean;
  booking_id?: string;
  hotel_name?: string;
  hotel_address?: string;
  hotel_phone?: string;
  room_type?: string;
  check_in?: string;
  check_out?: string;
  nights?: number;
  guest_name?: string;
  guest_phone?: string;
  total_price?: number;
  status?: string;
  message?: string;
  booking_time?: string;
  special_requests?: string;
}

// 可用性检查结果
export interface AvailabilityResult {
  available: boolean;
  hotel_id?: string;
  hotel_name?: string;
  check_in?: string;
  check_out?: string;
  nights?: number;
  available_rooms?: Array<{
    type: string;
    price: number;
    area: string;
    available: boolean;
    total_price: number;
  }>;
  message?: string;
}

// 天气预警
export interface WeatherAlert {
  id: string;
  severity: 'info' | 'warning' | 'severe' | 'critical';
  category: string;
  title: string;
  message: string;
  affected_cities: string[];
  tourism_impact: string;
  actionable_advice: string[];
  valid_from: string;
  valid_until?: string;
  source: string;
  metadata: Record<string, unknown>;
}
