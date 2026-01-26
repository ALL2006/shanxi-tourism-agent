/**
 * 性能监控Hook
 *
 * 用于监控应用的性能指标，包括FPS、内存使用、组件渲染时间等
 */
import { useEffect, useRef, useState, useCallback } from 'react';

export interface PerformanceMetrics {
  /** 当前FPS */
  fps: number;
  /** 平均FPS */
  avgFps: number;
  /** 内存使用（MB）- 如果浏览器支持 */
  memoryUsage?: number;
  /** 帧时间（毫秒） */
  frameTime: number;
  /** 监控时长（秒） */
  duration: number;
}

export interface PerformanceMonitorOptions {
  /** 是否启用监控 */
  enabled?: boolean;
  /** 更新间隔（毫秒） */
  updateInterval?: number;
  /** 性能警告阈值（FPS低于此值会警告） */
  fpsWarningThreshold?: number;
  /** 性能警告回调 */
  onPerformanceWarning?: (metrics: PerformanceMetrics) => void;
}

/**
 * 性能监控Hook
 */
export function usePerformanceMonitor(options: PerformanceMonitorOptions = {}) {
  const {
    enabled = true,
    updateInterval = 1000,
    fpsWarningThreshold = 30,
    onPerformanceWarning,
  } = options;

  const [metrics, setMetrics] = useState<PerformanceMetrics>({
    fps: 60,
    avgFps: 60,
    memoryUsage: undefined,
    frameTime: 16.67,
    duration: 0,
  });

  const [isMonitoring, setIsMonitoring] = useState(false);
  const frameCountRef = useRef(0);
  const lastUpdateTimeRef = useRef<number>(Date.now());
  const startTimeRef = useRef<number>(Date.now());
  const fpsHistoryRef = useRef<number[]>([]);
  const animationFrameIdRef = useRef<number | null>(null);
  const intervalIdRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // 获取内存使用情况
  const getMemoryUsage = useCallback((): number | undefined => {
    if ('memory' in performance && (performance as any).memory) {
      const memory = (performance as any).memory;
      return (memory.usedJSHeapSize / 1048576).toFixed(2) as unknown as number;
    }
    return undefined;
  }, []);

  // 计算FPS
  const calculateFPS = useCallback(() => {
    const now = Date.now();
    const elapsed = now - lastUpdateTimeRef.current;

    if (elapsed >= updateInterval) {
      const fps = Math.round((frameCountRef.current * 1000) / elapsed);

      // 更新FPS历史
      fpsHistoryRef.current.push(fps);
      if (fpsHistoryRef.current.length > 60) {
        fpsHistoryRef.current.shift();
      }

      // 计算平均FPS
      const avgFps = Math.round(
        fpsHistoryRef.current.reduce((sum, f) => sum + f, 0) / fpsHistoryRef.current.length
      );

      // 计算帧时间
      const frameTime = elapsed / frameCountRef.current;

      // 获取内存使用
      const memoryUsage = getMemoryUsage();

      // 计算监控时长
      const duration = Math.round((now - startTimeRef.current) / 1000);

      const newMetrics: PerformanceMetrics = {
        fps,
        avgFps,
        memoryUsage,
        frameTime: parseFloat(frameTime.toFixed(2)),
        duration,
      };

      setMetrics(newMetrics);

      // 性能警告检查
      if (fps < fpsWarningThreshold && onPerformanceWarning) {
        onPerformanceWarning(newMetrics);
      }

      // 重置计数
      frameCountRef.current = 0;
      lastUpdateTimeRef.current = now;
    }

    frameCountRef.current++;

    // 继续下一帧
    if (isMonitoring) {
      animationFrameIdRef.current = requestAnimationFrame(calculateFPS);
    }
  }, [updateInterval, fpsWarningThreshold, getMemoryUsage, isMonitoring, onPerformanceWarning]);

  // 开始监控
  const startMonitoring = useCallback(() => {
    if (isMonitoring) return;

    setIsMonitoring(true);
    frameCountRef.current = 0;
    lastUpdateTimeRef.current = Date.now();
    startTimeRef.current = Date.now();
    fpsHistoryRef.current = [];

    animationFrameIdRef.current = requestAnimationFrame(calculateFPS);
  }, [isMonitoring, calculateFPS]);

  // 停止监控
  const stopMonitoring = useCallback(() => {
    setIsMonitoring(false);

    if (animationFrameIdRef.current) {
      cancelAnimationFrame(animationFrameIdRef.current);
      animationFrameIdRef.current = null;
    }
  }, []);

  // 重置监控数据
  const resetMetrics = useCallback(() => {
    frameCountRef.current = 0;
    lastUpdateTimeRef.current = Date.now();
    startTimeRef.current = Date.now();
    fpsHistoryRef.current = [];

    setMetrics({
      fps: 60,
      avgFps: 60,
      memoryUsage: getMemoryUsage(),
      frameTime: 16.67,
      duration: 0,
    });
  }, [getMemoryUsage]);

  // 自动启动监控
  useEffect(() => {
    if (enabled) {
      startMonitoring();
    }

    return () => {
      stopMonitoring();
    };
  }, [enabled, startMonitoring, stopMonitoring]);

  // 定期更新内存使用情况
  useEffect(() => {
    if (!enabled) return;

    intervalIdRef.current = setInterval(() => {
      const memoryUsage = getMemoryUsage();
      if (memoryUsage !== undefined) {
        setMetrics(prev => ({ ...prev, memoryUsage }));
      }
    }, 5000);

    return () => {
      if (intervalIdRef.current) {
        clearInterval(intervalIdRef.current);
      }
    };
  }, [enabled, getMemoryUsage]);

  return {
    metrics,
    isMonitoring,
    startMonitoring,
    stopMonitoring,
    resetMetrics,
  };
}

