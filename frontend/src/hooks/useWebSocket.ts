/**
 * WebSocket 连接管理 Hook
 *
 * 功能：
 * - 自动重连（指数退避）
 * - 心跳检测
 * - 回调函数管理（解决闭包问题）
 * - 环境变量动态配置 URL
 */
import { useCallback, useEffect, useRef, useState } from 'react';
import type { WebSocketStatus, DashboardRealtimeData } from '../types/3d';
import { WS_ENDPOINTS, WS_CONFIG } from '../services/websocket';

export interface UseWebSocketOptions {
  /** WebSocket URL，默认使用环境变量配置 */
  url?: string;
  /** 是否自动连接 */
  autoConnect?: boolean;
  /** 手动重连间隔（毫秒） */
  reconnectInterval?: number;
  /** 心跳间隔（毫秒） */
  heartbeatInterval?: number;
  /** 消息回调 */
  onMessage?: (data: DashboardRealtimeData) => void;
  /** 状态变化回调 */
  onStatusChange?: (status: WebSocketStatus) => void;
  /** 错误回调 */
  onError?: (error: Error) => void;
}

export interface UseWebSocketReturn {
  /** 连接状态 */
  status: WebSocketStatus;
  /** 是否已连接 */
  isConnected: boolean;
  /** 最后接收的数据 */
  lastData: DashboardRealtimeData | null;
  /** 手动连接 */
  connect: () => void;
  /** 手动断开 */
  disconnect: () => void;
  /** 发送数据 */
  send: (data: unknown) => void;
  /** 重连次数 */
  reconnectCount: number;
}

/**
 * WebSocket 连接管理 Hook
 */
export function useWebSocket(options: UseWebSocketOptions = {}): UseWebSocketReturn {
  const {
    url = WS_ENDPOINTS.DASHBOARD,
    autoConnect = true,
    reconnectInterval = WS_CONFIG.RECONNECT_INTERVAL,
    heartbeatInterval = WS_CONFIG.HEARTBEAT_INTERVAL,
    onMessage,
    onStatusChange,
    onError,
  } = options;

  // 状态管理
  const [status, setStatus] = useState<WebSocketStatus>('disconnected');
  const [lastData, setLastData] = useState<DashboardRealtimeData | null>(null);
  const [reconnectCount, setReconnectCount] = useState(0);

  // 使用 ref 存储回调，避免闭包问题
  const callbacksRef = useRef({
    onMessage,
    onStatusChange,
    onError,
  });

  // 同步最新回调到 ref
  useEffect(() => {
    callbacksRef.current = { onMessage, onStatusChange, onError };
  }, [onMessage, onStatusChange, onError]);

  // WebSocket 实例和定时器引用
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const heartbeatTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // 清理所有定时器
  const clearTimers = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    if (heartbeatTimeoutRef.current) {
      clearTimeout(heartbeatTimeoutRef.current);
      heartbeatTimeoutRef.current = null;
    }
  }, []);

  // 启动心跳检测
  const startHeartbeat = useCallback(() => {
    clearTimers();
    heartbeatTimeoutRef.current = setTimeout(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        console.log('[WebSocket] 发送心跳');
        wsRef.current.send(JSON.stringify({ type: 'ping' }));
        // 递归调用，持续心跳
        startHeartbeat();
      }
    }, heartbeatInterval);
  }, [heartbeatInterval, clearTimers]);

  // 计算重连延迟（指数退避）
  const getReconnectDelay = useCallback((attempt: number): number => {
    return Math.min(
      reconnectInterval * Math.pow(2, attempt),
      WS_CONFIG.MAX_RECONNECT_INTERVAL
    );
  }, [reconnectInterval]);

  // 手动连接
  const connect = useCallback(() => {
    // 如果已经连接或在连接中，不重复连接
    if (wsRef.current?.readyState === WebSocket.OPEN ||
        wsRef.current?.readyState === WebSocket.CONNECTING) {
      console.log('[WebSocket] 已存在连接，跳过');
      return;
    }

    clearTimers();
    setStatus('connecting');
    callbacksRef.current.onStatusChange?.('connecting');

    console.log('[WebSocket] 尝试连接:', url);

    try {
      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('[WebSocket] 连接成功');
        setStatus('connected');
        setReconnectCount(0);
        callbacksRef.current.onStatusChange?.('connected');
        startHeartbeat();
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);

          // 处理欢迎消息
          if (message.type === 'connected') {
            console.log('[WebSocket] 收到欢迎消息:', message);
            return;
          }

          // 处理仪表板数据更新
          if (message.type === 'dashboard_update') {
            const data = message.data as DashboardRealtimeData;
            console.log('[WebSocket] 收到仪表板数据:', data);
            setLastData(data);
            callbacksRef.current.onMessage?.(data);
          }
        } catch (error) {
          console.error('[WebSocket] 消息解析错误:', error);
        }
      };

      ws.onerror = (event) => {
        console.error('[WebSocket] 连接错误:', event);
        setStatus('error');
        callbacksRef.current.onError?.(new Error('WebSocket连接错误'));
      };

      ws.onclose = (event) => {
        console.log('[WebSocket] 连接关闭:', {
          code: event.code,
          reason: event.reason,
          wasClean: event.wasClean,
        });

        // 非主动关闭时自动重连
        if (event.code !== 1000) {
          setStatus('disconnected');
          callbacksRef.current.onStatusChange?.('disconnected');

          const delay = getReconnectDelay(reconnectCount);
          console.log(`[WebSocket] 将在 ${delay}ms 后重连 (第 ${reconnectCount + 1} 次)`);

          setReconnectCount(prev => prev + 1);
          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, delay);
        } else {
          setStatus('disconnected');
          callbacksRef.current.onStatusChange?.('disconnected');
        }

        wsRef.current = null;
      };

    } catch (error) {
      console.error('[WebSocket] 创建连接失败:', error);
      setStatus('error');
      callbacksRef.current.onError?.(error as Error);
    }
  }, [url, clearTimers, startHeartbeat, getReconnectDelay, reconnectCount]);

  // 手动断开
  const disconnect = useCallback(() => {
    clearTimers();
    if (wsRef.current) {
      console.log('[WebSocket] 主动断开连接');
      wsRef.current.close(1000, '用户主动关闭');
      wsRef.current = null;
    }
    setReconnectCount(0);
  }, [clearTimers]);

  // 发送数据
  const send = useCallback((data: unknown) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data));
    } else {
      console.warn('[WebSocket] 无法发送消息，连接未建立');
    }
  }, []);

  // 自动连接
  useEffect(() => {
    if (autoConnect) {
      connect();
    }

    return () => {
      disconnect();
    };
  }, [autoConnect]); // 只依赖 autoConnect，避免无限重连

  return {
    status,
    isConnected: status === 'connected',
    lastData,
    connect,
    disconnect,
    send,
    reconnectCount,
  };
}
