/**
 * 政府端 - 决策指挥舱组件
 */
import { useState, useMemo, useCallback } from 'react';
import {
  Card,
  Row,
  Col,
  Statistic,
  Typography,
  Alert,
  Tag,
  Space,
  Select,
  Button,
  List,
  Progress,
} from 'antd';
import {
  WarningOutlined,
  RiseOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import {
  getGovernmentDashboard,
  getGovernmentAlerts,
  getForecasts,
  getDecisionReport,
} from '../../services/governmentApi';
import ReactECharts from 'echarts-for-react';

const { Title, Text } = Typography;

export default function GovernmentDashboard() {
  const [reportType, setReportType] = useState('daily');
  const [forecastDays, setForecastDays] = useState(7);

  // 获取仪表板数据
  const { data: dashboardData, isLoading, refetch } = useQuery({
    queryKey: ['government-dashboard'],
    queryFn: () => getGovernmentDashboard(),
    refetchInterval: 5 * 60 * 1000,
  });

  // 获取预警信息
  const { data: alertsData } = useQuery({
    queryKey: ['government-alerts'],
    queryFn: () => getGovernmentAlerts(),
    refetchInterval: 2 * 60 * 1000,
  });

  // 获取预测数据
  const { data: forecastsData } = useQuery({
    queryKey: ['government-forecasts', forecastDays],
    queryFn: () => getForecasts({ days: forecastDays }),
  });

  // 获取决策报告
  const { data: reportData } = useQuery({
    queryKey: ['decision-report', reportType],
    queryFn: () => getDecisionReport({ report_type: reportType }),
  });

  const stats = dashboardData?.data;
  const alerts = alertsData?.data || [];
  const forecasts = forecastsData?.data;
  const report = reportData?.data;

  // 使用 useMemo 缓存客流预测图表配置
  const forecastOption = useMemo(() => ({
    tooltip: {
      trigger: 'axis',
    },
    legend: {
      data: ['预测客流', '置信区间'],
    },
    xAxis: {
      type: 'category',
      data: forecasts?.daily_forecast?.map((f: any) => f.date) || [],
    },
    yAxis: {
      type: 'value',
      name: '客流量',
    },
    series: [
      {
        name: '预测客流',
        type: 'line',
        smooth: true,
        data: forecasts?.daily_forecast?.map((f: any) => f.predicted) || [],
        itemStyle: { color: '#1890ff' },
        markLine: {
          data: [{ type: 'average', name: '平均值' }],
        },
      },
    ],
  }), [forecasts]);

  // 使用 useCallback 缓存刷新回调
  const handleRefresh = useCallback(() => {
    refetch();
  }, [refetch]);

  // 使用 useCallback 缓存天数变化回调
  const handleForecastDaysChange = useCallback((value: number) => {
    setForecastDays(value);
  }, []);

  // 使用 useCallback 缓存报告类型变化回调
  const handleReportTypeChange = useCallback((value: string) => {
    setReportType(value);
  }, []);

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* 头部 */}
      <Row justify="space-between" align="middle" style={{ marginBottom: 8, flexShrink: 0 }}>
        <Col>
          <Title level={4} style={{ margin: 0 }}>山西文旅决策指挥舱</Title>
        </Col>
        <Col>
          <Space>
            <Button icon={<ReloadOutlined />} onClick={handleRefresh} loading={isLoading}>
              刷新
            </Button>
          </Space>
        </Col>
      </Row>

      {/* 预警信息 */}
      {alerts.length > 0 && (
        <Card
          title={
            <Space>
              <WarningOutlined style={{ color: '#f5222d' }} />
              <span>预警信息 ({alerts.length})</span>
            </Space>
          }
          style={{ marginBottom: 8, flexShrink: 0 }}
        >
          <Space direction="vertical" size="small" style={{ width: '100%' }}>
            {alerts.map((alert: any, index: number) => (
              <Alert
                key={index}
                message={alert.title}
                description={
                  <div>
                    <p style={{ marginBottom: 4 }}>{alert.message}</p>
                    {alert.impact && (
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        <strong>影响：</strong>
                        {alert.impact}
                      </Text>
                    )}
                    <br />
                    <Text type="secondary" style={{ fontSize: 12 }}>
                      <strong>建议：</strong>
                      {alert.suggestion}
                    </Text>
                  </div>
                }
                type={alert.level === 'critical' ? 'error' : alert.level === 'warning' ? 'warning' : 'info'}
                showIcon
                closable
              />
            ))}
          </Space>
        </Card>
      )}

      {/* 核心指标 */}
      <Row gutter={8} style={{ marginBottom: 8, flexShrink: 0 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card styles={{ body: { padding: '12px 16px' } }}>
            <Statistic
              title="总客流量"
              value={stats?.total_visitors || 0}
              loading={isLoading}
              suffix="人"
              styles={{ content: { color: '#1890ff' } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card styles={{ body: { padding: '12px 16px' } }}>
            <Statistic
              title="今日客流"
              value={stats?.today_visitors || 0}
              loading={isLoading}
              prefix={<RiseOutlined />}
              suffix="人"
              styles={{ content: { color: '#52c41a' } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card styles={{ body: { padding: '12px 16px' } }}>
            <Statistic
              title="预测客流"
              value={stats?.forecast_visitors || 0}
              loading={isLoading}
              suffix="人"
              styles={{ content: { color: '#faad14' } }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card styles={{ body: { padding: '12px 16px' } }}>
            <Statistic
              title="预警数量"
              value={stats?.alert_count || 0}
              loading={isLoading}
              prefix={<WarningOutlined />}
              suffix="条"
              styles={{ content: { color: stats?.alert_count > 0 ? '#f5222d' : '#52c41a' } }}
            />
          </Card>
        </Col>
      </Row>

      {/* 图表区域 */}
      <Row gutter={8} style={{ flex: 1, minHeight: 0, marginBottom: 8 }}>
        <Col xs={24} lg={16} style={{ display: 'flex', flexDirection: 'column', minHeight: 0 }}>
          <Card
            title="客流预测趋势"
            extra={<Tag color="blue">未来{forecastDays}天</Tag>}
            styles={{ body: { padding: 16, height: '100%', display: 'flex', flexDirection: 'column' } }}
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
          >
            <Space style={{ marginBottom: 8, flexShrink: 0 }}>
              <Text style={{ fontSize: 12 }}>预测周期：</Text>
              <Select
                value={forecastDays}
                onChange={handleForecastDaysChange}
                style={{ width: 120 }}
                size="small"
              >
                <Select.Option value={3}>未来3天</Select.Option>
                <Select.Option value={7}>未来7天</Select.Option>
                <Select.Option value={14}>未来14天</Select.Option>
              </Select>
            </Space>
            <div style={{ flex: 1, minHeight: 300 }}>
              <ReactECharts option={forecastOption} style={{ height: '100%', width: '100%' }} />
            </div>
            {forecasts?.risk_assessment && (
              <Alert
                message="风险评估"
                description={
                  <div>
                    <p>
                      <strong>整体风险：</strong>
                      <Tag color={forecasts.risk_assessment.overall_risk === '高' ? 'red' : 'orange'}>
                        {forecasts.risk_assessment.overall_risk}
                      </Tag>
                    </p>
                    <p>
                      <strong>高风险景区：</strong>
                      {forecasts.risk_assessment.high_risk_spots?.join('、')}
                    </p>
                    <ul style={{ marginTop: 8 }}>
                      {forecasts.risk_assessment.suggestions?.map((s: string, i: number) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                }
                type="warning"
                showIcon
                style={{ marginTop: 12, flexShrink: 0 }}
              />
            )}
          </Card>
        </Col>

        <Col xs={24} lg={8} style={{ display: 'flex', flexDirection: 'column', minHeight: 0 }}>
          <Card
            title="决策报告"
            extra={
              <Select value={reportType} onChange={handleReportTypeChange} style={{ width: 100 }}>
                <Select.Option value="daily">日报</Select.Option>
                <Select.Option value="weekly">周报</Select.Option>
                <Select.Option value="monthly">月报</Select.Option>
              </Select>
            }
            styles={{ body: { padding: 16, height: '100%', overflow: 'auto' } }}
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
          >
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Card size="small" type="inner" title="执行摘要">
                <Text style={{ fontSize: 12 }}>{report?.executive_summary}</Text>
              </Card>
              <Card size="small" type="inner" title="关键指标">
                <Row gutter={8}>
                  <Col span={12}>
                    <Statistic
                      title="游客数"
                      value={report?.key_metrics?.total_visitors || 0}
                      styles={{ content: { fontSize: 16 } }}
                    />
                  </Col>
                  <Col span={12}>
                    <Statistic
                      title="增长率"
                      value={report?.key_metrics?.visitor_growth || '0%'}
                      styles={{ content: { fontSize: 16, color: '#52c41a' } }}
                    />
                  </Col>
                </Row>
                <Row gutter={8} style={{ marginTop: 8 }}>
                  <Col span={12}>
                    <Statistic
                      title="满意度"
                      value={report?.key_metrics?.avg_satisfaction || 0}
                      precision={1}
                      styles={{ content: { fontSize: 16 } }}
                    />
                  </Col>
                  <Col span={12}>
                    <Statistic
                      title="投诉数"
                      value={report?.key_metrics?.complaints || 0}
                      styles={{ content: { fontSize: 16 } }}
                    />
                  </Col>
                </Row>
              </Card>
              <Card size="small" type="inner" title="决策建议">
                <List
                  size="small"
                  dataSource={report?.recommendations || []}
                  renderItem={(item: string) => (
                    <List.Item>
                      <Text style={{ fontSize: 12 }}>• {item}</Text>
                    </List.Item>
                  )}
                />
              </Card>
            </Space>
          </Card>
        </Col>
      </Row>
    </div>
  );
}
