/**
 * 企业端 - 数据看板组件
 */
import { useState, useMemo, useCallback } from 'react';
import {
  Card,
  Row,
  Col,
  Statistic,
  Typography,
  Table,
  Tag,
  Alert,
  Space,
  Select,
  Button,
} from 'antd';
import {
  ArrowUpOutlined,
  ArrowDownOutlined,
  UserOutlined,
  RiseOutlined,
  AlertOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { getEnterpriseDashboard, getEnterpriseAlerts } from '../../services/enterpriseApi';
import ReactECharts from 'echarts-for-react';

const { Title, Text } = Typography;

// 热门景点表格列配置（移到组件外部避免重复创建）
const popularSpotsColumns = [
  {
    title: '排名',
    dataIndex: 'rank',
    key: 'rank',
    width: 80,
    render: (_: any, __: any, index: number) => (
      <Text strong style={{ fontSize: 16 }}>
        {index + 1}
      </Text>
    ),
  },
  {
    title: '景点名称',
    dataIndex: 'name',
    key: 'name',
  },
  {
    title: '客流量',
    dataIndex: 'visitors',
    key: 'visitors',
    render: (value: number) => <Text strong>{value.toLocaleString()}</Text>,
  },
  {
    title: '趋势',
    dataIndex: 'trend',
    key: 'trend',
    render: (trend: string) => (
      <Tag
        icon={trend.startsWith('+') ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
        color={trend.startsWith('+') ? 'success' : 'error'}
      >
        {trend}
      </Tag>
    ),
  },
];

export default function EnterpriseDashboard() {
  const [timeRange, setTimeRange] = useState('7d');

  // 获取仪表板数据
  const { data: dashboardData, isLoading, refetch } = useQuery({
    queryKey: ['enterprise-dashboard', timeRange],
    queryFn: () => getEnterpriseDashboard(),
    refetchInterval: 5 * 60 * 1000,
  });

  // 获取预警信息
  const { data: alertsData } = useQuery({
    queryKey: ['enterprise-alerts'],
    queryFn: () => getEnterpriseAlerts(),
    refetchInterval: 2 * 60 * 1000,
  });

  const stats = dashboardData?.data;
  const alerts = alertsData?.data || [];

  // 使用 useMemo 缓存客流趋势图表配置
  const visitorTrendOption = useMemo(() => ({
    tooltip: {
      trigger: 'axis',
    },
    legend: {
      data: ['实际客流', '预测客流'],
    },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
    },
    yAxis: {
      type: 'value',
      name: '客流量',
    },
    series: [
      {
        name: '实际客流',
        type: 'line',
        smooth: true,
        data: [2100, 2300, 2200, 2400, 2800, 3200, 3100],
        itemStyle: { color: '#1890ff' },
      },
      {
        name: '预测客流',
        type: 'line',
        smooth: true,
        data: [2150, 2250, 2300, 2350, 2750, 3150, 3200],
        itemStyle: { color: '#52c41a' },
        lineStyle: { type: 'dashed' },
      },
    ],
  }), []);

  // 使用 useMemo 缓存热门景点排行配置
  const popularSpotsOption = useMemo(() => ({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow',
      },
    },
    xAxis: {
      type: 'value',
      name: '客流量',
    },
    yAxis: {
      type: 'category',
      data: stats?.popular_spots?.map((s: any) => s.name).reverse() || [],
    },
    series: [
      {
        type: 'bar',
        data:
          stats?.popular_spots?.map((s: any) => ({
            value: s.visitors,
            itemStyle: {
              color: s.trend.startsWith('+') ? '#52c41a' : '#f5222d',
            },
          }))?.reverse() || [],
        label: {
          show: true,
          position: 'right',
          formatter: (params: any) => params.value,
        },
      },
    ],
  }), [stats?.popular_spots]);

  // 使用 useCallback 缓存刷新回调
  const handleRefresh = useCallback(() => {
    refetch();
  }, [refetch]);

  // 使用 useCallback 缓存时间范围变化回调
  const handleTimeRangeChange = useCallback((value: string) => {
    setTimeRange(value);
  }, []);

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* 头部操作栏 */}
      <Row justify="space-between" align="middle" style={{ marginBottom: 8, flexShrink: 0 }}>
        <Col>
          <Title level={4} style={{ margin: 0 }}>企业数据看板</Title>
        </Col>
        <Col>
          <Space>
            <Select
              value={timeRange}
              onChange={handleTimeRangeChange}
              style={{ width: 120 }}
            >
              <Select.Option value="7d">最近7天</Select.Option>
              <Select.Option value="30d">最近30天</Select.Option>
              <Select.Option value="90d">最近90天</Select.Option>
            </Select>
            <Button
              icon={<ReloadOutlined />}
              onClick={handleRefresh}
              loading={isLoading}
            >
              刷新
            </Button>
          </Space>
        </Col>
      </Row>

      {/* 预警信息 */}
      {alerts.length > 0 && (
        <Card style={{ marginBottom: 8, flexShrink: 0 }}>
          <Space direction="vertical" size="small" style={{ width: '100%' }}>
            {alerts.map((alert: any, index: number) => (
              <Alert
                key={index}
                message={alert.title}
                description={
                  <div>
                    <p style={{ marginBottom: 4 }}>{alert.message}</p>
                    {alert.suggestion && (
                      <Text type="secondary">
                        <strong>建议：</strong>
                        {alert.suggestion}
                      </Text>
                    )}
                  </div>
                }
                type={alert.level === 'warning' ? 'warning' : 'info'}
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
              prefix={<UserOutlined />}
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
              prefix={<AlertOutlined />}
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
            title="客流趋势分析"
            extra={<Tag color="blue">最近7天</Tag>}
            styles={{ body: { padding: 16, height: '100%', display: 'flex', flexDirection: 'column' } }}
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
          >
            <div style={{ flex: 1, minHeight: 280 }}>
              <ReactECharts option={visitorTrendOption} style={{ height: '100%', width: '100%' }} />
            </div>
          </Card>
        </Col>
        <Col xs={24} lg={8} style={{ display: 'flex', flexDirection: 'column', minHeight: 0 }}>
          <Card
            title="热门景点排行"
            extra={<Tag color="orange">Top 10</Tag>}
            styles={{ body: { padding: 16, height: '100%', display: 'flex', flexDirection: 'column' } }}
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
          >
            <div style={{ flex: 1, minHeight: 280 }}>
              <ReactECharts option={popularSpotsOption} style={{ height: '100%', width: '100%' }} />
            </div>
          </Card>
        </Col>
      </Row>

      {/* 热门景点详情表格 */}
      <Card
        title="热门景点详情"
        styles={{ body: { padding: 0, maxHeight: 300, overflow: 'auto' } }}
        style={{ flexShrink: 0 }}
      >
        <Table
          columns={popularSpotsColumns}
          dataSource={stats?.popular_spots || []}
          rowKey="name"
          pagination={false}
          loading={isLoading}
          size="small"
        />
      </Card>
    </div>
  );
}
