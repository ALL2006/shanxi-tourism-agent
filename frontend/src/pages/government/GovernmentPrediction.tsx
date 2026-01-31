/**
 * 政府端 - 预测分析页面
 */
import { useState, useMemo } from 'react';
import {
  Card,
  Row,
  Col,
  Typography,
  Select,
  Button,
  Space,
  Statistic,
  Table,
  Tag,
  Alert,
  Tabs,
  Progress,
  Tooltip,
  Spin,
} from 'antd';
import {
  LineChartOutlined,
  RiseOutlined,
  FallOutlined,
  MinusOutlined,
  ReloadOutlined,
  InfoCircleOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { request } from '../../services/api';
import ReactECharts from 'echarts-for-react';

const { Title, Text, Paragraph } = Typography;

// 类型定义
interface PredictionData {
  date: string;
  predicted: number;
  lower: number;
  upper: number;
}

interface PredictionResponse {
  success: boolean;
  data: {
    city: string;
    days: number;
    trend: string;
    predictions: PredictionData[];
    total: number;
    average: number;
    generated_at: string;
  };
  message: string;
}

interface TrendData {
  traffic_trend: string;
  revenue_trend: string;
  growth_rate: number;
  avg_traffic: number;
  peak_traffic: number;
  current_traffic: number;
}

interface TrendResponse {
  success: boolean;
  data: {
    analysis_period: string;
    cities: Record<string, TrendData>;
    generated_at: string;
  };
}

interface AnomalyData {
  city: string;
  date: string;
  value: number;
  expected: number;
  deviation: number;
  type: string;
}

interface AnomalyResponse {
  success: boolean;
  data: {
    anomalies: AnomalyData[];
    threshold: number;
    checked_cities: string[];
    generated_at: string;
  };
}

// 城市选项
const CITY_OPTIONS = [
  { label: '全省', value: undefined },
  { label: '太原', value: '太原' },
  { label: '大同', value: '大同' },
  { label: '平遥', value: '平遥' },
  { label: '晋中', value: '晋中' },
  { label: '忻州', value: '忻州' },
  { label: '临汾', value: '临汾' },
  { label: '运城', value: '运城' },
  { label: '晋城', value: '晋城' },
  { label: '长治', value: '长治' },
];

// 趋势图标
const TrendIcon = ({ trend }: { trend: string }) => {
  if (trend === 'up') return <RiseOutlined style={{ color: '#52c41a', fontSize: 20 }} />;
  if (trend === 'down') return <FallOutlined style={{ color: '#ff4d4f', fontSize: 20 }} />;
  return <MinusOutlined style={{ color: '#8c8c8c', fontSize: 20 }} />;
};

// 趋势标签
const TrendTag = ({ trend }: { trend: string }) => {
  if (trend === 'up') return <Tag color="success">上升趋势</Tag>;
  if (trend === 'down') return <Tag color="error">下降趋势</Tag>;
  return <Tag color="default">平稳</Tag>;
};

// API调用函数
const getTrafficPrediction = async (params: {
  city?: string;
  days: number;
}): Promise<PredictionResponse> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/predictions/traffic',
    params,
  });
};

const getRevenuePrediction = async (params: {
  city?: string;
  days: number;
}): Promise<PredictionResponse> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/predictions/revenue',
    params,
  });
};

const getTrends = async (params: {
  city?: string;
}): Promise<TrendResponse> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/predictions/trends',
    params,
  });
};

const getAnomalies = async (params: {
  city?: string;
  threshold: number;
}): Promise<AnomalyResponse> => {
  return request({
    method: 'GET',
    url: '/api/v1/government/predictions/anomalies',
    params,
  });
};

