/**
 * 政府端 - 热力图分析组件
 */
import { useState } from 'react';
import {
  Card,
  Row,
  Col,
  Typography,
  Table,
  Tag,
  Select,
  Radio,
  Statistic,
  Alert,
  Space,
} from 'antd';
import {
  FireOutlined,
  EnvironmentOutlined,
  UserOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { getHeatmapData, getRegionalAnalysis } from '../../services/governmentApi';
import ReactECharts from 'echarts-for-react';

const { Title, Text } = Typography;

export default function GovernmentHeatmap() {
  const [viewMode, setViewMode] = useState<'city' | 'spot'>('city');
  const [dataType, setDataType] = useState<'current' | 'forecast'>('current');

  // 获取热力图数据
  const { data: heatmapData, isLoading, error, isError } = useQuery({
    queryKey: ['heatmap-data'],
    queryFn: () => getHeatmapData(),
    retry: 2,
    staleTime: 30000, // 30秒内不重新获取
  });

  // 获取区域分析数据
  const { data: regionalData } = useQuery({
    queryKey: ['regional-analysis'],
    queryFn: () => getRegionalAnalysis(),
    retry: 1,
  });

  const heatmap = heatmapData?.data;
  const regional = regionalData?.data;

  // 调试日志
  console.log('[Heatmap Debug] ===== 热力图数据调试 =====');
  console.log('[Heatmap Debug] heatmapData:', heatmapData);
  console.log('[Heatmap Debug] heatmap:', heatmap);
  console.log('[Heatmap Debug] city_level:', heatmap?.city_level);
  console.log('[Heatmap Debug] city_level length:', heatmap?.city_level?.length || 0);
  console.log('[Heatmap Debug] isLoading:', isLoading);
  console.log('[Heatmap Debug] isError:', isError);
  console.log('[Heatmap Debug] error:', error);

  // 如果数据存在，打印第一条数据
  if (heatmap?.city_level && heatmap.city_level.length > 0) {
    console.log('[Heatmap Debug] First city data:', heatmap.city_level[0]);
    console.log('[Heatmap Debug] Mapped data sample:', heatmap.city_level.map((c: any) => ({
      name: c.city,
      value: [c.lon, c.lat, c.value],
    })));
  }

  // 城市级别热力图数据（散点图模拟）
  const cityHeatmapOption = {
    backgroundColor: '#f5f5f5',
    title: {
      text: '山西省客流分布热力图',
      left: 'center',
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        if (params.data) {
          return `${params.data.name}<br/>客流量: ${params.data.value[2].toLocaleString()}人`;
        }
        return params.name;
      },
    },
    visualMap: {
      min: 0,
      max: 6000,
      text: ['高', '低'],
      calculable: true,
      inRange: {
        color: ['#50a3ba', '#eac736', '#d94e5d'],
      },
      orient: 'horizontal',
      left: 'center',
      bottom: 10,
    },
    geo: {
      map: '山西',
      roam: true,
      label: {
        show: true,
        fontSize: 10,
      },
      itemStyle: {
        areaColor: '#f3f3f3',
        borderColor: '#999',
      },
      emphasis: {
        itemStyle: {
          areaColor: '#ffd700',
        },
      },
    },
    series: [
      {
        type: 'effectScatter',
        coordinateSystem: 'geo',
        data: heatmap?.city_level?.map((city: any) => ({
          name: city.city,
          value: [city.lon, city.lat, city.value],
        })) || [],
        symbolSize: (val: number[]) => Math.sqrt(val[2]) / 3,
        showEffectOn: 'render',
        rippleEffect: {
          brushType: 'stroke',
        },
        itemStyle: {
          color: '#f4e925',
          shadowBlur: 10,
          shadowColor: '#333',
        },
      },
    ],
  };

  // 简化版热力图（使用散点图）
  const simpleScatterOption = {
    title: {
      text: viewMode === 'city' ? '城市客流分布' : '景区客流分布',
      left: 'center',
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const data = params.data as any;
        return `${data.name}<br/>经度: ${data.value[0].toFixed(2)}°<br/>纬度: ${data.value[1].toFixed(2)}°<br/>客流量: ${data.visitors?.toLocaleString() || 0}人`;
      },
    },
    xAxis: {
      type: 'value',
      name: '经度',
      min: 110,
      max: 115,
    },
    yAxis: {
      type: 'value',
      name: '纬度',
      min: 34,
      max: 41,
    },
    visualMap: {
      min: 0,
      max: 6000,
      text: ['高', '低'],
      calculable: true,
      inRange: {
        color: ['#50a3ba', '#eac736', '#d94e5d'],
      },
      orient: 'horizontal',
      left: 'center',
      bottom: 10,
      show: true,
    },
    series: [
      {
        type: 'scatter',
        coordinateSystem: 'cartesian2d',
        symbolSize: (data: any) => {
          const visitors = data[2] || data.visitors || 0;
          return Math.max(10, Math.sqrt(visitors) / 2);
        },
        data:
          viewMode === 'city'
            ? heatmap?.city_level?.map((c: any) => ({
                name: c.city,
                value: [c.lon, c.lat],
                visitors: c.value,
              })) || []
            : heatmap?.spot_level?.map((s: any) => ({
                name: s.name,
                value: [s.lon, s.lat],
                visitors: s.value,
              })) || [],
        itemStyle: {
          shadowBlur: 10,
          shadowColor: 'rgba(120, 36, 50, 0.5)',
          shadowOffsetY: 5,
        },
        emphasis: {
          itemStyle: {
            color: '#ff0000',
            borderColor: '#333',
            borderWidth: 2,
          },
        },
      },
    ],
  };

  // 客流流动表格列
  const flowColumns = [
    {
      title: '出发地',
      dataIndex: 'from',
      key: 'from',
    },
    {
      title: '目的地',
      dataIndex: 'to',
      key: 'to',
    },
    {
      title: '客流量',
      dataIndex: 'count',
      key: 'count',
      render: (value: number) => (
        <Statistic
          value={value}
          valueStyle={{ fontSize: 14 }}
        />
      ),
    },
  ];

  // 区域排名表格列
  const rankingColumns = [
    {
      title: '排名',
      dataIndex: 'rank',
      key: 'rank',
      width: 80,
      render: (rank: number) => (
        <Tag color={rank <= 3 ? 'red' : 'blue'}>{rank}</Tag>
      ),
    },
    {
      title: '城市',
      dataIndex: 'city',
      key: 'city',
    },
    {
      title: '客流量',
      dataIndex: 'visitors',
      key: 'visitors',
      render: (value: number) => value.toLocaleString(),
      sorter: (a: any, b: any) => a.visitors - b.visitors,
    },
    {
      title: '满意度',
      dataIndex: 'satisfaction',
      key: 'satisfaction',
      render: (value: number) => (
        <Tag color={value >= 4.6 ? 'success' : 'processing'}>
          {value.toFixed(1)}
        </Tag>
      ),
      sorter: (a: any, b: any) => a.satisfaction - b.satisfaction,
    },
  ];

  // 经济影响统计
  const economicImpact = regional?.economic_impact;

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Row gutter={8} style={{ marginBottom: 8, flex: 1, minHeight: 0, overflow: 'hidden' }}>
        <Col span={24} style={{ display: 'flex', flexDirection: 'column', minHeight: 0 }}>
          <Card
            title={
              <Space>
                <FireOutlined />
                <span>客流热力图分析</span>
              </Space>
            }
            extra={
              <Radio.Group value={viewMode} onChange={(e) => setViewMode(e.target.value)}>
                <Radio.Button value="city">城市视图</Radio.Button>
                <Radio.Button value="spot">景区视图</Radio.Button>
              </Radio.Group>
            }
            bodyStyle={{ padding: 16, height: '100%', display: 'flex', flexDirection: 'column' }}
            style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
          >
            {isLoading && (
              <div style={{ textAlign: 'center', padding: '40px', color: '#1890ff' }}>
                加载热力图数据中...
              </div>
            )}
            {isError && (
              <div style={{ textAlign: 'center', padding: '40px', color: '#ff4d4f' }}>
                数据加载失败: {error?.message || '未知错误'}
                <br />
                <small style={{ color: '#8c8c8c' }}>请检查浏览器控制台获取详细信息</small>
              </div>
            )}
            {!isLoading && !isError && (!heatmap?.city_level || heatmap.city_level.length === 0) && (
              <div style={{ textAlign: 'center', padding: '40px', color: '#faad14' }}>
                暂无热力图数据
                <br />
                <small style={{ color: '#8c8c8c' }}>请确认后端服务正常运行</small>
              </div>
            )}
            <div style={{ flex: 1, minHeight: 350, display: isLoading || isError ? 'none' : 'block' }}>
              <ReactECharts option={simpleScatterOption} style={{ height: '100%', width: '100%' }} />
            </div>
            <Alert
              message="数据说明"
              description="热力图基于运营商位置信令数据生成，反映各地区实时客流分布情况。圆点越大表示客流量越大，颜色越红表示客流密度越高。"
              type="info"
              showIcon
              style={{ marginTop: 12, flexShrink: 0 }}
            />
          </Card>
        </Col>
      </Row>

      {/* 经济影响统计 */}
      {economicImpact && (
        <Row gutter={8} style={{ marginBottom: 8, flexShrink: 0 }}>
          <Col xs={24} sm={12} md={6}>
            <Card bodyStyle={{ padding: '12px 16px' }}>
              <Statistic
                title="旅游总收入"
                value={economicImpact.total_revenue}
                prefix="¥"
                suffix="元"
                valueStyle={{ color: '#1890ff', fontSize: 18 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card bodyStyle={{ padding: '12px 16px' }}>
              <Statistic
                title="住宿收入"
                value={economicImpact.accommodation_revenue}
                prefix="¥"
                suffix="元"
                valueStyle={{ color: '#52c41a', fontSize: 18 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card bodyStyle={{ padding: '12px 16px' }}>
              <Statistic
                title="餐饮收入"
                value={economicImpact.catering_revenue}
                prefix="¥"
                suffix="元"
                valueStyle={{ color: '#faad14', fontSize: 18 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card bodyStyle={{ padding: '12px 16px' }}>
              <Statistic
                title="门票收入"
                value={economicImpact.ticket_revenue}
                prefix="¥"
                suffix="元"
                valueStyle={{ color: '#f5222d', fontSize: 18 }}
              />
            </Card>
          </Col>
        </Row>
      )}

      <Row gutter={8} style={{ flexShrink: 0 }}>
        {/* 客流流动分析 */}
        <Col xs={24} lg={12}>
          <Card
            title="跨区域客流流动"
            extra={<Tag color="blue">TOP 5</Tag>}
            bodyStyle={{ padding: 0, maxHeight: 280, overflow: 'auto' }}
          >
            <Table
              columns={flowColumns}
              dataSource={regional?.visitor_flow || []}
              rowKey={(record) => `${record.from}-${record.to}`}
              pagination={false}
              size="small"
            />
          </Card>
        </Col>

        {/* 区域排名 */}
        <Col xs={24} lg={12}>
          <Card
            title="区域排名"
            extra={<Tag color="orange">按客流量</Tag>}
            bodyStyle={{ padding: 0, maxHeight: 280, overflow: 'auto' }}
          >
            <Table
              columns={rankingColumns}
              dataSource={regional?.regional_ranking || []}
              rowKey="rank"
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
