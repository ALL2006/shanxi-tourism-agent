/**
 * 游客端 - 景点推荐组件
 */
import { useState } from 'react';
import {
  Card,
  Row,
  Col,
  Image,
  Typography,
  Tag,
  Rate,
  Input,
  Select,
  Button,
  Space,
  Empty,
  Spin,
  message,
  Tabs,
} from 'antd';
import {
  SearchOutlined,
  EnvironmentOutlined,
  HeartOutlined,
  HeartFilled,
  StarOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { getAttractions, getRecommendations } from '../../services/touristApi';
import type { Attraction } from '../../types';

const { Title, Text, Paragraph } = Typography;
const { Search } = Input;

interface FilterState {
  city: string | undefined;
  tags: string | undefined;
  search: string;
}

export default function TouristAttractions() {
  const [filter, setFilter] = useState<FilterState>({
    city: undefined,
    tags: undefined,
    search: '',
  });
  const [favorites, setFavorites] = useState<Set<string>>(new Set());
  const [activeTab, setActiveTab] = useState('all');

  // 获取景点列表
  const {
    data: attractionsData,
    isLoading,
    refetch,
  } = useQuery({
    queryKey: ['attractions', filter.city, filter.tags],
    queryFn: () =>
      getAttractions({
        city: filter.city,
        tags: filter.tags,
        limit: 50,
      }),
  });

  // 获取个性化推荐
  const { data: recommendationsData, isLoading: isLoadingRec } = useQuery({
    queryKey: ['recommendations'],
    queryFn: () =>
      getRecommendations({
        preferences: filter.tags,
        limit: 10,
      }),
  });

  // 城市选项
  const cityOptions = [
    { label: '全部城市', value: undefined },
    { label: '太原', value: '太原' },
    { label: '大同', value: '大同' },
    { label: '晋中', value: '晋中' },
    { label: '忻州', value: '忻州' },
    { label: '运城', value: '运城' },
    { label: '临汾', value: '临汾' },
    { label: '晋城', value: '晋城' },
    { label: '长治', value: '长治' },
    { label: '朔州', value: '朔州' },
  ];

  // 标签选项
  const tagOptions = [
    { label: '全部标签', value: undefined },
    { label: '古建筑', value: '古建筑' },
    { label: '世界遗产', value: '世界遗产' },
    { label: '自然风光', value: '自然风光' },
    { label: '历史', value: '历史' },
    { label: '佛教', value: '佛教' },
    { label: '道教', value: '道教' },
    { label: '民俗', value: '民俗' },
    { label: '晋商', value: '晋商' },
    { label: '奇观', value: '奇观' },
    { label: '石窟', value: '石窟' },
    { label: '艺术', value: '艺术' },
    { label: '园林', value: '园林' },
    { label: '文学', value: '文学' },
    { label: '博物馆', value: '博物馆' },
    { label: '文化', value: '文化' },
  ];

  // 处理城市筛选
  const handleCityChange = (city: string | undefined) => {
    setFilter({ ...filter, city });
  };

  // 处理标签筛选
  const handleTagsChange = (tags: string | undefined) => {
    setFilter({ ...filter, tags });
  };

  // 处理搜索
  const handleSearch = (value: string) => {
    setFilter({ ...filter, search: value });
  };

  // 收藏/取消收藏
  const toggleFavorite = (id: string) => {
    const newFavorites = new Set(favorites);
    if (newFavorites.has(id)) {
      newFavorites.delete(id);
      message.success('已取消收藏');
    } else {
      newFavorites.add(id);
      message.success('已添加收藏');
    }
    setFavorites(newFavorites);
  };

  // 过滤景点
  const getFilteredAttractions = () => {
    let attractions = attractionsData?.data || [];

    if (filter.search) {
      const searchLower = filter.search.toLowerCase();
      attractions = attractions.filter(
        (a) =>
          a.name.toLowerCase().includes(searchLower) ||
          a.description.toLowerCase().includes(searchLower) ||
          a.city.toLowerCase().includes(searchLower)
      );
    }

    return attractions;
  };

  // 渲染景点卡片
  const renderAttractionCard = (attraction: Attraction) => (
    <Col key={attraction.id} xs={24} sm={12} md={8} lg={6}>
      <Card
        hoverable
        cover={
          <div
            style={{
              height: 180,
              overflow: 'hidden',
              position: 'relative',
            }}
          >
            <Image
              src={attraction.image_url}
              alt={attraction.name}
              preview={false}
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              fallback="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAMIAAADDCAYAAADQvc6UAAABRWlDQ1BJQ0MgUHJvZmlsZQAAKJF9kT1Iw0AcxV9TpVUqDnYQ6hChFgt+Qh/oWQLRqGwb8K0qwwKLoknqMyY9iEP6IY2kqEUQ8yCVwjHwAEBRwCKhgA7jYg7aBAIxADSc/gDQXw7k8P+9d3bAeLxCcvwAAAABJRU5ErkJggg=="
            />
            <Button
              type="text"
              icon={
                favorites.has(attraction.id) ? (
                  <HeartFilled style={{ color: '#f5222d' }} />
                ) : (
                  <HeartOutlined />
                )
              }
              onClick={() => toggleFavorite(attraction.id)}
              style={{
                position: 'absolute',
                top: 8,
                right: 8,
                backgroundColor: 'rgba(255,255,255,0.9)',
              }}
            />
          </div>
        }
        style={{ height: '100%' }}
        bodyStyle={{ padding: 12 }}
      >
        <Title level={5} style={{ marginBottom: 4 }}>
          {attraction.name}
        </Title>
        <Text type="secondary" style={{ fontSize: 12 }}>
          <EnvironmentOutlined /> {attraction.city}
        </Text>
        <div style={{ marginTop: 8 }}>
          <Rate
            disabled
            defaultValue={attraction.rating}
            style={{ fontSize: 12 }}
          />
          <Text type="secondary" style={{ fontSize: 12, marginLeft: 8 }}>
            {attraction.rating}
          </Text>
        </div>
        <div style={{ marginTop: 8 }}>
          {attraction.tags.slice(0, 3).map((tag) => (
            <Tag key={tag} color="blue" style={{ fontSize: 11 }}>
              {tag}
            </Tag>
          ))}
        </div>
        <Paragraph
          ellipsis={{ rows: 2 }}
          style={{ fontSize: 12, marginTop: 8, marginBottom: 0, color: '#666' }}
        >
          {attraction.description}
        </Paragraph>
      </Card>
    </Col>
  );

  const filteredAttractions = getFilteredAttractions();
  const recommendations = recommendationsData?.data || [];
  const favoriteAttractions = filteredAttractions.filter((a) =>
    favorites.has(a.id)
  );

  return (
    <div>
      {/* 筛选栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={16} align="middle">
          <Col xs={24} sm={8} md={6}>
            <Select
              placeholder="选择城市"
              value={filter.city}
              onChange={handleCityChange}
              options={cityOptions}
              style={{ width: '100%' }}
              allowClear
            />
          </Col>
          <Col xs={24} sm={8} md={6}>
            <Select
              placeholder="选择标签"
              value={filter.tags}
              onChange={handleTagsChange}
              options={tagOptions}
              style={{ width: '100%' }}
              allowClear
            />
          </Col>
          <Col xs={24} sm={8} md={12}>
            <Search
              placeholder="搜索景点名称、描述"
              onSearch={handleSearch}
              enterButton={<SearchOutlined />}
              allowClear
            />
          </Col>
        </Row>
      </Card>

      {/* 标签页 */}
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={[
          {
            key: 'all',
            label: `全部景点 (${filteredAttractions.length})`,
            children: isLoading ? (
              <div style={{ textAlign: 'center', padding: 40 }}>
                <Spin tip="加载中..." />
              </div>
            ) : filteredAttractions.length === 0 ? (
              <Empty description="暂无景点数据" />
            ) : (
              <Row gutter={[16, 16]}>
                {filteredAttractions.map((attraction) =>
                  renderAttractionCard(attraction)
                )}
              </Row>
            ),
          },
          {
            key: 'recommended',
            label: `为您推荐 (${recommendations.length})`,
            children: isLoadingRec ? (
              <div style={{ textAlign: 'center', padding: 40 }}>
                <Spin tip="加载中..." />
              </div>
            ) : recommendations.length === 0 ? (
              <Empty description="暂无推荐数据，请选择偏好标签" />
            ) : (
              <Row gutter={[16, 16]}>
                {recommendations.map((attraction) =>
                  renderAttractionCard(attraction)
                )}
              </Row>
            ),
          },
          {
            key: 'favorites',
            label: `我的收藏 (${favoriteAttractions.length})`,
            children: favoriteAttractions.length === 0 ? (
              <Empty description="还没有收藏景点" />
            ) : (
              <Row gutter={[16, 16]}>
                {favoriteAttractions.map((attraction) =>
                  renderAttractionCard(attraction)
                )}
              </Row>
            ),
          },
        ]}
      />
    </div>
  );
}
