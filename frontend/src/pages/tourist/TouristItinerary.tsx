/**
 * 游客端 - 行程规划组件
 */
import { useState } from 'react';
import {
  Card,
  Row,
  Col,
  Button,
  Select,
  Typography,
  Tag,
  Space,
  Alert,
  Divider,
  List,
  message,
  Modal,
  Statistic,
} from 'antd';
import {
  CalendarOutlined,
  ClockCircleOutlined,
  EnvironmentOutlined,
  DashboardOutlined,
  SendOutlined,
} from '@ant-design/icons';
import { planItinerary } from '../../services/touristApi';
import type { ItineraryRequest, ItineraryPlan } from '../../types';

const { Title, Text, Paragraph } = Typography;

// ============================================================================
// 类型定义
// ============================================================================

interface PreferencesState {
  days: number;
  startCity: string;
  preferences: string[];
}

// 旧格式的行程计划（向后兼容）
interface LegacyItineraryDay {
  day: number;
  city: string;
  attractions: string[];
  meals: string[];
  accommodation: string;
}

// 新格式的行程计划
interface StandardItineraryDay {
  day: number;
  city: string;
  route?: string;
  morning: {
    attraction: string;
    description: string;
    duration: string;
    tips?: string;
  };
  afternoon: {
    attraction: string;
    description: string;
    duration: string;
    tips?: string;
  };
  lunch: {
    restaurant: string;
    specialty: string;
  };
  dinner: {
    restaurant: string;
    specialty: string;
  };
  accommodation: {
    area: string;
    type: string;
    price_range: string;
  };
  transportation: {
    method: string;
    distance: string;
    time: string;
  };
}

// ============================================================================
// 常量配置
// ============================================================================

const PREFERENCE_OPTIONS = [
  { label: '古建筑', value: '古建筑', icon: '🏛️' },
  { label: '世界遗产', value: '世界遗产', icon: '🌍' },
  { label: '自然风光', value: '自然风光', icon: '🏔️' },
  { label: '历史', value: '历史', icon: '📜' },
  { label: '佛教', value: '佛教', icon: '🙏' },
  { label: '道教', value: '道教', icon: '☯️' },
  { label: '民俗', value: '民俗', icon: '🎭' },
  { label: '美食', value: '美食', icon: '🍜' },
  { label: '红色旅游', value: '红色旅游', icon: '🚩' },
  { label: '摄影采风', value: '摄影采风', icon: '📸' },
  { label: '亲子游', value: '亲子游', icon: '👨‍👩‍👧‍👦' },
  { label: '研学旅行', value: '研学旅行', icon: '🎓' },
  { label: '康养度假', value: '康养度假', icon: '🌿' },
  { label: '夜游', value: '夜游', icon: '🌃' },
  { label: '生态旅游', value: '生态旅游', icon: '🌲' },
];

const CITY_OPTIONS = [
  { label: '太原', value: '太原', desc: '晋祠、山西博物院、双塔寺' },
  { label: '大同', value: '大同', desc: '云冈石窟、悬空寺、华严寺' },
  { label: '晋中', value: '晋中', desc: '平遥古城、乔家大院、王家大院' },
  { label: '忻州', value: '忻州', desc: '五台山、芦芽山、老牛湾' },
  { label: '运城', value: '运城', desc: '关帝庙、永乐宫、鹳雀楼' },
  { label: '临汾', value: '临汾', desc: '壶口瀑布、洪洞大槐树、尧庙' },
  { label: '晋城', value: '晋城', desc: '皇城相府、珏山、王莽岭' },
  { label: '长治', value: '长治', desc: '太行山大峡谷、通天峡、黄崖洞' },
  { label: '朔州', value: '朔州', desc: '应县木塔、杀虎口、崇福寺' },
  { label: '阳泉', value: '阳泉', desc: '娘子关、藏山、翠枫山' },
  { label: '吕梁', value: '吕梁', desc: '碛口古镇、庞泉沟、北武当山' },
];

const DAY_OPTIONS = [
  { label: '1天', value: 1 },
  { label: '2天', value: 2 },
  { label: '3天', value: 3 },
  { label: '4天', value: 4 },
  { label: '5天', value: 5 },
  { label: '7天', value: 7 },
];

// ============================================================================
// 辅助函数
// ============================================================================

/**
 * 从预算字符串中提取数字
 */
