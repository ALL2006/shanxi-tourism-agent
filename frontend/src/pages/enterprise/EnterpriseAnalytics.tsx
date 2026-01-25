/**
 * 企业端 - 客户分析组件
 */
import { useState } from 'react';
import {
  Card,
  Row,
  Col,
  Typography,
  Statistic,
  Progress,
  Table,
  Tag,
  List,
  Alert,
  Space,
  Empty,
  Spin,
} from 'antd';
import {
  UserOutlined,
  ClockCircleOutlined,
  DollarOutlined,
  PieChartOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { getCustomerAnalytics, getMarketingAnalysis } from '../../services/enterpriseApi';
import ReactECharts from 'echarts-for-react';

const { Title, Text, Paragraph } = Typography;

export default function EnterpriseAnalytics() {
  const [selectedMetric, setSelectedMetric] = useState('overview');

  // 获取客户分析数据
  const { data: customerData, isLoading: isLoadingCustomer } = useQuery({
    queryKey: ['customer-analytics'],
    queryFn: () => getCustomerAnalytics(),
  });

  // 获取营销分析数据
  const { data: marketingData, isLoading: isLoadingMarketing } = useQuery({
    queryKey: ['marketing-analysis'],
    queryFn: () => getMarketingAnalysis(),
  });

  const analytics = customerData?.data;
  const marketing = marketingData?.data;

  // 客源地分布图表
  const sourceDistributionOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}%',
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center',
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2,
        },
        label: {
          show: false,
          position: 'center',
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 20,
            fontWeight: 'bold',
          },
        },
        labelLine: {
          show: false,
        },
        data: analytics?.customer_sources?.map((s: any) => ({
          value: s.percentage,
          name: s.region,
        })) || [],
      },
    ],
  };

  // 年龄分布图表
  const ageDistributionOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow',
      },
    },
    xAxis: {
      type: 'category',
      data: analytics?.age_distribution?.map((a: any) => a.range) || [],
    },
    yAxis: {
      type: 'value',
      name: '占比(%)',
      max: 40,
    },
    series: [
      {
        type: 'bar',
        data:
          analytics?.age_distribution?.map((a: any) => ({
            value: a.percentage,
            itemStyle: {
              color:
                a.range === '26-35' || a.range === '36-45'
                  ? '#1890ff'
                  : '#52c41a',
            },
          })) || [],
        label: {
          show: true,
          position: 'top',
          formatter: '{c}%',
        },
      },
    ],
  };

  // 偏好分布图表
  const preferencesOption = {
    tooltip: {
      trigger: 'item',
    },
    series: [
      {
        type: 'pie',
        radius: '70%',
        data:
          analytics?.preferences?.map((p: any) => ({
            value: p.percentage,
            name: p.category,
          })) || [],
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)',
          },
        },
      },
    ],
  };

  // 营销机会表格列
  const opportunitiesColumns = [
    {
      title: '机会名称',
      dataIndex: 'title',
      key: 'title',
    },
    {
      title: '潜力评估',
      dataIndex: 'potential',
      key: 'potential',
      render: (potential: string) => {
        const color =
          potential === '极高'
            ? 'red'
            : potential === '高'
            ? 'orange'
            : 'blue';
        return <Tag color={color}>{potential}</Tag>;
      },
    },
    {
      title: '预期ROI',
      dataIndex: 'expected_roi',
      key: 'expected_roi',
      render: (roi: string) => (
        <Tag color="success" icon={<PieChartOutlined />}>
          {roi}
        </Tag>
      ),
    },
    {
      title: '建议措施',
      dataIndex: 'suggestion',
      key: 'suggestion',
      ellipsis: true,
    },
  ];

  // 渠道表现表格列
  const channelColumns = [
    {
      title: '渠道',
      dataIndex: 'channel',
      key: 'channel',
    },
    {
      title: '转化率',
      dataIndex: 'conversion',
      key: 'conversion',
      render: (value: number) => (
        <Statistic
          value={value}
          suffix="%"
          precision={1}
          valueStyle={{ fontSize: 14 }}
        />
      ),
    },
    {
      title: '趋势',
      dataIndex: 'trend',
      key: 'trend',
      render: (trend: string) => (
        <Tag color={trend.startsWith('+') ? 'success' : 'error'}>
          {trend}
        </Tag>
      ),
    },
  ];

  if (isLoadingCustomer || isLoadingMarketing) {
    return (
      <div style={{ textAlign: 'center', padding: 100 }}>
        <Spin size="large" tip="加载分析数据中..." />
      </div>
    );
  }

  return (
    <div>
      {/* 核心指标 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic
              title="平均停留天数"
              value={analytics?.avg_stay_days || 0}
              precision={1}
              prefix={<ClockCircleOutlined />}
              suffix="天"
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic
              title="人均消费"
              value={analytics?.avg_spend || 0}
              prefix="¥"
              suffix="元"
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic
              title="营销机会"
              value={marketing?.opportunities?.length || 0}
              prefix={<UserOutlined />}
              suffix="个"
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
      </Row>

      {/* 客户画像分析 */}
      <Card
        title="客户画像分析"
        style={{ marginBottom: 24 }}
        extra={<Tag color="blue">数据洞察</Tag>}
      >
        <Row gutter={24}>
          {/* 客源地分布 */}
          <Col xs={24} lg={8}>
            <Title level={5}>客源地分布</Title>
            <ReactECharts
              option={sourceDistributionOption}
              style={{ height: 280 }}
            />
            <List
              size="small"
              dataSource={analytics?.customer_sources || []}
              renderItem={(item: any) => (
                <List.Item>
                  <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                    <Text>{item.region}</Text>
                    <Text strong>{item.percentage}%</Text>
                  </Space>
                </List.Item>
              )}
            />
          </Col>

          {/* 年龄分布 */}
          <Col xs={24} lg={8}>
            <Title level={5}>年龄分布</Title>
            <ReactECharts
              option={ageDistributionOption}
              style={{ height: 280 }}
            />
            <Alert
              message="主力客群"
              description="26-45岁客群占比65%，是核心消费群体"
              type="info"
              showIcon
              style={{ marginTop: 8 }}
            />
          </Col>

          {/* 兴趣偏好 */}
          <Col xs={24} lg={8}>
            <Title level={5}>兴趣偏好</Title>
            <ReactECharts
              option={preferencesOption}
              style={{ height: 280 }}
            />
            <Paragraph type="secondary" style={{ marginTop: 8, fontSize: 12 }}>
              古建筑和自然风光是最受欢迎的旅游主题，占比达75%
            </Paragraph>
          </Col>
        </Row>
      </Card>

      {/* 营销分析 */}
      <Row gutter={16}>
        <Col xs={24} lg={12}>
          <Card
            title="营销机会分析"
            extra={<Tag color="orange">AI推荐</Tag>}
            style={{ marginBottom: 16, height: '100%' }}
          >
            <Table
              columns={opportunitiesColumns}
              dataSource={marketing?.opportunities || []}
              rowKey="title"
              pagination={false}
              size="small"
            />
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card
            title="渠道表现分析"
            extra={<Tag color="blue">效果追踪</Tag>}
            style={{ marginBottom: 16, height: '100%' }}
          >
            <Table
              columns={channelColumns}
              dataSource={marketing?.channel_performance || []}
              rowKey="channel"
              pagination={false}
              size="small"
            />
            <Alert
              message="优化建议"
              description="直接预订渠道转化率最高，社交媒体增长最快，建议加大投入"
              type="success"
              showIcon
              style={{ marginTop: 16 }}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
