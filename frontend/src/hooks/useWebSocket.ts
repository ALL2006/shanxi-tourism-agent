/**
 * WebSocket连接管理Hook
 */
import { useEffect, useRef, useCallback, useState } from 'react';
import type { WebSocketStatus, DashboardRealtimeData } from '../types/3d';

export interface UseWebSocketOptions {
  /** WebSocket服务器地址 */
  url?: string;
  /** 自动连接 */
  autoConnect?: boolean;
  /** 重连间隔（毫秒） */
  reconnectInterval?: number;
  /** 心跳间隔（毫秒） */
  heartbeatInterval?: number;
  /** 消息回调 */
  onMessage?: (data: DashboardRealtimeData) => void;
  /** 连接状态变化回调 */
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
  /** 发送消息 */
  send: (data: unknown) => void;
}

/**
 * WebSocket管理Hook
 */
export function useWebSocket(options: UseWebSocketOptions = {}): UseWebSocketReturn {
  const {
    url = 'ws://localhost:8000/api/v1/ws/dashboard',
    autoConnect = true,
    reconnectInterval = 3000,
    heartbeatInterval = 30000,
    onMessage,
    onStatusChange,
    onError,
  } = options;

  const [status, setStatus] = useState<WebSocketStatus>('connecting');
  const [lastData, setLastData] = useState<DashboardRealtimeData | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const heartbeatTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // 更新连接状态
  const updateStatus = useCallback((newStatus: WebSocketStatus) => {
    setStatus(newStatus);
    onStatusChange?.(newStatus);
  }, [onStatusChange]);

  // 清理定时器
  const clearTimers = useCallback(() => {
    if (reconnectTimerRef.current) {
      clearTimeout(reconnectTimerRef.current);
      reconnectTimerRef.current = null;
    }
    if (heartbeatTimerRef.current) {
      clearInterval(heartbeatTimerRef.current);
      heartbeatTimerRef.current = null;
    }
  }, []);

  // 连接WebSocket
  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    clearTimers();
    updateStatus('connecting');

    try {
      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        updateStatus('connected');
        clearTimers();

        // 启动心跳
        heartbeatTimerRef.current = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'ping' }));
          }
        }, heartbeatInterval);
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);

          // 处理不同类型的消息
          if (message.type === 'dashboard_update') {
            const data = message.data as DashboardRealtimeData;
            setLastData(data);
            onMessage?.(data);
          } else if (message.type === 'connected') {
            console.log('[WebSocket] 连接确认:', message);
          }
        } catch (error) {
          console.error('[WebSocket] 消息解析错误:', error);
        }
      };

      ws.onerror = (event) => {
        console.error('[WebSocket] 连接错误:', event);
        updateStatus('error');
        onError?.(new Error('WebSocket连接错误'));
      };

      ws.onclose = (event) => {
        updateStatus('disconnected');
        clearTimers();

        // 自动重连
        if (autoConnect && !event.wasClean) {
          reconnectTimerRef.current = setTimeout(() => {
            connect();
          }, reconnectInterval);
        }
      };
    } catch (error) {
      updateStatus('error');
      onError?.(error as Error);
    }
  }, [url, autoConnect, reconnectInterval, heartbeatInterval, updateStatus, onMessage, onError, clearTimers]);

  // 断开连接
  const disconnect = useCallback(() => {
    clearTimers();
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    updateStatus('disconnected');
  }, [clearTimers, updateStatus]);

  // 发送消息
  const send = useCallback((data: unknown) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data));
    } else {
      console.warn('[WebSocket] 未连接，无法发送消息');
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
  }, [autoConnect]); // 仅在autoConnect变化时重新连接

  return {
    status,
    isConnected: status === 'connected',
    lastData,
    connect,
    disconnect,
    send,
  };
}