function extractBudgetNumber(value: string | undefined | null): number {
  if (!value || typeof value !== 'string') return 0;
  const match = value.match(/(\d+)/);
  return match ? parseInt(match[0], 10) : 0;
}

/**
 * 检查是否为新格式的行程数据
 */
function isStandardFormat(data: unknown): data is StandardItineraryDay {
  return (
    typeof data === 'object' &&
    data !== null &&
    'morning' in data &&
    'afternoon' in data &&
    'lunch' in data &&
    'dinner' in data
  );
}

/**
 * 检查是否为旧格式的行程数据
 */
function isLegacyFormat(data: unknown): data is LegacyItineraryDay {
  return (
    typeof data === 'object' &&
    data !== null &&
    'attractions' in data &&
    'meals' in data &&
    'accommodation' in data
  );
}

/**
 * 验证行程数据结构
 */
function validateItineraryPlan(data: unknown): data is ItineraryPlan {
  if (typeof data !== 'object' || data === null) return false;

  const plan = data as Record<string, unknown>;

  // 检查必需字段
  if (typeof plan.days !== 'number') return false;
  if (!Array.isArray(plan.plans)) return false;
  if (!Array.isArray(plan.tips)) return false;

  // 检查 plans 数组是否为空
  if (plan.plans.length === 0) return false;

  return true;
}

// ============================================================================
// 主组件
// ============================================================================

