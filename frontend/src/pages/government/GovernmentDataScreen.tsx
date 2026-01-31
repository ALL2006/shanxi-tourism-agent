/**
 * 政府端 - 实时数据大屏
 *
 * 整合3D地图可视化和WebSocket实时数据推送
 */
import { useEffect, useState } from 'react';
import {
  Card,
  Row,
  Col,
  Statistic,
  Alert,
  Tag,
  Typography,
  Space,
  Button,
  Spin,
} from 'antd';
import {
  WifiOutlined,
  DisconnectOutlined,
  ReloadOutlined,
  UserOutlined,
  DollarOutlined,
  WarningOutlined,
} from '@ant-design/icons';
import { Map3DViewer } from '../../components/3d';
import { useWebSocket } from '../../hooks/useWebSocket';
import { useRealtimeStore, useDashboardData, useIsConnected, useAlerts } from '../../stores/realtimeStore';
import type { CityMarker3D, AttractionMarker3D, DashboardRealtimeData } from '../../types/3d';

const { Title, Text } = Typography;

// 构建 WebSocket URL
const getDashboardWSURL = (): string => {
  const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  const url = new URL(baseURL);
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${url.host}/api/v1/ws/dashboard`;
};

export default function GovernmentDataScreen() {
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [selectedCity, setSelectedCity] = useState<CityMarker3D | null>(null);

  // 使用 WebSocket 连接获取实时数据
  const { isConnected, lastData, reconnectCount } = useWebSocket({
    autoConnect: true,
    url: getDashboardWSURL(),
    onMessage: (data) => {
      console.log('[DataScreen] 收到实时数据:', data);
    },
    onStatusChange: (status) => {
      console.log('[DataScreen] WebSocket 状态变化:', status);
    },
    onError: (error) => {
      console.error('[DataScreen] WebSocket 错误:', error);
    },
  });

  const dashboardData = lastData;
  const alerts = lastData?.alerts || [];

  // 全屏控制
  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(!!document.fullscreenElement);
    };

    document.addEventListener('fullscreenchange', handleFullscreenChange);
    return () => {
      document.removeEventListener('fullscreenchange', handleFullscreenChange);
    };
  }, []);

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen();
    } else {
      document.exitFullscreen();
    }
  };

  // 格式化时间
  const formatTime = (timestamp: string) => {
    if (!timestamp) return '--';
    return new Date(timestamp).toLocaleString('zh-CN');
  };

  // 获取严重程度颜色
  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'error';
      case 'severe': return 'error';
      case 'warning': return 'warning';
      case 'info': return 'info';
      default: return 'default';
    }
  };

  // 获取严重程度标签
  const getSeverityTag = (severity: string) => {
    switch (severity) {
      case 'critical': return '严重';
      case 'severe': return '重要';
      case 'warning': return '警告';
      case 'info': return '信息';
      default: return '未知';
    }
  };

  // 转换热力图数据为3D坐标
  const convertHeatmapTo3D = (data: DashboardRealtimeData | null) => {
    if (!data?.heatmapData) return [];

    return data.heatmapData.map((point: any) => ({
      position: point.position,
      value: point.value,
      color: getValueColor(point.value),
    }));
  };

  // 根据值获取颜色
  const getValueColor = (value: number) => {
    if (value >= 5000) return '#d94e5d';
    if (value >= 3000) return '#eac736';
    return '#50a3ba';
  };

  return (
    <div style={{
      height: '100%',
      display: 'flex',
      flexDirection: 'column',
      background: '#f0f2f5',
      padding: '16px',
      gap: '16px',
    }}>
      {/* 头部 */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        background: '#001529',
        padding: '12px 24px',
        borderRadius: '8px',
      }}>
        <Space size="large">
          <Title level={3} style={{ margin: 0, color: 'white' }}>
            山西文旅大数据指挥平台
          </Title>
          {dashboardData?.timestamp && (
            <Text style={{ color: '#ffffffb3' }}>
              {formatTime(dashboardData.timestamp)}
            </Text>
          )}
        </Space>

        <Space>
          {isConnected ? (
            <Tag icon={<WifiOutlined />} color="success">
              实时连接中
            </Tag>
          ) : (
            <Tag icon={<DisconnectOutlined />} color="error">
              连接断开
            </Tag>
          )}
          <Button
            icon={<ReloadOutlined />}
            onClick={() => window.location.reload()}
          >
            刷新
          </Button>
          <Button
            onClick={toggleFullscreen}
          >
            {isFullscreen ? '退出全屏' : '全屏显示'}
          </Button>
        </Space>
      </div>

      {/* 核心指标 */}
      <Row gutter={16}>
        <Col span={6}>
          <Card>
            <Statistic
              title="当前客流量"
              value={dashboardData?.totalVisitors || 0}
              suffix="人"
              prefix={<UserOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="预测客流量"
              value={dashboardData?.predictedVisitors || 0}
              suffix="人"
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="旅游收入"
              value={dashboardData?.revenue || 0}
              prefix="¥"
              suffix="元"
              precision={0}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="预警数量"
              value={alerts.length}
              suffix="条"
              prefix={<WarningOutlined />}
              valueStyle={{ color: alerts.length > 0 ? '#f5222d' : '#52c41a' }}
            />
          </Card>
        </Col>
      </Row>

      {/* 主内容区 */}
      <Row gutter={16} style={{ flex: 1, minHeight: 0 }}>
        {/* 3D地图可视化 */}
        <Col span={16} style={{ display: 'flex', flexDirection: 'column' }}>
          <Card
            title="3D地图可视化"
            style={{ flex: 1, display: 'flex', flexDirection: 'column' }}
            bodyStyle={{ flex: 1, padding: 0, minHeight: 400 }}
          >
            <div style={{ width: '100%', height: '100%', minHeight: 400 }}>
              <Map3DViewer
                cities={dashboardData?.cityData || []}
                onCityClick={(city) => setSelectedCity(city)}
                className="dashboard-map-viewer"
              />
            </div>
          </Card>
        </Col>

        {/* 右侧面板 */}
        <Col span={8} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {/* 预警信息 */}
          <Card
            title={<><WarningOutlined /> 预警信息</>}
            style={{ flex: 1 }}
            bodyStyle={{ maxHeight: 300, overflow: 'auto' }}
          >
            {alerts.length === 0 ? (
              <Alert
                message="暂无预警"
                description="系统运行正常，无预警信息"
                type="success"
                showIcon
              />
            ) : (
              <Space direction="vertical" style={{ width: '100%' }} size="small">
                {alerts.map((alert) => (
                  <Alert
                    key={alert.id}
                    message={
                      <Space>
                        <Tag color={getSeverityColor(alert.severity)}>
                          {getSeverityTag(alert.severity)}
                        </Tag>
                        <span>{alert.title}</span>
                      </Space>
                    }
                    description={
                      <>
                        <div>{alert.message}</div>
                        {alert.affectedCities && (
                          <div style={{ marginTop: 4 }}>
                            影响: {alert.affectedCities.join(', ')}
                          </div>
                        )}
                      </>
                    }
                    type={getSeverityColor(alert.severity) as any}
                    showIcon
                  />
                ))}
              </Space>
            )}
          </Card>

          {/* 城市详情 */}
          <Card
            title="城市详情"
            style={{ flex: 1 }}
          >
            {selectedCity ? (
              <Space direction="vertical" style={{ width: '100%' }}>
                <div>
                  <Text strong>城市:</Text> {selectedCity.name}
                </div>
                <div>
                  <Text strong>经度:</Text> {selectedCity.lon.toFixed(2)}°
                </div>
                <div>
                  <Text strong>纬度:</Text> {selectedCity.lat.toFixed(2)}°
                </div>
                <div>
                  <Text strong>客流量:</Text> {selectedCity.visitors.toLocaleString()}人
                </div>
              </Space>
            ) : (
              <Alert
                message="请点击地图上的城市标记查看详情"
                type="info"
                showIcon
              />
            )}
          </Card>
        </Col>
      </Row>

      {/* 底部状态栏 */}
      <div style={{
        background: '#001529',
        padding: '8px 16px',
        borderRadius: '4px',
        color: '#ffffffb3',
        fontSize: '12px',
        display: 'flex',
        justifyContent: 'space-between',
      }}>
        <span>数据更新间隔: 5秒</span>
        <span>WebSocket状态: {isConnected ? '已连接' : '未连接'}</span>
        <span>重连次数: {reconnectCount}</span>
        <span>最后更新: {formatTime(lastData?.timestamp || '')}</span>
      </div>
    </div>
  );
}