export default function GovernmentPrediction() {
  const [city, setCity] = useState<string | undefined>();
  const [days, setDays] = useState(7);
  const [activeTab, setActiveTab] = useState('traffic');

  // 客流量预测
  const {
    data: trafficData,
    isLoading: trafficLoading,
    refetch: refetchTraffic,
  } = useQuery({
    queryKey: ['predictions', 'traffic', city, days],
    queryFn: async () => {
      return getTrafficPrediction({ city, days });
    },
    enabled: activeTab === 'traffic',
  });

  // 收入预测
  const {
    data: revenueData,
    isLoading: revenueLoading,
    refetch: refetchRevenue,
  } = useQuery({
    queryKey: ['predictions', 'revenue', city, days],
    queryFn: async () => {
      return getRevenuePrediction({ city, days });
    },
    enabled: activeTab === 'revenue',
  });

  // 趋势分析
  const { data: trendsData, isLoading: trendsLoading, refetch: refetchTrends } = useQuery({
    queryKey: ['predictions', 'trends', city],
    queryFn: async () => {
      return getTrends({ city });
    },
    enabled: activeTab === 'trends',
  });

  // 异常检测
  const { data: anomaliesData, isLoading: anomaliesLoading, refetch: refetchAnomalies } = useQuery({
    queryKey: ['predictions', 'anomalies', city],
    queryFn: async () => {
      return getAnomalies({ city, threshold: 2.0 });
    },
    enabled: activeTab === 'anomalies',
  });

  const currentData = trafficData?.data || revenueData?.data;
  const isLoading = activeTab === 'traffic' ? trafficLoading : activeTab === 'revenue' ? revenueLoading : activeTab === 'trends' ? trendsLoading : anomaliesLoading;

  // 客流量预测图表配置
  const trafficChartOption = useMemo(() => {
    if (!currentData?.predictions) return {};

    const dates = currentData.predictions.map((p) => p.date);
    const values = currentData.predictions.map((p) => p.predicted);
    const upper = currentData.predictions.map((p) => p.upper);
    const lower = currentData.predictions.map((p) => p.lower);

    return {
      title: {
        text: `${currentData.city}客流量预测`,
        left: 'center',
      },
      tooltip: {
        trigger: 'axis',
        formatter: (params: any) => {
          const date = params[0]?.axisValue;
          const value = params[0]?.data;
          const upperVal = params[1]?.data;
          const lowerVal = params[2]?.data;
          return `${date}<br/>预测: ${Math.round(value)}<br/>上限: ${Math.round(upperVal)}<br/>下限: ${Math.round(lowerVal)}`;
        },
      },
      legend: {
        data: ['预测值', '置信区间上限', '置信区间下限'],
        bottom: 10,
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '15%',
        containLabel: true,
      },
      xAxis: {
        type: 'category',
        data: dates,
        axisLabel: { rotate: 45 },
      },
      yAxis: {
        type: 'value',
        name: '客流量',
      },
      series: [
        {
          name: '预测值',
          type: 'line',
          data: values,
          smooth: true,
          lineStyle: { width: 3 },
          itemStyle: { color: '#1890ff' },
        },
        {
          name: '置信区间上限',
          type: 'line',
          data: upper,
          smooth: true,
          lineStyle: { type: 'dashed', opacity: 0.5 },
          itemStyle: { color: '#52c41a' },
        },
        {
          name: '置信区间下限',
          type: 'line',
          data: lower,
          smooth: true,
          lineStyle: { type: 'dashed', opacity: 0.5 },
          itemStyle: { color: '#ff4d4f' },
          areaStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(24, 144, 255, 0.1)' },
                { offset: 1, color: 'rgba(24, 144, 255, 0.05)' },
              ],
            },
          },
        },
      ],
    };
  }, [currentData]);

  // 趋势分析表格列
  const trendColumns = [
    {
      title: '城市',
      dataIndex: 'city',
      key: 'city',
      render: (text: string, record: any) => <Text strong>{text}</Text>,
    },
    {
      title: '客流趋势',
      dataIndex: 'traffic_trend',
      key: 'traffic_trend',
      render: (trend: string) => <TrendTag trend={trend} />,
    },
    {
      title: '收入趋势',
      dataIndex: 'revenue_trend',
      key: 'revenue_trend',
      render: (trend: string) => <TrendTag trend={trend} />,
    },
    {
      title: '增长率',
      dataIndex: 'growth_rate',
      key: 'growth_rate',
      render: (rate: number) => (
        <Text style={{ color: rate > 0 ? '#52c41a' : rate < 0 ? '#ff4d4f' : '#8c8c8c' }}>
          {rate > 0 ? '+' : ''}{rate.toFixed(2)}%
        </Text>
      ),
    },
    {
      title: '平均客流',
      dataIndex: 'avg_traffic',
      key: 'avg_traffic',
      render: (value: number) => Math.round(value).toLocaleString(),
    },
    {
      title: '峰值客流',
      dataIndex: 'peak_traffic',
      key: 'peak_traffic',
      render: (value: number) => Math.round(value).toLocaleString(),
    },
  ];

  // 异常表格列
  const anomalyColumns = [
    {
      title: '城市',
      dataIndex: 'city',
      key: 'city',
      render: (text: string) => <Text strong>{text}</Text>,
    },
    {
      title: '日期',
      dataIndex: 'date',
      key: 'date',
    },
    {
      title: '实际值',
      dataIndex: 'value',
      key: 'value',
      render: (value: number) => Math.round(value).toLocaleString(),
    },
    {
      title: '期望值',
      dataIndex: 'expected',
      key: 'expected',
      render: (value: number) => Math.round(value).toLocaleString(),
    },
    {
      title: '偏差程度',
      dataIndex: 'deviation',
      key: 'deviation',
      render: (deviation: number) => (
        <Tag color={deviation > 3 ? 'error' : deviation > 2 ? 'warning' : 'default'}>
          {deviation.toFixed(2)}σ
        </Tag>
      ),
    },
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      render: (type: string) => (
        <Tag color={type === 'high' ? 'error' : 'warning'}>
          {type === 'high' ? '异常偏高' : '异常偏低'}
        </Tag>
      ),
    },
  ];

  const trendDataSource = trendsData?.data?.cities
    ? Object.entries(trendsData.data.cities).map(([city, data]: [string, any]) => ({
        key: city,
        city,
        ...data,
      }))
    : [];

  const anomalyDataSource = anomaliesData?.data?.anomalies || [];

  return (
    <div style={{ padding: '24px', background: '#f0f2f5', minHeight: '100vh' }}>
      <Card>
        <Title level={2}>
          <LineChartOutlined style={{ color: '#1890ff', marginRight: 12 }} />
          预测分析
        </Title>
        <Paragraph type="secondary">
          基于历史数据和机器学习模型，为政府决策提供客流量、收入预测和趋势分析
        </Paragraph>

        {/* 控制面板 */}
        <Card size="small" style={{ marginBottom: 24, background: '#fafafa' }}>
          <Row gutter={[16, 16]} align="middle">
            <Col span={6}>
              <Text strong>城市：</Text>
              <Select
                style={{ width: '100%', marginTop: 8 }}
                value={city}
                onChange={setCity}
                options={CITY_OPTIONS}
              />
            </Col>
            <Col span={6}>
              <Text strong>预测天数：</Text>
              <Select
                style={{ width: '100%', marginTop: 8 }}
                value={days}
                onChange={setDays}
                options={[
                  { label: '7天', value: 7 },
                  { label: '30天', value: 30 },
                  { label: '90天', value: 90 },
                ]}
              />
            </Col>
            <Col span={12}>
              <Space>
                <Button
                  type="primary"
                  onClick={() => {
                    if (activeTab === 'traffic') refetchTraffic();
                    else if (activeTab === 'revenue') refetchRevenue();
                    else if (activeTab === 'trends') refetchTrends();
                    else refetchAnomalies();
                  }}
                  icon={<ReloadOutlined />}
                >
                  刷新数据
                </Button>
                <Tooltip title="预测模型使用移动平均和线性回归算法，置信区间为95%">
                  <Button icon={<InfoCircleOutlined />}>模型说明</Button>
                </Tooltip>
              </Space>
            </Col>
          </Row>
        </Card>

        {/* 内容标签页 */}
        <Tabs
          activeKey={activeTab}
          onChange={setActiveTab}
          items={[
            // 客流量预测
            {
              key: 'traffic',
              label: '客流量预测',
              children: (
                <Spin spinning={isLoading}>
                  {currentData && (
                    <>
                      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
                        <Col span={6}>
                          <Card>
                            <Statistic
                              title="预测区域"
                              value={currentData.city}
                              valueStyle={{ color: '#1890ff' }}
                            />
                          </Card>
                        </Col>
                        <Col span={6}>
                          <Card>
                            <Statistic
                              title="预测天数"
                              value={currentData.days}
                              suffix="天"
                              valueStyle={{ color: '#52c41a' }}
                            />
                          </Card>
                        </Col>
                        <Col span={6}>
                          <Card>
                            <Statistic
                              title="预测总量"
                              value={Math.round(currentData.total)}
                              valueStyle={{ color: '#722ed1' }}
                            />
                          </Card>
                        </Col>
                        <Col span={6}>
                          <Card>
                            <Statistic
                              title="日均客流"
                              value={Math.round(currentData.average)}
                              valueStyle={{ color: '#fa8c16' }}
                            />
                          </Card>
                        </Col>
                      </Row>

                      <Card title="趋势分析" style={{ marginBottom: 16 }}>
                        <Space size="large">
                          <div>
                            <Text type="secondary">趋势方向：</Text>
                            <TrendIcon trend={currentData.trend} />
                            <TrendTag trend={currentData.trend} />
                          </div>
                        </Space>
                      </Card>

                      <Card title="预测图表">
                        <ReactECharts option={trafficChartOption} style={{ height: 400 }} />
                      </Card>
                    </>
                  )}
                </Spin>
              ),
            },
            // 收入预测
            {
              key: 'revenue',
              label: '收入预测',
              children: (
                <Spin spinning={isLoading}>
                  {currentData && (
                    <>
                      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
                        <Col span={8}>
                          <Card>
                            <Statistic
                              title="预测区域"
                              value={currentData.city}
                              valueStyle={{ color: '#1890ff' }}
                            />
                          </Card>
                        </Col>
                        <Col span={8}>
                          <Card>
                            <Statistic
                              title="预测总收入"
                              value={Math.round(currentData.total)}
                              prefix="¥"
                              valueStyle={{ color: '#52c41a' }}
                            />
                          </Card>
                        </Col>
                        <Col span={8}>
                          <Card>
                            <Statistic
                              title="日均收入"
                              value={Math.round(currentData.average)}
                              prefix="¥"
                              valueStyle={{ color: '#fa8c16' }}
                            />
                          </Card>
                        </Col>
                      </Row>

                      <Alert
                        message="收入预测说明"
                        description="收入预测基于客流量预测和人均消费模型计算，考虑季节性和周末效应。"
                        type="info"
                        showIcon
                        style={{ marginBottom: 16 }}
                      />

                      <Card title="收入预测趋势">
                        <ReactECharts option={trafficChartOption} style={{ height: 400 }} />
                      </Card>
                    </>
                  )}
                </Spin>
              ),
            },
            // 趋势分析
            {
              key: 'trends',
              label: '趋势分析',
              children: (
                <Spin spinning={isLoading}>
                  <Alert
                    message="趋势分析说明"
                    description="基于最近30天的历史数据，分析各城市客流量和收入的趋势方向和增长率。"
                    type="info"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />

                  <Card>
                    <Table
                      columns={trendColumns}
                      dataSource={trendDataSource}
                      pagination={false}
                      size="middle"
                    />
                  </Card>
                </Spin>
              ),
            },
            // 异常检测
            {
              key: 'anomalies',
              label: '异常检测',
              children: (
                <Spin spinning={isLoading}>
                  <Alert
                    message="异常检测说明"
                    description="使用Z-score方法检测客流异常值，阈值设为2.0（即偏离期望值2个标准差以上）。"
                    type="warning"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />

                  <Card>
                    {anomalyDataSource.length === 0 ? (
                      <Alert message="未检测到异常值" type="success" showIcon />
                    ) : (
                      <Table
                        columns={anomalyColumns}
                        dataSource={anomalyDataSource}
                        pagination={{ pageSize: 10 }}
                        size="middle"
                      />
                    )}
                  </Card>
                </Spin>
              ),
            },
          ]}
        />
      </Card>
    </div>
  );
}
