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
