/**
 * 游客端 - 行程规划组件
 */
import { useState, useMemo } from 'react';
import { useTranslation } from 'react-i18next';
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
// 偏好图标配置
// ============================================================================

const PREFERENCE_ICONS: Record<string, string> = {
  ancientArchitecture: '🏛️',
  worldHeritage: '🌍',
  naturalScenery: '🏔️',
  history: '📜',
  buddhism: '🙏',
  taoism: '☯️',
  folklore: '🎭',
  food: '🍜',
  redTourism: '🚩',
  photography: '📸',
  family: '👨‍👩‍👧‍👦',
  study: '🎓',
  wellness: '🌿',
  nightTour: '🌃',
  ecoTourism: '🌲',
};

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
  // 兼容后端返回的 itinerary 和 plans 字段
  const plansArray = plan.plans || plan.itinerary;
  if (!Array.isArray(plansArray)) return false;
  if (!Array.isArray(plan.tips)) return false;

  // 检查 plans 数组是否为空
  if (plansArray.length === 0) return false;

  return true;
}

// ============================================================================
// 主组件
// ============================================================================

export default function TouristItinerary() {
  const { t } = useTranslation();

  // 使用 useMemo 缓存选项配置
  const PREFERENCE_OPTIONS = useMemo(() => [
    { label: t('options.preferences.ancientArchitecture'), value: '古建筑', icon: PREFERENCE_ICONS.ancientArchitecture },
    { label: t('options.preferences.worldHeritage'), value: '世界遗产', icon: PREFERENCE_ICONS.worldHeritage },
    { label: t('options.preferences.naturalScenery'), value: '自然风光', icon: PREFERENCE_ICONS.naturalScenery },
    { label: t('options.preferences.history'), value: '历史', icon: PREFERENCE_ICONS.history },
    { label: t('options.preferences.buddhism'), value: '佛教', icon: PREFERENCE_ICONS.buddhism },
    { label: t('options.preferences.taoism'), value: '道教', icon: PREFERENCE_ICONS.taoism },
    { label: t('options.preferences.folklore'), value: '民俗', icon: PREFERENCE_ICONS.folklore },
    { label: t('options.preferences.food'), value: '美食', icon: PREFERENCE_ICONS.food },
    { label: t('options.preferences.redTourism'), value: '红色旅游', icon: PREFERENCE_ICONS.redTourism },
    { label: t('options.preferences.photography'), value: '摄影采风', icon: PREFERENCE_ICONS.photography },
    { label: t('options.preferences.family'), value: '亲子游', icon: PREFERENCE_ICONS.family },
    { label: t('options.preferences.study'), value: '研学旅行', icon: PREFERENCE_ICONS.study },
    { label: t('options.preferences.wellness'), value: '康养度假', icon: PREFERENCE_ICONS.wellness },
    { label: t('options.preferences.nightTour'), value: '夜游', icon: PREFERENCE_ICONS.nightTour },
    { label: t('options.preferences.ecoTourism'), value: '生态旅游', icon: PREFERENCE_ICONS.ecoTourism },
  ], [t]);

  const CITY_OPTIONS = useMemo(() => [
    { label: t('options.cities.taiyuan'), value: '太原', desc: t('options.cities.taiyuanDesc') },
    { label: t('options.cities.datong'), value: '大同', desc: t('options.cities.datongDesc') },
    { label: t('options.cities.jinzhong'), value: '晋中', desc: t('options.cities.jinzhongDesc') },
    { label: t('options.cities.xinzhou'), value: '忻州', desc: t('options.cities.xinzhouDesc') },
    { label: t('options.cities.yuncheng'), value: '运城', desc: t('options.cities.yunchengDesc') },
    { label: t('options.cities.linfen'), value: '临汾', desc: t('options.cities.linfenDesc') },
    { label: t('options.cities.jincheng'), value: '晋城', desc: t('options.cities.jinchengDesc') },
    { label: t('options.cities.changzhi'), value: '长治', desc: t('options.cities.changzhiDesc') },
    { label: t('options.cities.shuozhou'), value: '朔州', desc: t('options.cities.shuozhouDesc') },
    { label: t('options.cities.yangquan'), value: '阳泉', desc: t('options.cities.yangquanDesc') },
    { label: t('options.cities.lvliang'), value: '吕梁', desc: t('options.cities.lvliangDesc') },
  ], [t]);

  const DAY_OPTIONS = useMemo(() => [
    { label: t('options.days.1'), value: 1 },
    { label: t('options.days.2'), value: 2 },
    { label: t('options.days.3'), value: 3 },
    { label: t('options.days.4'), value: 4 },
    { label: t('options.days.5'), value: 5 },
    { label: t('options.days.7'), value: 7 },
  ], [t]);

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
      message.warning(t('tourist.itinerary.selectPreference'));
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
        throw new Error(t('tourist.itinerary.serverError'));
      }

      // 兼容处理：统一 plans 字段（后端可能返回 itinerary 或 plans）
      const responseData = { ...response.data };
      if (responseData.itinerary && !responseData.plans) {
        responseData.plans = responseData.itinerary;
      }

      // 验证行程数据
      if (!validateItineraryPlan(responseData)) {
        setErrorMessage(t('tourist.itinerary.dataFormatError'));
        setShowPlanModal(true);
        return;
      }

      // 数据验证通过，保存结果
      setPlanResult(responseData);
      setShowPlanModal(true);
      message.success(t('tourist.itinerary.generateSuccess'));

    } catch (error) {
      console.error('行程规划生成失败:', error);
      const errorMsg = error instanceof Error ? error.message : t('tourist.itinerary.generateFailed');
      message.error(errorMsg);
      setErrorMessage(errorMsg);
    } finally {
      setIsPlanning(false);
    }
  };

  // 保存行程
  const handleSaveItinerary = () => {
    message.success(t('tourist.itinerary.saved'));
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
              <Text><strong>{t('tourist.itinerary.overview.startCity')}</strong>{preferences.startCity}</Text>
              <Text><strong>{t('tourist.itinerary.overview.days')}</strong>{planResult?.days ?? preferences.days}天</Text>
              <Text><strong>{t('tourist.itinerary.overview.preferences')}</strong>{preferences.preferences.join('、')}</Text>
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
                <Text strong>📅 {t('tourist.itinerary.day', { day: day.day })} - {day.city}</Text>
              </div>
              <div>
                <Text strong><DashboardOutlined /> {t('tourist.itinerary.attractions')}</Text>
                <div style={{ marginTop: 4 }}>
                  {Array.isArray(day.attractions) ? day.attractions.map((attraction, i) => (
                    <Tag key={i} color="blue" style={{ margin: '2px' }}>{attraction}</Tag>
                  )) : null}
                </div>
              </div>
              <div>
                <Text strong><DashboardOutlined /> {t('tourist.itinerary.foodRecommendations')}</Text>
                <div style={{ marginTop: 4 }}>
                  {Array.isArray(day.meals) ? day.meals.map((meal, i) => (
                    <Tag key={i} color="orange" style={{ margin: '2px' }}>{meal}</Tag>
                  )) : null}
                </div>
              </div>
              <div>
                <Text strong><EnvironmentOutlined /> {t('tourist.itinerary.accommodationSuggestion')}</Text>
                <Text style={{ marginLeft: 8 }}>{day.accommodation}</Text>
              </div>
            </Space>
          </Card>
        ))}
        <Divider>{t('tourist.itinerary.tips')}</Divider>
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
                <Text><strong>{t('tourist.itinerary.overview.startCity')}</strong>{preferences.startCity}</Text>
                <Text><strong>{t('tourist.itinerary.overview.preferences')}</strong>{preferences.preferences.join('、')}</Text>
              </Space>
              {planResult?.budget && (
                <Space orientation="vertical" size="small" style={{ textAlign: 'right' }}>
                  <Text type="secondary" style={{ fontSize: 12 }}>{t('tourist.itinerary.overview.estimatedBudget')}</Text>
                  <Text strong style={{ fontSize: 18, color: '#f5222d' }}>
                    ¥{totalBudget}{t('tourist.itinerary.overview.perPerson')}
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
                <span style={{ fontSize: 16, fontWeight: 600 }}>{t('tourist.itinerary.day', { day: day.day })}</span>
                <Tag color="blue">{day.city}</Tag>
                {day.route && <Text type="secondary" style={{ fontSize: 12 }}>🚗 {day.route}</Text>}
              </Space>
            }
          >
            <Row gutter={[16, 16]}>
              {/* 上午 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#e6f7ff', padding: 12, borderRadius: 8, borderLeft: '4px solid #1890ff' }}>
                  <Text strong style={{ color: '#1890ff', display: 'block', marginBottom: 8 }}>🌅 {t('tourist.itinerary.morning')}</Text>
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
                  <Text strong style={{ color: '#fa8c16', display: 'block', marginBottom: 8 }}>🌞 {t('tourist.itinerary.afternoon')}</Text>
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
                  <Text strong style={{ color: '#52c41a', display: 'block', marginBottom: 4 }}>🍽️ {t('tourist.itinerary.lunch')}</Text>
                  <Text style={{ fontSize: 13 }}>{day.lunch.restaurant}</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>{t('tourist.itinerary.recommended')}{day.lunch.specialty}</Text>
                </div>
              </Col>

              {/* 晚餐 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#fff0f6', padding: 12, borderRadius: 8 }}>
                  <Text strong style={{ color: '#eb2f96', display: 'block', marginBottom: 4 }}>🍽️ {t('tourist.itinerary.dinner')}</Text>
                  <Text style={{ fontSize: 13 }}>{day.dinner.restaurant}</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>{t('tourist.itinerary.recommended')}{day.dinner.specialty}</Text>
                </div>
              </Col>

              {/* 住宿 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#f9f0ff', padding: 12, borderRadius: 8 }}>
                  <Text strong style={{ color: '#722ed1', display: 'block', marginBottom: 4 }}>🏨 {t('tourist.itinerary.accommodation')}</Text>
                  <Text style={{ fontSize: 13 }}>{day.accommodation.area} - {day.accommodation.type}</Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>💰 {day.accommodation.price_range}</Text>
                </div>
              </Col>

              {/* 交通 */}
              <Col xs={24} md={12}>
                <div style={{ background: '#f0f5ff', padding: 12, borderRadius: 8 }}>
                  <Text strong style={{ color: '#2f54eb', display: 'block', marginBottom: 4 }}>🚗 {t('tourist.itinerary.transportation')}</Text>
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
            <Divider>💰 {t('tourist.itinerary.budget.title')}</Divider>
            <Row gutter={16}>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title={t('tourist.itinerary.budget.tickets')}
                    value={extractBudgetNumber(planResult.budget.tickets)}
                    valueStyle={{ fontSize: 16, color: '#1890ff' }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title={t('tourist.itinerary.budget.accommodation')}
                    value={extractBudgetNumber(planResult.budget.accommodation)}
                    valueStyle={{ fontSize: 16, color: '#52c41a' }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title={t('tourist.itinerary.budget.dining')}
                    value={extractBudgetNumber(planResult.budget.dining)}
                    valueStyle={{ fontSize: 16, color: '#faad14' }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6}>
                <Card size="small">
                  <Statistic
                    title={t('tourist.itinerary.budget.transportation')}
                    value={extractBudgetNumber(planResult.budget.transportation)}
                    valueStyle={{ fontSize: 16, color: '#f5222d' }}
                  />
                </Card>
              </Col>
            </Row>
          </>
        )}

        {/* 出行提示 */}
        <Divider>💡 {t('tourist.itinerary.tips')}</Divider>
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
              <span>{t('tourist.itinerary.modalTitle')}</span>
            </Space>
          }
          open={showPlanModal}
          onCancel={handleCloseModal}
          width={500}
          footer={[
            <Button key="close" onClick={handleCloseModal}>{t('tourist.itinerary.close')}</Button>,
          ]}
        >
          <Alert
            message={t('tourist.itinerary.generateFailed')}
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
              <span>{t('tourist.itinerary.tripTitle', { days: preferences.days })}</span>
            </Space>
          }
          open={showPlanModal}
          onCancel={handleCloseModal}
          width={800}
          footer={[
            <Button key="close" onClick={handleCloseModal}>{t('tourist.itinerary.close')}</Button>,
          ]}
        >
          <Alert
            message={t('tourist.itinerary.noDataTitle')}
            description={t('tourist.itinerary.noDataDesc')}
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
              <span>{t('tourist.itinerary.tripTitle', { days: preferences.days })}</span>
            </Space>
          }
          open={showPlanModal}
          onCancel={handleCloseModal}
          width={800}
          footer={[
            <Button key="close" onClick={handleCloseModal}>{t('tourist.itinerary.close')}</Button>,
          ]}
        >
          <Alert
            message={t('tourist.itinerary.unsupportedFormatTitle')}
            description={t('tourist.itinerary.unsupportedFormatDesc')}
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
            <span>{t('tourist.itinerary.tripTitle', { days: preferences.days })}</span>
          </Space>
        }
        open={showPlanModal}
        onCancel={handleCloseModal}
        width={isStandard ? 900 : 800}
        footer={[
          <Button key="close" onClick={handleCloseModal}>{t('tourist.itinerary.close')}</Button>,
          <Button key="save" type="primary" onClick={handleSaveItinerary}>
            {t('tourist.itinerary.save')}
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
          <Card title={<Title level={4}>{t('tourist.itinerary.customizeTitle')}</Title>}>
            <Space orientation="vertical" size="large" style={{ width: '100%' }}>
              {/* 选择天数 */}
              <div>
                <Text strong style={{ display: 'block', marginBottom: 8 }}>
                  <ClockCircleOutlined /> {t('tourist.itinerary.daysLabel')}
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
                  <EnvironmentOutlined /> {t('tourist.itinerary.startCityLabel')}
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
                  <DashboardOutlined /> {t('tourist.itinerary.preferencesLabel')}
                </Text>
                <Select
                  mode="multiple"
                  value={preferences.preferences}
                  onChange={(prefs) => setPreferences({ ...preferences, preferences: prefs })}
                  placeholder={t('tourist.itinerary.preferencesPlaceholder')}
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
                  {t('tourist.itinerary.preferencesSelected', { count: preferences.preferences?.length ?? 0 })}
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
                {t('tourist.itinerary.generateButton')}
              </Button>

            </Space>
          </Card>
        </Col>

        {/* 右侧：推荐说明 */}
        <Col xs={24} lg={16}>
          <Space orientation="vertical" size="large" style={{ width: '100%' }}>
            {/* 欢迎卡片 */}
            <Card>
              <Title level={3}>{t('tourist.itinerary.assistantTitle')}</Title>
              <Paragraph>
                {t('tourist.itinerary.assistantDesc1')}
              </Paragraph>
              <Paragraph>
                {t('tourist.itinerary.assistantDesc2')}
              </Paragraph>
            </Card>

            {/* 功能亮点 */}
            <Row gutter={16}>
              <Col xs={24} sm={8}>
                <Card hoverable>
                  <div style={{ textAlign: 'center' }}>
                    <CalendarOutlined style={{ fontSize: 32, color: '#1890ff' }} />
                    <Title level={5}>{t('tourist.itinerary.features.flexibleTitle')}</Title>
                    <Paragraph type="secondary">
                      {t('tourist.itinerary.features.flexibleDesc')}
                    </Paragraph>
                  </div>
                </Card>
              </Col>
              <Col xs={24} sm={8}>
                <Card hoverable>
                  <div style={{ textAlign: 'center' }}>
                    <DashboardOutlined style={{ fontSize: 32, color: '#52c41a' }} />
                    <Title level={5}>{t('tourist.itinerary.features.personalizedTitle')}</Title>
                    <Paragraph type="secondary">
                      {t('tourist.itinerary.features.personalizedDesc')}
                    </Paragraph>
                  </div>
                </Card>
              </Col>
              <Col xs={24} sm={8}>
                <Card hoverable>
                  <div style={{ textAlign: 'center' }}>
                    <EnvironmentOutlined style={{ fontSize: 32, color: '#faad14' }} />
                    <Title level={5}>{t('tourist.itinerary.features.optimizedTitle')}</Title>
                    <Paragraph type="secondary">
                      {t('tourist.itinerary.features.optimizedDesc')}
                    </Paragraph>
                  </div>
                </Card>
              </Col>
            </Row>

            {/* 热门路线推荐 */}
            <Card title={t('tourist.itinerary.hotRoutes')}>
              <List
                dataSource={[
                  {
                    title: '晋北佛教文化游',
                    description: '大同云冈石窟 → 悬空寺 → 五台山',
                    days: 3,
                    city: '大同',
                    preferences: ['世界遗产', '佛教', '古建筑'],
                  },
                  {
                    title: '晋商古建探秘游',
                    description: '平遥古城 → 乔家大院 → 王家大院',
                    days: 3,
                    city: '晋中',
                    preferences: ['古建筑', '历史', '民俗'],
                  },
                  {
                    title: '河东根祖文化游',
                    description: '运城关帝庙 → 永乐宫 → 壶口瀑布',
                    days: 2,
                    city: '运城',
                    preferences: ['历史', '民俗', '世界遗产'],
                  },
                  {
                    title: '晋阳历史寻踪游',
                    description: '晋祠 → 山西博物院 → 双塔寺',
                    days: 2,
                    city: '太原',
                    preferences: ['古建筑', '历史', '博物馆'],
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
                            startCity: item.city,
                            preferences: item.preferences,
                          });
                          message.success(t('tourist.itinerary.routeApplied', { title: item.title }));
                        }}
                      >
                        {t('tourist.itinerary.applyRoute')}
                      </Button>,
                    ]}
                  >
                    <List.Item.Meta
                      title={
                        <Space>
                          <Text strong>{item.title}</Text>
                          <Tag color="blue">{item.days}天</Tag>
                          <Tag color="green">{item.city}</Tag>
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