export default function TouristItinerary() {
  const [preferences, setPreferences] = useState<PreferencesState>({
    days: 3,
    startCity: '太原',
    preferences: [],
  });
  const [planResult, setPlanResult] = useState<ItineraryPlan | null>(null);
  const [isPlanning, setIsPlanning] = useState(false);
  const [showPlanModal, setShowPlanModal] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // 生成行程规划
  const handleGeneratePlan = async () => {
    // 重置错误状态
    setErrorMessage(null);

    // 验证输入
    if (!preferences.preferences || preferences.preferences.length === 0) {
      message.warning('请至少选择一个偏好标签');
      return;
    }

    setIsPlanning(true);
    try {
      const request: ItineraryRequest = {
        days: preferences.days,
        start_city: preferences.startCity,
        preferences: preferences.preferences,
      };

      const response = await planItinerary(request);

      // 验证响应结构
      if (!response.success || !response.data) {
        throw new Error('服务器返回数据格式错误');
      }

      // 验证行程数据
      if (!validateItineraryPlan(response.data)) {
        setErrorMessage('行程数据格式不正确，请重试');
        setShowPlanModal(true);
        return;
      }

      // 数据验证通过，保存结果
      setPlanResult(response.data);
      setShowPlanModal(true);
      message.success('行程规划生成成功！');

    } catch (error) {
      console.error('行程规划生成失败:', error);
      const errorMsg = error instanceof Error ? error.message : '生成行程规划失败，请重试';
      message.error(errorMsg);
      setErrorMessage(errorMsg);
    } finally {
      setIsPlanning(false);
    }
  };

  // 保存行程
  const handleSaveItinerary = () => {
    message.success('行程已保存到我的行程');
    setShowPlanModal(false);
  };

  // 关闭模态框
  const handleCloseModal = () => {
    setShowPlanModal(false);
    setErrorMessage(null);
  };

  // ============================================================================
  // 渲染函数
  // ============================================================================

  /**
   * 渲染旧格式的行程详情
   */
  const renderLegacyFormat = (plans: LegacyItineraryDay[]) => {
    return (
      <>
        <Alert
          message={
            <Space orientation="vertical" size="small" style={{ width: '100%' }}>
              <Text><strong>出发地：</strong>{preferences.startCity}</Text>
              <Text><strong>天数：</strong>{planResult?.days ?? preferences.days}天</Text>
              <Text><strong>偏好：</strong>{preferences.preferences.join('、')}</Text>
            </Space>
          }
          type="info"
          showIcon
          style={{ marginBottom: 16 }}
        />
        {plans.map((day) => (
          <Card key={day.day} size="small" style={{ marginBottom: 16 }}>
            <Space orientation="vertical" size="small" style={{ width: '100%' }}>
              <div>
                <Text strong>📅 第{day.day}天 - {day.city}</Text>
              </div>
              <div>
                <Text strong><DashboardOutlined /> 景点游览：</Text>
                <div style={{ marginTop: 4 }}>
                  {Array.isArray(day.attractions) ? day.attractions.map((attraction, i) => (
                    <Tag key={i} color="blue" style={{ margin: '2px' }}>{attraction}</Tag>
                  )) : null}
                </div>
              </div>
              <div>
                <Text strong><DashboardOutlined /> 美食推荐：</Text>
                <div style={{ marginTop: 4 }}>
                  {Array.isArray(day.meals) ? day.meals.map((meal, i) => (
                    <Tag key={i} color="orange" style={{ margin: '2px' }}>{meal}</Tag>
                  )) : null}
                </div>
              </div>
              <div>
                <Text strong><EnvironmentOutlined /> 住宿建议：</Text>
                <Text style={{ marginLeft: 8 }}>{day.accommodation}</Text>
              </div>
            </Space>
          </Card>
        ))}
        <Divider>出行提示</Divider>
        <List
          dataSource={planResult?.tips ?? []}
          renderItem={(tip: string) => (
            <List.Item><Text>• {tip}</Text></List.Item>
          )}
        />
      </>
    );
  };

  /**
   * 渲染新格式的行程详情
   */
  const renderStandardFormat = (plans: StandardItineraryDay[]) => {
    const totalBudget =
      extractBudgetNumber(planResult?.budget?.tickets) +
      extractBudgetNumber(planResult?.budget?.accommodation) +
      extractBudgetNumber(planResult?.budget?.dining) +
      extractBudgetNumber(planResult?.budget?.transportation);

    return (
      <>
        {/* 行程概览 */}
        <Alert
          message={
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Space orientation="vertical" size="small">
                <Text><strong>出发地：</strong>{preferences.startCity}</Text>
                <Text><strong>偏好：</strong>{preferences.preferences.join('、')}</Text>
              </Space>
              {planResult?.budget && (
                <Space orientation="vertical" size="small" style={{ textAlign: 'right' }}>
                  <Text type="secondary" style={{ fontSize: 12 }}>预估总预算</Text>
                  <Text strong style={{ fontSize: 18, color: '#f5222d' }}>
                    ¥{totalBudget}元/人
                  </Text>
                </Space>
              )}
            </div>
          }
          type="info"
          showIcon
          style={{ marginBottom: 16 }}
        />

        {planResult?.overview && (
          <Paragraph style={{ marginBottom: 16, padding: 12, background: '#f5f5f5', borderRadius: 8 }}>
            {planResult.overview}
          </Paragraph>
        )}

        {/* 每日行程 */}
        {plans.map((day) => (
          <Card
            key={day.day}
            style={{ marginBottom: 16 }}
            title={
              <Space>
                <span style={{ fontSize: 16, fontWeight: 600 }}>第{day.day}天</span>
                <Tag color="blue">{day.city}</Tag>
                {day.route && <Text type="secondary" style={{ fontSize: 12 }}>🚗 {day.route}</Text>}
              </Space>
            }
          >
            <Row gutter={[16, 16]}>
              {/* 上午 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#e6f7ff', padding: 12, borderRadius: 8, borderLeft: '4px solid #1890ff' }}>
                  <Text strong style={{ color: '#1890ff', display: 'block', marginBottom: 8 }}>🌅 上午</Text>
                  <Title level={5} style={{ marginBottom: 4 }}>{day.morning.attraction}</Title>
                  <Paragraph style={{ fontSize: 13, marginBottom: 4 }}>{day.morning.description}</Paragraph>
                  <Space size="small">
                    <Tag color="blue">⏱️ {day.morning.duration}</Tag>
                    {day.morning.tips && <Tag color="cyan">💡 {day.morning.tips}</Tag>}
                  </Space>
                </div>
              </Col>

              {/* 下午 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#fff7e6', padding: 12, borderRadius: 8, borderLeft: '4px solid #fa8c16' }}>
                  <Text strong style={{ color: '#fa8c16', display: 'block', marginBottom: 8 }}>🌞 下午</Text>
                  <Title level={5} style={{ marginBottom: 4 }}>{day.afternoon.attraction}</Title>
                  <Paragraph style={{ fontSize: 13, marginBottom: 4 }}>{day.afternoon.description}</Paragraph>
                  <Space size="small">
                    <Tag color="orange">⏱️ {day.afternoon.duration}</Tag>
                    {day.afternoon.tips && <Tag color="gold">💡 {day.afternoon.tips}</Tag>}
                  </Space>
                </div>
              </Col>

              {/* 午餐 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#f6ffed', padding: 12, borderRadius: 8 }}>
                  <Text strong style={{ color: '#52c41a', display: 'block', marginBottom: 4 }}>🍽️ 午餐</Text>
                  <Text style={{ fontSize: 13 }}>{day.lunch.restaurant}</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>推荐：{day.lunch.specialty}</Text>
                </div>
              </Col>

              {/* 晚餐 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#fff0f6', padding: 12, borderRadius: 8 }}>
                  <Text strong style={{ color: '#eb2f96', display: 'block', marginBottom: 4 }}>🍽️ 晚餐</Text>
                  <Text style={{ fontSize: 13 }}>{day.dinner.restaurant}</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>推荐：{day.dinner.specialty}</Text>
                </div>
              </Col>

              {/* 住宿 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#f9f0ff', padding: 12, borderRadius: 8 }}>
                  <Text strong style={{ color: '#722ed1', display: 'block', marginBottom: 4 }}>🏨 住宿建议</Text>
                  <Text style={{ fontSize: 13 }}>{day.accommodation.area} - {day.accommodation.type}</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>💰 {day.accommodation.price_range}</Text>
                </div>
              </Col>

              {/* 交通 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#f0f5ff', padding: 12, borderRadius: 8 }}>
                  <Text strong style={{ color: '#2f54eb', display: 'block', marginBottom: 4 }}>🚗 交通方式</Text>
                  <Text style={{ fontSize: 13 }}>{day.transportation.method}</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>📍 {day.transportation.distance} · ⏱️ {day.transportation.time}</Text>
                </div>
              </Col>
            </Row>
          </Card>
        ))}

        {/* 预算明细 */}
        {planResult?.budget && (
          <>
            <Divider>💰 预算预估（单人）</Divider>
            <Row gutter={16}>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title="门票"
                    value={extractBudgetNumber(planResult.budget.tickets)}
                    valueStyle={{ fontSize: 16, color: '#1890ff' }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title="住宿"
                    value={extractBudgetNumber(planResult.budget.accommodation)}
                    valueStyle={{ fontSize: 16, color: '#52c41a' }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title="餐饮"
                    value={extractBudgetNumber(planResult.budget.dining)}
                    valueStyle={{ fontSize: 16, color: '#faad14' }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title="交通"
                    value={extractBudgetNumber(planResult.budget.transportation)}
                    valueStyle={{ fontSize: 16, color: '#f5222d' }}
                  />
                </Card>
              </Col>
            </Row>
          </>
        )}

        {/* 出行提示 */}
        <Divider>💡 出行提示</Divider>
        <List
          dataSource={planResult?.tips ?? []}
          renderItem={(tip: string) => (
            <List.Item><Text>- {tip}</Text></List.Item>
          )}
          size="small"
        />
      </>
    );
  };

  /**
   * 渲染行程详情模态框
   */
  const renderPlanModal = () => {
    if (!showPlanModal) return null;

    // 显示错误消息
    if (errorMessage) {
      return (
        <Modal
          title={
            <Space>
              <CalendarOutlined />
              <span>行程规划</span>
            </Space>
          }
          open={showPlanModal}
          onCancel={handleCloseModal}
          width={500}
          footer={[
            <Button key="close" onClick={handleCloseModal}>关闭</Button>,
          ]}
        >
          <Alert
            message="生成失败"
            description={errorMessage}
            type="error"
            showIcon
          />
        </Modal>
      );
    }

    // 没有计划结果
    if (!planResult || !planResult.plans || planResult.plans.length === 0) {
      return (
        <Modal
          title={
            <Space>
              <CalendarOutlined />
              <span>您的{preferences.days}天山西之旅</span>
            </Space>
          }
          open={showPlanModal}
          onCancel={handleCloseModal}
          width={800}
          footer={[
            <Button key="close" onClick={handleCloseModal}>关闭</Button>,
          ]}
        >
          <Alert
            message="暂无行程数据"
            description="未能生成行程数据，请重试。"
            type="warning"
            showIcon
          />
        </Modal>
      );
    }

    // 判断数据格式
    const firstPlan = planResult.plans[0];
    const isStandard = isStandardFormat(firstPlan);
    const isLegacy = isLegacyFormat(firstPlan);

    // 未知格式
    if (!isStandard && !isLegacy) {
      return (
        <Modal
          title={
            <Space>
              <CalendarOutlined />
              <span>您的{preferences.days}天山西之旅</span>
            </Space>
          }
          open={showPlanModal}
          onCancel={handleCloseModal}
          width={800}
          footer={[
            <Button key="close" onClick={handleCloseModal}>关闭</Button>,
          ]}
        >
          <Alert
            message="数据格式不支持"
            description="返回的行程数据格式无法识别，请联系管理员。"
            type="error"
            showIcon
          />
        </Modal>
      );
    }

    // 渲染对应格式
    return (
      <Modal
        title={
          <Space>
            <CalendarOutlined />
            <span>您的{preferences.days}天山西之旅</span>
          </Space>
        }
        open={showPlanModal}
        onCancel={handleCloseModal}
        width={isStandard ? 900 : 800}
        footer={[
          <Button key="close" onClick={handleCloseModal}>关闭</Button>,
          <Button key="save" type="primary" onClick={handleSaveItinerary}>
            保存行程
          </Button>,
        ]}
        bodyStyle={{ maxHeight: '70vh', overflow: 'auto' }}
      >
        {isStandard ? renderStandardFormat(planResult.plans as StandardItineraryDay[]) : renderLegacyFormat(planResult.plans as unknown as LegacyItineraryDay[])}
      </Modal>
    );
  };

  // ============================================================================
  // 主渲染
  // ============================================================================

  return (
    <div>
      <Row gutter={24}>
        {/* 左侧：行程规划表单 */}
        <Col xs={24} lg={8}>
          <Card title={<Title level={4}>定制您的行程</Title>}>
            <Space orientation="vertical" size="large" style={{ width: '100%' }}>
              {/* 选择天数 */}
              <div>
                <Text strong style={{ display: 'block', marginBottom: 8 }}>
                  <ClockCircleOutlined /> 游玩天数
                </Text>
                <Select
                  value={preferences.days}
                  onChange={(days) => setPreferences({ ...preferences, days })}
                  options={DAY_OPTIONS}
                  style={{ width: '100%' }}
                  size="large"
                />
              </div>

              {/* 选择出发城市 */}
              <div>
                <Text strong style={{ display: 'block', marginBottom: 8 }}>
                  <EnvironmentOutlined /> 出发城市
                </Text>
                <Select
                  value={preferences.startCity}
                  onChange={(startCity) => setPreferences({ ...preferences, startCity })}
                  style={{ width: '100%' }}
                  size="large"
                  optionLabelProp="label"
                >
                  {CITY_OPTIONS.map((city) => (
                    <Select.Option key={city.value} value={city.value} label={city.label}>
                      <div style={{ display: 'flex', flexDirection: 'column' }}>
                        <span style={{ fontWeight: 500 }}>{city.label}</span>
                        <span style={{ fontSize: 12, color: '#8c8c8c' }}>{city.desc}</span>
                      </div>
                    </Select.Option>
                  ))}
                </Select>
              </div>

              {/* 选择偏好 */}
              <div>
                <Text strong style={{ display: 'block', marginBottom: 8 }}>
                  <DashboardOutlined /> 兴趣偏好
                </Text>
                <Select
                  mode="multiple"
                  value={preferences.preferences}
                  onChange={(prefs) => setPreferences({ ...preferences, preferences: prefs })}
                  placeholder="请选择您的兴趣偏好"
                  style={{ width: '100%' }}
                  maxTagCount="responsive"
                  optionLabelProp="label"
                >
                  {PREFERENCE_OPTIONS.map((pref) => (
                    <Select.Option key={pref.value} value={pref.value} label={pref.label}>
                      <Space>
                        <span>{pref.icon}</span>
                        <span>{pref.label}</span>
                      </Space>
                    </Select.Option>
                  ))}
                </Select>
                <Text type="secondary" style={{ fontSize: 12 }}>
                  已选择 {preferences.preferences?.length ?? 0} 项偏好
                </Text>
              </div>

              {/* 生成按钮 */}
              <Button
                type="primary"
                size="large"
                block
                icon={<SendOutlined />}
                onClick={handleGeneratePlan}
                loading={isPlanning}
              >
                生成行程规划
              </Button>

              {/* 示例方案 */}
              <Divider>热门方案</Divider>
              <Space orientation="vertical" size="small" style={{ width: '100%' }}>
                <Button
                  block
                  onClick={() => {
                    setPreferences({
                      days: 3,
                      startCity: '太原',
                      preferences: ['古建筑', '历史'],
                    });
                  }}
                >
                  3天古建筑之旅
                </Button>
                <Button
                  block
                  onClick={() => {
                    setPreferences({
                      days: 4,
                      startCity: '大同',
                      preferences: ['世界遗产', '佛教', '古建筑'],
                    });
                  }}
                >
                  4天佛教文化之旅
                </Button>
                <Button
                  block
                  onClick={() => {
                    setPreferences({
                      days: 5,
                      startCity: '太原',
                      preferences: ['自然风光', '历史', '美食'],
                    });
                  }}
                >
                  5天晋北全景游
                </Button>
              </Space>
            </Space>
          </Card>
        </Col>

        {/* 右侧：推荐说明 */}
        <Col xs={24} lg={16}>
          <Space orientation="vertical" size="large" style={{ width: '100%' }}>
            {/* 欢迎卡片 */}
            <Card>
              <Title level={3}>智能行程规划助手</Title>
              <Paragraph>
                告诉我您的游玩天数、出发城市和兴趣偏好，我将为您生成个性化的山西旅游行程规划。
              </Paragraph>
              <Paragraph>
                我们的AI助手会综合考虑景点地理位置、游玩时间、交通安排等因素，
                为您打造最舒适的旅行体验。
              </Paragraph>
            </Card>

            {/* 功能亮点 */}
            <Row gutter={16}>
              <Col xs={24} sm={8}>
                <Card hoverable>
                  <div style={{ textAlign: 'center' }}>
                    <CalendarOutlined style={{ fontSize: 32, color: '#1890ff' }} />
                    <Title level={5}>灵活安排</Title>
                    <Paragraph type="secondary">
                      支持1-7天自由组合，灵活安排每一天的行程
                    </Paragraph>
                  </div>
                </Card>
              </Col>
              <Col xs={24} sm={8}>
                <Card hoverable>
                  <div style={{ textAlign: 'center' }}>
                    <DashboardOutlined style={{ fontSize: 32, color: '#52c41a' }} />
                    <Title level={5}>个性化推荐</Title>
                    <Paragraph type="secondary">
                      根据您的兴趣偏好，推荐最合适的景点和美食
                    </Paragraph>
                  </div>
                </Card>
              </Col>
              <Col xs={24} sm={8}>
                <Card hoverable>
                  <div style={{ textAlign: 'center' }}>
                    <EnvironmentOutlined style={{ fontSize: 32, color: '#faad14' }} />
                    <Title level={5}>智能优化</Title>
                    <Paragraph type="secondary">
                      自动优化路线安排，避免走回头路
                    </Paragraph>
                  </div>
                </Card>
              </Col>
            </Row>

            {/* 热门路线推荐 */}
            <Card title="热门路线推荐">
              <List
                dataSource={[
                  {
                    title: '晋北佛教文化游',
                    description: '大同云冈石窟 → 悬空寺 → 五台山',
                    days: 3,
                  },
                  {
                    title: '晋商古建探秘游',
                    description: '平遥古城 → 乔家大院 → 王家大院',
                    days: 3,
                  },
                  {
                    title: '河东根祖文化游',
                    description: '运城关帝庙 → 永乐宫 → 壶口瀑布',
                    days: 2,
                  },
                  {
                    title: '晋阳历史寻踪游',
                    description: '晋祠 → 山西博物院 → 双塔寺',
                    days: 2,
                  },
                ]}
                renderItem={(item) => (
                  <List.Item
                    actions={[
                      <Button
                        type="link"
                        onClick={() => {
                          setPreferences({
                            days: item.days,
                            startCity: '太原',
                            preferences: ['古建筑', '历史'],
                          });
                          message.info(`已为您选择"${item.title}"路线模板`);
                        }}
                      >
                        应用此方案
                      </Button>,
                    ]}
                  >
                    <List.Item.Meta
                      title={
                        <Space>
                          <Text strong>{item.title}</Text>
                          <Tag color="blue">{item.days}天</Tag>
                        </Space>
                      }
                      description={item.description}
                    />
                  </List.Item>
                )}
              />
            </Card>
          </Space>
        </Col>
      </Row>

      {/* 行程详情模态框 */}
      {renderPlanModal()}
    </div>
  );
}