/**
 * 组件渲染时间测量Hook
 */
export function useRenderTime(componentName: string) {
  const renderCountRef = useRef(0);
  const renderTimesRef = useRef<number[]>([]);

  useEffect(() => {
    const startTime = performance.now();

    return () => {
      const endTime = performance.now();
      const renderTime = endTime - startTime;

      renderTimesRef.current.push(renderTime);
      renderCountRef.current++;

      // 只保留最近100次渲染记录
      if (renderTimesRef.current.length > 100) {
        renderTimesRef.current.shift();
      }

      // 如果渲染时间超过16ms（一帧），发出警告
      if (renderTime > 16) {
        console.warn(
          `[Performance] ${componentName} render took ${renderTime.toFixed(2)}ms ` +
          `(render #${renderCountRef.current})`
        );
      }
    };
  });

  const getAverageRenderTime = useCallback(() => {
    if (renderTimesRef.current.length === 0) return 0;
    const sum = renderTimesRef.current.reduce((a, b) => a + b, 0);
    return sum / renderTimesRef.current.length;
  }, []);

  return {
    renderCount: renderCountRef.current,
    averageRenderTime: getAverageRenderTime(),
  };
}

/**
 * 获取页面加载性能指标
 */
export function getPageLoadMetrics() {
  if (!('performance' in window) || !(performance as any).getEntriesByType) {
    return null;
  }

  const navigationEntries = (performance as any).getEntriesByType('navigation');
  if (navigationEntries.length === 0) {
    return null;
  }

  const navigation = navigationEntries[0];

  return {
    // DNS查询时间
    dnsLookup: navigation.domainLookupEnd - navigation.domainLookupStart,
    // TCP连接时间
    tcpConnection: navigation.connectEnd - navigation.connectStart,
    // 请求响应时间
    requestTime: navigation.responseEnd - navigation.requestStart,
    // DOM解析时间
    domParse: navigation.domInteractive - navigation.responseEnd,
    // DOM内容加载时间
    domContentLoaded: navigation.domContentLoadedEventEnd - navigation.domContentLoadedEventStart,
    // 完全加载时间
    pageLoad: navigation.loadEventEnd - navigation.fetchStart,
    // 总加载时间
    totalLoadTime: navigation.loadEventEnd - navigation.fetchStart,
  };
}

/**
 * 获取资源加载性能指标
 */
export function getResourceMetrics() {
  if (!('performance' in window) || !(performance as any).getEntriesByType) {
    return [];
  }

  const resourceEntries = (performance as any).getEntriesByType('resource');

  return resourceEntries
    .filter((entry: any) => entry.initiatorType === 'script' || entry.initiatorType === 'fetch')
    .map((entry: any) => ({
      name: entry.name,
      type: entry.initiatorType,
      duration: entry.duration,
      size: entry.transferSize,
      isCached: entry.transferSize === 0,
    }))
    .sort((a: any, b: any) => b.duration - a.duration);
}
