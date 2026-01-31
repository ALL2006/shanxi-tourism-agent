/**
 * WebSocket 配置服务
 *
 * 统一管理 WebSocket 端点 URL 配置
 */

/**
 * 根据 HTTP 协议自动选择 WS 协议
 */
const getWSProtocol = (): 'ws:' | 'wss:' => {
  return window.location.protocol === 'https:' ? 'wss:' : 'ws:';
};

/**
 * 构建 WebSocket URL
 * @param path WebSocket 路径，如 '/ws/dashboard'
 * @returns 完整的 WebSocket URL
 */
export const getWebSocketURL = (path: string): string => {
  const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  const url = new URL(baseURL);
  return `${getWSProtocol()}//${url.host}/api/v1${path}`;
};

/**
 * 预定义的 WebSocket 端点
 */
export const WS_ENDPOINTS = {
  /** 政府决策指挥舱 - 仪表板数据 */
  DASHBOARD: getWebSocketURL('/ws/dashboard'),

  /** 3D 热力图数据 */
  HEATMAP: getWebSocketURL('/ws/heatmap'),
} as const;

/**
 * WebSocket 连接配置
 */
export const WS_CONFIG = {
  /** 默认重连间隔（毫秒） */
  RECONNECT_INTERVAL: 3000,

  /** 最大重连间隔（毫秒） */
  MAX_RECONNECT_INTERVAL: 30000,

  /** 心跳间隔（毫秒） */
  HEARTBEAT_INTERVAL: 30000,

  /** 连接超时（毫秒） */
  CONNECTION_TIMEOUT: 10000,
} as const;
