/**
 * 游客端 - 智能推荐页面
 */
import { useState, useMemo } from 'react';
import { useTranslation } from 'react-i18next';
import {
  Card,
  Row,
  Col,
  Typography,
  Tag,
  Rate,
  Button,
  Space,
  Empty,
  Spin,
  message,
  Select,
  Slider,
  Tabs,
  Divider,
  Progress,
  Tooltip,
} from 'antd';
import {
  ThunderboltOutlined,
  HeartOutlined,
  LikeOutlined,
  DislikeOutlined,
  EnvironmentOutlined,
  StarOutlined,
  InfoCircleOutlined,
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { request } from '../../services/api';
import type { ApiResponse } from '../../services/api';

const { Title, Text, Paragraph } = Typography;

// 类型定义
interface RecommendationItem {
  id: string;
  name: string;
  type: string;
  tags: string[];
  rating: number;
  price?: number;
  confidence: number;
  reason: string;
}

interface RecommendResponse {
  success: boolean;
  data: RecommendationItem[];
  message: string;
}

// 用户ID（实际应用中从登录状态获取）
const getUserId = () => {
  let userId = localStorage.getItem('user_id');
  if (!userId) {
    userId = `user_${Date.now()}`;
    localStorage.setItem('user_id', userId);
  }
  return userId;
};

// API调用函数
const getRecommendations = async (
  type: 'attractions' | 'food' | 'hotels',
  params: {
    user_id: string;
    preferences?: string;
    location?: string | undefined;
    budget?: string;
    limit: number;
  }
): Promise<RecommendResponse> => {
  return request<RecommendationItem[]>({
    method: 'POST',
    url: `/api/v1/tourist/recommendations/${type}`,
    params,
  });
};

const submitFeedback = async (
  params: {
    user_id: string;
    item_id: string;
    rating: number;
    item_type: string;
  }
): Promise<{ success: boolean; message: string }> => {
  return request({
    method: 'POST',
    url: '/api/v1/tourist/recommendations/feedback',
    params,
  });
};

export default function TouristRecommendations() {
  const { t } = useTranslation();
  const userId = getUserId();
  const queryClient = useQueryClient();

  // 状态
  const [activeTab, setActiveTab] = useState('attractions');
  const [preferences, setPreferences] = useState<string[]>([]);
  const [location, setLocation] = useState<string | undefined>();
  const [budget, setBudget] = useState<string>('medium');
  const [limit, setLimit] = useState(10);

  // 景点推荐
  const {
    data: attractionData,
    isLoading: attractionsLoading,
    refetch: refetchAttractions,
  } = useQuery({
    queryKey: ['recommendations', 'attractions', userId, preferences, location, budget, limit],
    queryFn: async () => {
      return getRecommendations('attractions', {
        user_id: userId,
        preferences: preferences.join(','),
        location,
        budget,
        limit,
      });
    },
    enabled: activeTab === 'attractions',
  });

  // 美食推荐
  const {
    data: foodData,
    isLoading: foodLoading,
    refetch: refetchFood,
  } = useQuery({
    queryKey: ['recommendations', 'food', userId, preferences, location, limit],
    queryFn: async () => {
      return getRecommendations('food', {
        user_id: userId,
        preferences: preferences.join(','),
        location,
        limit,
      });
    },
    enabled: activeTab === 'food',
  });

  // 酒店推荐
  const {
    data: hotelData,
    isLoading: hotelsLoading,
    refetch: refetchHotels,
  } = useQuery({
    queryKey: ['recommendations', 'hotels', userId, location, budget, limit],
    queryFn: async () => {
      return getRecommendations('hotels', {
        user_id: userId,
        location,
        budget,
        limit,
      });
    },
    enabled: activeTab === 'hotels',
  });

  // 提交反馈
  const feedbackMutation = useMutation({
    mutationFn: async ({ itemId, rating, itemType }: { itemId: string; rating: number; itemType: string }) => {
      return submitFeedback({
        user_id: userId,
        item_id: itemId,
        rating,
        item_type: itemType,
      });
    },
    onSuccess: () => {
      message.success(t('tourist.recommendations.feedbackSuccess'));
      queryClient.invalidateQueries({ queryKey: ['recommendations'] });
    },
  });

  // 获取当前数据
  const getCurrentData = () => {
    switch (activeTab) {
      case 'attractions':
        return attractionData?.data || [];
      case 'food':
        return foodData?.data || [];
      case 'hotels':
        return hotelData?.data || [];
      default:
        return [];
    }
  };

  const getCurrentLoading = () => {
    switch (activeTab) {
      case 'attractions':
        return attractionsLoading;
      case 'food':
        return foodLoading;
      case 'hotels':
        return hotelsLoading;
      default:
        return false;
    }
  };

  // 获取当前类型
  const getCurrentType = () => {
    return activeTab === 'hotels' ? 'hotel' : activeTab.slice(0, -1); // attraction, food
  };

  // 偏好选项
  const preferenceOptions = useMemo(() => [
    { label: t('options.preferences.historyCulture'), value: '历史' },
    { label: t('options.preferences.naturalScenery'), value: '自然' },
    { label: t('options.preferences.food'), value: '美食' },
    { label: t('options.preferences.scenic5A'), value: '5A景区' },
    { label: t('options.preferences.heritage'), value: '遗产' },
    { label: t('options.preferences.culture'), value: '文化' },
  ], [t]);

  // 城市选项
  const cityOptions = useMemo(() => [
    { label: t('tourist.recommendations.all'), value: undefined },
    { label: t('options.cities.taiyuan'), value: '太原' },
    { label: t('options.cities.datong'), value: '大同' },
    { label: t('options.cities.pingyao'), value: '平遥' },
    { label: t('options.cities.jinzhong'), value: '晋中' },
    { label: t('options.cities.xinzhou'), value: '忻州' },
    { label: t('options.cities.linfen'), value: '临汾' },
    { label: t('options.cities.yuncheng'), value: '运城' },
    { label: t('options.cities.jincheng'), value: '晋城' },
    { label: t('options.cities.changzhi'), value: '长治' },
  ], [t]);

  const items = getCurrentData();
  const loading = getCurrentLoading();

  return (
    <div style={{ padding: '24px', background: '#f0f2f5', minHeight: '100vh' }}>
      <Card>
        <Title level={2}>
          <ThunderboltOutlined style={{ color: '#1890ff', marginRight: 12 }} />
          {t('tourist.recommendations.title')}
        </Title>
        <Paragraph type="secondary">
          {t('tourist.recommendations.description')}
        </Paragraph>

        <Divider />

        {/* 筛选条件 */}
        <Card size="small" style={{ marginBottom: 24, background: '#fafafa' }}>
          <Row gutter={[16, 16]} align="middle">
            <Col span={6}>
              <Text strong>{t('tourist.recommendations.filterPreferences')}</Text>
              <Select
                mode="multiple"
                style={{ width: '100%', marginTop: 8 }}
                placeholder={t('tourist.recommendations.filterPreferencesPlaceholder')}
                value={preferences}
                onChange={setPreferences}
                options={preferenceOptions}
                maxTagCount={2}
              />
            </Col>
            <Col span={4}>
              <Text strong>{t('tourist.recommendations.filterCity')}</Text>
              <Select
                style={{ width: '100%', marginTop: 8 }}
                placeholder={t('tourist.recommendations.filterCityPlaceholder')}
                value={location}
                onChange={setLocation}
                options={cityOptions}
              />
            </Col>
            <Col span={4}>
              <Text strong>{t('tourist.recommendations.filterBudget')}</Text>
              <Select
                style={{ width: '100%', marginTop: 8 }}
                value={budget}
                onChange={setBudget}
                options={[
                  { label: t('tourist.recommendations.budgetOptions.low'), value: 'low' },
                  { label: t('tourist.recommendations.budgetOptions.medium'), value: 'medium' },
                  { label: t('tourist.recommendations.budgetOptions.high'), value: 'high' },
                ]}
              />
            </Col>
            <Col span={4}>
              <Text strong>{t('tourist.recommendations.filterLimit')}</Text>
              <Slider
                min={5}
                max={20}
                value={limit}
                onChange={setLimit}
                marks={{ 5: '5', 10: '10', 15: '15', 20: '20' }}
              />
            </Col>
            <Col span={6}>
              <Button
                type="primary"
                size="large"
                block
                onClick={() => {
                  if (activeTab === 'attractions') refetchAttractions();
                  else if (activeTab === 'food') refetchFood();
                  else refetchHotels();
                }}
                icon={<ThunderboltOutlined />}
              >
                {t('tourist.recommendations.getRecommendations')}
              </Button>
            </Col>
          </Row>
        </Card>

        {/* 推荐内容 */}
        <Tabs
          activeKey={activeTab}
          onChange={setActiveTab}
          items={[
            {
              key: 'attractions',
              label: t('tourist.recommendations.attractionsTab'),
              children: (
                <Spin spinning={loading}>
                  {items.length === 0 && !loading ? (
                    <Empty description={t('tourist.recommendations.clickToGetRecommendations')} />
                  ) : (
                    <Row gutter={[16, 16]}>
                      {items.map((item) => (
                        <Col xs={24} sm={12} md={8} key={item.id}>
                          <Card
                            hoverable
                            cover={
                              <div
                                style={{
                                  height: 180,
                                  background: `linear-gradient(135deg, #667eea 0%, #764ba2 100%)`,
                                  display: 'flex',
                                  alignItems: 'center',
                                  justifyContent: 'center',
                                  color: 'white',
                                  fontSize: 32,
                                  fontWeight: 'bold',
                                }}
                              >
                                {item.name}
                              </div>
                            }
                          >
                            <div style={{ marginTop: 12 }}>
                              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                                <Title level={4} style={{ margin: 0 }}>
                                  {item.name}
                                </Title>
                                <Tooltip title={t('tourist.recommendations.confidenceTooltip')}>
                                  <Progress
                                    type="circle"
                                    percent={Math.round(item.confidence * 100)}
                                    width={50}
                                    strokeColor="#1890ff"
                                  />
                                </Tooltip>
                              </div>

                              {item.rating > 0 && (
                                <div style={{ marginBottom: 8 }}>
                                  <Rate disabled value={item.rating} allowHalf />
                                </div>
                              )}

                              <div style={{ marginBottom: 12 }}>
                                {item.tags.map((tag) => (
                                  <Tag key={tag} color="blue">
                                    {tag}
                                  </Tag>
                                ))}
                              </div>

                              <div
                                style={{
                                  background: '#f0f7ff',
                                  padding: '8px 12px',
                                  borderRadius: 4,
                                  marginBottom: 12,
                                }}
                              >
                                <InfoCircleOutlined style={{ color: '#1890ff', marginRight: 4 }} />
                                <Text type="secondary" style={{ fontSize: 12 }}>
                                  {item.reason}
                                </Text>
                              </div>

                              {item.price !== undefined && (
                                <div style={{ marginBottom: 12 }}>
                                  <Text strong style={{ color: '#ff4d4f', fontSize: 18 }}>
                                    ¥{item.price}
                                  </Text>
                                  <Text type="secondary"> {t('tourist.recommendations.perPerson')}</Text>
                                </div>
                              )}

                              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                                <Button
                                  icon={<LikeOutlined />}
                                  onClick={() => feedbackMutation.mutate({ itemId: item.id, rating: 5, itemType: getCurrentType() })}
                                >
                                  {t('tourist.recommendations.like')}
                                </Button>
                                <Button
                                  icon={<DislikeOutlined />}
                                  onClick={() => feedbackMutation.mutate({ itemId: item.id, rating: 2, itemType: getCurrentType() })}
                                >
                                  {t('tourist.recommendations.notInterested')}
                                </Button>
                              </Space>
                            </div>
                          </Card>
                        </Col>
                      ))}
                    </Row>
                  )}
                </Spin>
              ),
            },
            {
              key: 'food',
              label: t('tourist.recommendations.foodTab'),
              children: (
                <Spin spinning={loading}>
                  {items.length === 0 && !loading ? (
                    <Empty description={t('tourist.recommendations.clickToGetRecommendations')} />
                  ) : (
                    <Row gutter={[16, 16]}>
                      {items.map((item) => (
                        <Col xs={24} sm={12} md={8} key={item.id}>
                          <Card
                            hoverable
                            cover={
                              <div
                                style={{
                                  height: 150,
                                  background: `linear-gradient(135deg, #f093fb 0%, #f5576c 100%)`,
                                  display: 'flex',
                                  alignItems: 'center',
                                  justifyContent: 'center',
                                  color: 'white',
                                  fontSize: 24,
                                  fontWeight: 'bold',
                                }}
                              >
                                {item.name}
                              </div>
                            }
                          >
                            <div style={{ marginTop: 12 }}>
                              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                                <Title level={4} style={{ margin: 0 }}>
                                  {item.name}
                                </Title>
                                <Progress
                                  type="circle"
                                  percent={Math.round(item.confidence * 100)}
                                  width={50}
                                  strokeColor="#f5576c"
                                />
                              </div>

                              <div style={{ marginBottom: 12 }}>
                                {item.tags.map((tag) => (
                                  <Tag key={tag} color="pink">
                                    {tag}
                                  </Tag>
                                ))}
                              </div>

                              <div
                                style={{
                                  background: '#fff0f6',
                                  padding: '8px 12px',
                                  borderRadius: 4,
                                  marginBottom: 12,
                                }}
                              >
                                <InfoCircleOutlined style={{ color: '#f5576c', marginRight: 4 }} />
                                <Text type="secondary" style={{ fontSize: 12 }}>
                                  {item.reason}
                                </Text>
                              </div>

                              <Space>
                                <Button
                                  type="primary"
                                  icon={<LikeOutlined />}
                                  onClick={() => feedbackMutation.mutate({ itemId: item.id, rating: 5, itemType: 'food' })}
                                >
                                  {t('tourist.recommendations.like')}
                                </Button>
                                <Button
                                  icon={<DislikeOutlined />}
                                  onClick={() => feedbackMutation.mutate({ itemId: item.id, rating: 2, itemType: 'food' })}
                                >
                                  {t('tourist.recommendations.notInterested')}
                                </Button>
                              </Space>
                            </div>
                          </Card>
                        </Col>
                      ))}
                    </Row>
                  )}
                </Spin>
              ),
            },
            {
              key: 'hotels',
              label: t('tourist.recommendations.hotelsTab'),
              children: (
                <Spin spinning={loading}>
                  {items.length === 0 && !loading ? (
                    <Empty description={t('tourist.recommendations.clickToGetRecommendations')} />
                  ) : (
                    <Row gutter={[16, 16]}>
                      {items.map((item) => (
                        <Col xs={24} sm={12} md={8} key={item.id}>
                          <Card
                            hoverable
                            cover={
                              <div
                                style={{
                                  height: 150,
                                  background: `linear-gradient(135deg, #fa709a 0%, #fee140 100%)`,
                                  display: 'flex',
                                  alignItems: 'center',
                                  justifyContent: 'center',
                                  color: 'white',
                                  fontSize: 24,
                                  fontWeight: 'bold',
                                }}
                              >
                                {item.name}
                              </div>
                            }
                          >
                            <div style={{ marginTop: 12 }}>
                              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                                <Title level={4} style={{ margin: 0 }}>
                                  {item.name}
                                </Title>
                                <Progress
                                  type="circle"
                                  percent={Math.round(item.confidence * 100)}
                                  width={50}
                                  strokeColor="#fa709a"
                                />
                              </div>

                              <div style={{ marginBottom: 12 }}>
                                {item.tags.map((tag) => (
                                  <Tag key={tag} color="orange">
                                    {tag}
                                  </Tag>
                                ))}
                              </div>

                              <div
                                style={{
                                  background: '#fff7e6',
                                  padding: '8px 12px',
                                  borderRadius: 4,
                                  marginBottom: 12,
                                }}
                              >
                                <InfoCircleOutlined style={{ color: '#fa709a', marginRight: 4 }} />
                                <Text type="secondary" style={{ fontSize: 12 }}>
                                  {item.reason}
                                </Text>
                              </div>

                              <Space>
                                <Button
                                  type="primary"
                                  icon={<HeartOutlined />}
                                  onClick={() => feedbackMutation.mutate({ itemId: item.id, rating: 5, itemType: 'hotel' })}
                                >
                                  {t('tourist.recommendations.like')}
                                </Button>
                                <Button
                                  icon={<DislikeOutlined />}
                                  onClick={() => feedbackMutation.mutate({ itemId: item.id, rating: 2, itemType: 'hotel' })}
                                >
                                  {t('tourist.recommendations.notInterested')}
                                </Button>
                              </Space>
                            </div>
                          </Card>
                        </Col>
                      ))}
                    </Row>
                  )}
                </Spin>
              ),
            },
          ]}
        />
      </Card>
    </div>
  );
}
