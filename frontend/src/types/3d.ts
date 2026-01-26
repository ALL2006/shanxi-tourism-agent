/**
 * 3D可视化相关类型定义
 */

/**
 * 3D坐标点
 */
export interface Point3D {
  x: number;
  y: number;
  z: number;
}

/**
 * 经纬度坐标
 */
export interface LatLng {
  lat: number;
  lon: number;
}

/**
 * 3D城市标记
 */
export interface CityMarker3D {
  /** 城市名称 */
  name: string;
  /** 经度 */
  lon: number;
  /** 纬度 */
  lat: number;
  /** 3D位置 */
  position: Point3D;
  /** 客流量（用于映射高度） */
  visitors: number;
  /** 颜色（十六进制） */
  color?: string;
  /** 是否高亮 */
  highlighted?: boolean;
}

/**
 * 3D景点标记
 */
export interface AttractionMarker3D {
  /** 景点名称 */
  name: string;
  /** 经度 */
  lon: number;
  /** 纬度 */
  lat: number;
  /** 3D位置 */
  position: Point3D;
  /** 景点等级 */
  level: string;
  /** 客流量 */
  visitors: number;
  /** 颜色 */
  color?: string;
}

/**
 * 3D热力图数据点
 */
export interface HeatmapPoint3D {
  /** 位置 */
  position: Point3D;
  /** 热力值 */
  value: number;
  /** 颜色（自动计算） */
  color?: string;
  /** 粒子大小 */
  size?: number;
  /** 透明度 */
  opacity?: number;
}

/**
 * 时间序列数据切片
 */
export interface TimeSeriesSlice {
  /** 时间戳 */
  timestamp: string;
  /** 索引 */
  index: number;
  /** 热力图数据 */
  heatmapData: HeatmapPoint3D[];
}

/**
 * 相机位置
 */
export interface CameraPosition {
  /** X坐标 */
  x: number;
  /** Y坐标 */
  y: number;
  /** Z坐标 */
  z: number;
  /** 目标点 */
  target?: Point3D;
}

/**
 * 3D地图查看器属性
 */
export interface Map3DViewerProps {
  /** 城市点击回调 */
  onCityClick?: (city: CityMarker3D) => void;
  /** 景点点击回调 */
  onAttractionClick?: (attraction: AttractionMarker3D) => void;
  /** 初始相机位置 */
  initialCamera?: CameraPosition;
  /** 是否显示地形 */
  showTerrain?: boolean;
  /** 是否显示城市 */
  showCities?: boolean;
  /** 是否显示景点 */
  showAttractions?: boolean;
  /** 城市数据 */
  cities?: CityMarker3D[];
  /** 景点数据 */
  attractions?: AttractionMarker3D[];
  /** 加载状态 */
  loading?: boolean;
  /** 样式类名 */
  className?: string;
}

/**
 * 3D热力图组件属性
 */
export interface Heatmap3DProps {
  /** 热力图数据 */
  data: HeatmapPoint3D[];
  /** 渲染模式 */
  mode?: 'volume' | 'surface' | 'particle';
  /** 是否自动旋转 */
  autoRotate?: boolean;
  /** 时间范围 */
  timeRange?: [Date, Date];
  /** 当前时间索引 */
  currentTimeIndex?: number;
  /** 时间索引变化回调 */
  onTimeIndexChange?: (index: number) => void;
  /** 数据更新回调 */
  onUpdate?: (data: HeatmapPoint3D[]) => void;
  /** 样式类名 */
  className?: string;
}

/**
 * 实时数据仪表板数据
 */
export interface DashboardRealtimeData {
  /** 时间戳 */
  timestamp: string;
  /** 总客流量 */
  totalVisitors: number;
  /** 预测客流量 */
  predictedVisitors: number;
  /** 收入 */
  revenue: number;
  /** 预警信息 */
  alerts: AlertRealtimeData[];
  /** 热力图数据 */
  heatmapData: HeatmapPoint3D[];
  /** 城市数据 */
  cityData: CityMarker3D[];
}

/**
 * 预警数据
 */
export interface AlertRealtimeData {
  /** 预警ID */
  id: string;
  /** 严重程度 */
  severity: 'info' | 'warning' | 'severe' | 'critical';
  /** 类别 */
  category: string;
  /** 标题 */
  title: string;
  /** 消息 */
  message: string;
  /** 影响城市 */
  affectedCities: string[];
}

/**
 * WebSocket连接状态
 */
export type WebSocketStatus = 'connecting' | 'connected' | 'disconnected' | 'error';

/**
 * 地形配置
 */
export interface TerrainConfig {
  /** 宽度 */
  width: number;
  /** 高度 */
  height: number;
  /** 分段数 */
  segments: number;
  /** 最大高度 */
  maxHeight: number;
  /** 地形颜色 */
  color: string;
  /** 线框模式 */
  wireframe?: boolean;
}

/**
 * 颜色映射配置
 */
export interface ColorMapConfig {
  /** 最小值 */
  min: number;
  /** 最大值 */
  max: number;
  /** 颜色梯度（低到高） */
  colors: string[];
}

/**
 * 经纬度转换为3D坐标
 */
export function latLonToVector3(lat: number, lon: number, height: number = 0): Point3D {
  // 简化的墨卡托投影转换
  const x = (lon - 112.5) * 100;
  const z = (lat - 37.5) * -100;
  const y = height;
  return { x, y, z };
}

/**
 * 根据值获取颜色
 */
export function getValueColor(value: number, config: ColorMapConfig): string {
  const { min, max, colors } = config;
  const ratio = Math.max(0, Math.min(1, (value - min) / (max - min)));
  const index = ratio * (colors.length - 1);
  const lower = Math.floor(index);
  const upper = Math.ceil(index);

  if (lower === upper) {
    return colors[lower];
  }

  // 简单的颜色插值
  return colors[lower];
}

/**
 * 根据客流量计算高度
 */
export function getVisitorHeight(visitors: number, maxVisitors: number = 10000): number {
  const maxHeight = 5;
  return (visitors / maxVisitors) * maxHeight;
}
