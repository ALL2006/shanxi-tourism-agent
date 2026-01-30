/**
 * 性能监控面板组件
 *
 * 在开发模式下显示FPS、内存使用等性能指标
 */
import { useState, useEffect } from 'react';
import { Card, Statistic, Row, Col, Tag, Switch, Button, Space, Collapse } from 'antd';
import {
  ApiOutlined,
  ClockCircleOutlined,
  DatabaseOutlined,
  DashboardOutlined,
} from '@ant-design/icons';
import { usePerformanceMonitor, getPageLoadMetrics, getResourceMetrics } from '../hooks/usePerformanceMonitor';

const { Panel } = Collapse;

interface PerformanceMonitorPanelProps {
  /** 是否仅在开发模式显示 */
  devOnly?: boolean;
  /** 默认展开 */
  defaultExpanded?: boolean;
}

export function PerformanceMonitorPanel({
  devOnly = true,
  defaultExpanded = false,
}: PerformanceMonitorPanelProps) {
  const { metrics, isMonitoring, startMonitoring, stopMonitoring, resetMetrics } = usePerformanceMonitor({
    enabled: true,
    fpsWarningThreshold: 30,
    onPerformanceWarning: (metrics) => {
      console.warn('[Performance Warning] FPS dropped to:', metrics.fps);
    },
  });

  const [pageMetrics, setPageMetrics] = useState<ReturnType<typeof getPageLoadMetrics>>(null);
  const [resourceMetrics, setResourceMetrics] = useState<ReturnType<typeof getResourceMetrics>>([]);
  const [showDetails, setShowDetails] = useState(false);

  useEffect(() => {
    // 页面加载完成后获取指标
    if (document.readyState === 'complete') {
      setPageMetrics(getPageLoadMetrics());
      setResourceMetrics(getResourceMetrics());
    } else {
      const handleLoad = () => {
        setPageMetrics(getPageLoadMetrics());
        setResourceMetrics(getResourceMetrics());
      };
      window.addEventListener('load', handleLoad);
      return () => window.removeEventListener('load', handleLoad);
    }
  }, []);

  // 开发模式检查
  if (devOnly && process.env.NODE_ENV !== 'development') {
    return null;
  }

  const getFpsColor = () => {
    if (metrics.fps >= 50) return '#52c41a';
    if (metrics.fps >= 30) return '#faad14';
    return '#f5222d';
  };

  const getMemoryStatus = () => {
    if (!metrics.memoryUsage) return null;
    if (metrics.memoryUsage < 100) return { color: 'success', text: '正常' };
    if (metrics.memoryUsage < 200) return { color: 'warning', text: '较高' };
    return { color: 'error', text: '过高' };
  };

  const memoryStatus = getMemoryStatus();

  return (
    <div
      style={{
        position: 'fixed',
        bottom: 16,
        right: 16,
        zIndex: 9999,
        minWidth: 280,
        maxWidth: 400,
      }}
    >
      <Collapse
        defaultActiveKey={defaultExpanded ? ['performance'] : []}
        size="small"
        style={{ background: 'rgba(255, 255, 255, 0.95)', backdropFilter: 'blur(10px)' }}
      >
        <Panel
          header={
            <Space>
              <DashboardOutlined />
              <span>性能监控</span>
              <Tag color={isMonitoring ? 'success' : 'default'}>
                {isMonitoring ? '监控中' : '已停止'}
              </Tag>
            </Space>
          }
          key="performance"
        >
          {/* 控制按钮 */}
          <Row gutter={8} style={{ marginBottom: 12 }}>
            <Col span={8}>
              <Button
                size="small"
                type={isMonitoring ? 'default' : 'primary'}
                onClick={isMonitoring ? stopMonitoring : startMonitoring}
                block
              >
                {isMonitoring ? '暂停' : '开始'}
              </Button>
            </Col>
            <Col span={8}>
              <Button size="small" onClick={resetMetrics} block>
                重置
              </Button>
            </Col>
            <Col span={8}>
              <Button
                size="small"
                onClick={() => setShowDetails(!showDetails)}
                block
              >
                {showDetails ? '简略' : '详细'}
              </Button>
            </Col>
          </Row>

          {/* 实时指标 */}
          <Card size="small" styles={{ body: { padding: '12px' } }}>
            <Row gutter={8}>
              <Col span={12}>
                <Statistic
                  title="FPS"
                  value={metrics.fps}
                  suffix="/ 60"
                  valueStyle={{ fontSize: '18px', color: getFpsColor() }}
                  prefix={<ClockCircleOutlined />}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="帧时间"
                  value={metrics.frameTime}
                  suffix="ms"
                  valueStyle={{ fontSize: '18px' }}
                />
              </Col>
            </Row>

            {showDetails && (
              <>
                <Row gutter={8} style={{ marginTop: 8 }}>
                  <Col span={12}>
                    <Statistic
                      title="平均FPS"
                      value={metrics.avgFps}
                      valueStyle={{ fontSize: '14px' }}
                    />
                  </Col>
                  <Col span={12}>
                    <Statistic
                      title="监控时长"
                      value={metrics.duration}
                      suffix="s"
                      valueStyle={{ fontSize: '14px' }}
                    />
                  </Col>
                </Row>

                {metrics.memoryUsage !== undefined && (
                  <Row style={{ marginTop: 8 }}>
                    <Col span={24}>
                      <Statistic
                        title="内存使用"
                        value={metrics.memoryUsage}
                        suffix="MB"
                        valueStyle={{ fontSize: '14px' }}
                        prefix={<DatabaseOutlined />}
                      />
                      {memoryStatus && (
                        <Tag color={memoryStatus.color} style={{ marginLeft: 8 }}>
                          {memoryStatus.text}
                        </Tag>
                      )}
                    </Col>
                  </Row>
                )}
              </>
            )}
          </Card>

          {/* 页面加载指标 */}
          {showDetails && pageMetrics && (
            <Card
              size="small"
              title="页面加载性能"
              styles={{ body: { padding: '12px' } }}
              style={{ marginTop: 8 }}
            >
              <Row gutter={[8, 8]}>
                <Col span={12}>
                  <div style={{ fontSize: '12px', color: '#666' }}>DNS查询</div>
                  <div style={{ fontSize: '14px', fontWeight: 'bold' }}>
                    {pageMetrics.dnsLookup.toFixed(0)}ms
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ fontSize: '12px', color: '#666' }}>TCP连接</div>
                  <div style={{ fontSize: '14px', fontWeight: 'bold' }}>
                    {pageMetrics.tcpConnection.toFixed(0)}ms
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ fontSize: '12px', color: '#666' }}>请求响应</div>
                  <div style={{ fontSize: '14px', fontWeight: 'bold' }}>
                    {pageMetrics.requestTime.toFixed(0)}ms
                  </div>
                </Col>
                <Col span={12}>
                  <div style={{ fontSize: '12px', color: '#666' }}>DOM解析</div>
                  <div style={{ fontSize: '14px', fontWeight: 'bold' }}>
                    {pageMetrics.domParse.toFixed(0)}ms
                  </div>
                </Col>
                <Col span={24}>
                  <div style={{ fontSize: '12px', color: '#666' }}>总加载时间</div>
                  <div style={{ fontSize: '16px', fontWeight: 'bold', color: '#1890ff' }}>
                    {pageMetrics.totalLoadTime.toFixed(0)}ms
                  </div>
                </Col>
              </Row>
            </Card>
          )}

          {/* 资源加载指标 */}
          {showDetails && resourceMetrics.length > 0 && (
            <Card
              size="small"
              title="资源加载（Top 5）"
              styles={{ body: { padding: '12px' } }}
              style={{ marginTop: 8 }}
            >
              {resourceMetrics.slice(0, 5).map((resource: any, index: number) => (
                <div
                  key={index}
                  style={{
                    fontSize: '11px',
                    padding: '4px 0',
                    borderBottom: index < 4 ? '1px solid #f0f0f0' : 'none',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {resource.name.split('/').pop()}
                    </span>
                    <Space size={8}>
                      <span>{resource.duration.toFixed(0)}ms</span>
                      {resource.isCached && <Tag color="success" style={{ margin: 0 }}>缓存</Tag>}
                    </Space>
                  </div>
                </div>
              ))}
            </Card>
          )}

          {/* 性能建议 */}
          {showDetails && (
            <Card
              size="small"
              title="优化建议"
              styles={{ body: { padding: '12px' } }}
              style={{ marginTop: 8 }}
            >
              <div style={{ fontSize: '12px' }}>
                {metrics.fps < 30 && (
                  <div style={{ marginBottom: 4 }}>
                    <Tag color="error">警告</Tag> FPS过低，建议减少渲染对象数量
                  </div>
                )}
                {metrics.memoryUsage && metrics.memoryUsage > 200 && (
                  <div style={{ marginBottom: 4 }}>
                    <Tag color="warning">提示</Tag> 内存使用较高，建议检查内存泄漏
                  </div>
                )}
                {pageMetrics && pageMetrics.totalLoadTime > 3000 && (
                  <div style={{ marginBottom: 4 }}>
                    <Tag color="warning">提示</Tag> 页面加载较慢，建议优化资源加载
                  </div>
                )}
                {metrics.fps >= 50 && metrics.memoryUsage && metrics.memoryUsage < 100 && (
                  <div>
                    <Tag color="success">良好</Tag> 性能表现优秀
                  </div>
                )}
              </div>
            </Card>
          )}
        </Panel>
      </Collapse>
    </div>
  );
}

export default PerformanceMonitorPanel;
