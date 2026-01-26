/**
 * 游客端 - 智能对话组件
 */
import { useState, useEffect, useRef, useCallback } from 'react';
import {
  Card,
  Input,
  Button,
  Avatar,
  Typography,
  Space,
  Tag,
  Spin,
  message,
  Popconfirm,
  Divider,
  Row,
  Col,
} from 'antd';
import {
  SendOutlined,
  RobotOutlined,
  UserOutlined,
  BulbOutlined,
  ReloadOutlined,
  CloudOutlined,
  WarningOutlined
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { touristChat, getRealtimeInfo } from '../../services/touristApi';
import { useAppStore } from '../../stores/appStore';
import type { ChatMessage, WeatherAlert } from '../../types';
import WeatherAlertCard from '../../components/WeatherAlertCard';

const { TextArea } = Input;
const { Text, Paragraph } = Typography;

// 建议问题配置
const SUGGESTED_QUESTIONS = [
  { text: '帮我规划一个3天的山西古建筑之旅', icon: '📅', color: '#1890ff' },
  { text: '推荐一些山西的特色美食', icon: '🍜', color: '#fa541c' },
  { text: '平遥古城和乔家大院怎么安排？', icon: '🏛️', color: '#722ed1' },
  { text: '山西有哪些世界文化遗产？', icon: '🌍', color: '#52c41a' },
] as const;

export default function TouristChat() {
  const { sessionId, initSession, clearSession } = useAppStore();
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      content: '您好！我是山西智慧文旅助手。我可以帮您规划行程、推荐景点、提供旅游咨询。请问有什么可以帮助您的？',
    },
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // 初始化会话
  useEffect(() => {
    initSession();
  }, [initSession]);

  // 获取实时信息（每天8:00、16:00、24:00刷新）
  const getNextRefreshTime = () => {
    const now = new Date();
    const hours = now.getHours();
    const minutes = now.getMinutes();

    // 定义刷新时间点
    const refreshTimes = [8, 16, 24];

    // 找到下一个刷新时间
    let nextRefresh = refreshTimes.find(t => t > hours);
    if (!nextRefresh) {
      // 如果今天没有刷新时间了，使用明天的第一个
      nextRefresh = refreshTimes[0];
    }

    // 计算距离下次刷新的毫秒数
    let diffMinutes: number;
    if (nextRefresh === 24 || hours < 8) {
      // 下次刷新是24点或明天的8点
      const target = new Date(now);
      if (hours < 8) {
        target.setHours(8, 0, 0, 0);
      } else {
        target.setDate(target.getDate() + 1);
        target.setHours(8, 0, 0, 0);
      }
      diffMinutes = (target.getTime() - now.getTime()) / 1000 / 60;
    } else {
      // 今天还有刷新时间
      diffMinutes = (nextRefresh - hours) * 60 - minutes;
    }

    return Math.max(diffMinutes, 1) * 60 * 1000; // 转换为毫秒
  };

  const { data: realtimeData } = useQuery({
    queryKey: ['realtime-info'],
    queryFn: () => getRealtimeInfo(),
    refetchInterval: getNextRefreshTime(),
    refetchIntervalInBackground: true,
  });

  // 自动滚动到底部
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  // 发送消息
  const handleSend = useCallback(async () => {
    if (!inputValue.trim()) {
      message.warning('请输入消息内容');
      return;
    }

    if (!sessionId) {
      message.error('会话未初始化，请刷新页面重试');
      return;
    }

    const userMessage: ChatMessage = {
      role: 'user',
      content: inputValue.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await touristChat({
        message: userMessage.content,
        role: 'tourist',
        session_id: sessionId,
      });

      if (response.success && response.data) {
        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: response.data.reply,
          suggestions: response.data.suggestions,
        };
        setMessages((prev) => [...prev, assistantMessage]);
      }
    } catch (error) {
      message.error('发送消息失败，请重试');
      console.error('Chat error:', error);
    } finally {
      setIsLoading(false);
    }
  }, [inputValue, sessionId]);

  // 点击建议问题
  const handleSuggestedQuestion = useCallback((question: string) => {
    setInputValue(question);
  }, []);

  // 清除会话
  const handleClearSession = useCallback(async () => {
    if (!sessionId) return;

    try {
      const response = await fetch(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/api/v1/tourist/session/${sessionId}`,
        { method: 'DELETE' }
      );

      if (response.ok) {
        clearSession();
        initSession();
        setMessages([
          {
            role: 'assistant',
            content: '您好！我是山西智慧文旅助手。我可以帮您规划行程、推荐景点、提供旅游咨询。请问有什么可以帮助您的？',
          },
        ]);
        message.success('会话已重置');
      } else {
        message.error('清除会话失败');
      }
    } catch (error) {
      console.error('Clear session error:', error);
      message.error('清除会话失败，请重试');
    }
  }, [sessionId, clearSession, initSession]);

  // 渲染消息
  const renderMessage = useCallback((msg: ChatMessage, index: number) => {
    const isUser = msg.role === 'user';

    return (
      <div
        key={index}
        style={{
          display: 'flex',
          justifyContent: isUser ? 'flex-end' : 'flex-start',
          marginBottom: 16,
          animation: 'fadeIn 0.3s ease-in',
        }}
      >
        <div style={{ display: 'flex', maxWidth: '70%', gap: 8 }}>
          {!isUser && (
            <Avatar
              icon={<RobotOutlined />}
              style={{
                backgroundColor: '#1890ff',
                boxShadow: '0 2px 8px rgba(24, 144, 255, 0.3)',
              }}
              size={32}
            />
          )}
          <Card
            styles={{
              body: { padding: '10px 14px' }
            }}
            style={{
              backgroundColor: isUser ? '#1890ff' : '#ffffff',
              color: isUser ? '#fff' : '#262626',
              borderRadius: 8,
              border: isUser ? 'none' : '1px solid #f0f0f0',
              boxShadow: isUser
                ? '0 4px 12px rgba(24, 144, 255, 0.3)'
                : '0 2px 8px rgba(0,0,0,0.06)',
            }}
          >
            <Paragraph
              style={{
                marginBottom: 0,
                color: isUser ? '#fff' : '#262626',
                whiteSpace: 'pre-wrap',
                fontSize: 13,
                lineHeight: 1.5,
              }}
            >
              {msg.content}
            </Paragraph>
            {msg.suggestions && msg.suggestions.length > 0 && (
              <>
                <Divider
                  style={{
                    margin: '8px 0',
                    borderColor: isUser ? 'rgba(255,255,255,0.2)' : '#f0f0f0',
                  }}
                />
                <div>
                  <Text
                    style={{
                      fontSize: 11,
                      color: isUser ? 'rgba(255,255,255,0.85)' : '#8c8c8c',
                      display: 'block',
                      marginBottom: 6,
                    }}
                  >
                    <BulbOutlined /> 您可能还想了解：
                  </Text>
                  <Space wrap size={6}>
                    {msg.suggestions.map((suggestion, i) => (
                      <Tag
                        key={i}
                        color={isUser ? 'cyan' : 'blue'}
                        style={{
                          cursor: 'pointer',
                          padding: '3px 8px',
                          borderRadius: 4,
                          fontSize: 11,
                          marginBottom: 3,
                        }}
                        onClick={() => handleSuggestedQuestion(suggestion)}
                      >
                        {suggestion}
                      </Tag>
                    ))}
                  </Space>
                </div>
              </>
            )}
          </Card>
          {isUser && (
            <Avatar
              icon={<UserOutlined />}
              style={{
                backgroundColor: '#52c41a',
                boxShadow: '0 2px 8px rgba(82, 196, 26, 0.3)',
              }}
              size={32}
            />
          )}
        </div>
      </div>
    );
  }, [handleSuggestedQuestion]);

  // 渲染天气卡片
  const renderWeatherCard = () => {
    if (!realtimeData?.data?.weather?.cities) return null;

    const cities = realtimeData.data.weather.cities;
    const weatherIcons: Record<string, string> = {
      '晴': '☀️',
      '多云': '⛅',
      '阴': '☁️',
      '雨': '🌧️',
      '雪': '❄️',
      '雾': '🌫️',
      '霾': '😷'
    };

    // 确保 alerts 是字符串数组（向后兼容）
    const alerts = realtimeData.data.alerts as string[];

    // 获取结构化预警数据
    const structuredAlerts = realtimeData.data.structured_alerts as WeatherAlert[] | undefined;

    // 获取下次刷新时间
    const getNextRefreshDisplay = () => {
      const now = new Date();
      const hours = now.getHours();
      const refreshTimes = [8, 16, 24];
      const next = refreshTimes.find(t => t > hours) || refreshTimes[0];
      return next === 24 ? '00:00' : `${next}:00`;
    };

    return (
      <Card
        size="small"
        title={
          <Space size={8}>
            <CloudOutlined style={{ color: '#1890ff', fontSize: 14 }} />
            <Text strong style={{ fontSize: 13 }}>山西天气</Text>
            <Text type="secondary" style={{ fontSize: 11 }}>
              下次更新 {getNextRefreshDisplay()}
            </Text>
          </Space>
        }
        styles={{
          body: { padding: '8px 12px' }
        }}
        style={{
          borderRadius: 6,
          border: 'none',
          boxShadow: '0 1px 6px rgba(0,0,0,0.05)',
        }}
      >
        <Row gutter={[8, 6]}>
          {Object.entries(cities).map(([city, weather]: [string, any]) => (
            <Col key={city} xs={8} sm={6} md={4} lg={4} xl={3}>
              <div
                style={{
                  padding: '6px 8px',
                  borderRadius: 4,
                  border: '1px solid #f0f0f0',
                  background: '#fafafa',
                  textAlign: 'center',
                }}
              >
                <Text strong style={{ fontSize: 12, display: 'block' }}>
                  {weatherIcons[weather.condition] || '☀️'} {city}
                </Text>
                <Text strong style={{ fontSize: 13, color: '#1890ff', display: 'block' }}>
                  {weather.temperature}
                </Text>
                <Text type="secondary" style={{ fontSize: 9 }}>
                  {weather.temp_min}~{weather.temp_max}
                </Text>
                <Text type="secondary" style={{ fontSize: 9, display: 'block' }}>
                  体感 {weather.feels_like}
                </Text>
                <Text type="secondary" style={{ fontSize: 10 }}>
                  {weather.condition}
                </Text>
              </div>
            </Col>
          ))}
        </Row>

        {/* 天气预警 - 使用结构化预警组件 */}
        {structuredAlerts && structuredAlerts.length > 0 ? (
          <>
            <Divider style={{ margin: '8px 0' }} />
            <WeatherAlertCard alerts={structuredAlerts} />
          </>
        ) : alerts && alerts.length > 0 ? (
          /* 向后兼容：如果没有结构化数据，显示旧的字符串格式 */
          <>
            <Divider style={{ margin: '8px 0' }} />
            <Space wrap size={4}>
              {alerts.map((alert: string, i: number) => (
                <Tag
                  key={i}
                  icon={<WarningOutlined />}
                  color="warning"
                  style={{ fontSize: 10, marginBottom: 0 }}
                >
                  {alert}
                </Tag>
              ))}
            </Space>
          </>
        ) : null}
      </Card>
    );
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 12, height: '100%' }}>
      {/* 实时信息卡片 */}
      {renderWeatherCard()}

      {/* 聊天区域 */}
      <Card
        styles={{
          body: { padding: 0, display: 'flex', flexDirection: 'column', height: '100%' }
        }}
        style={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          borderRadius: 8,
          border: 'none',
          boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
          overflow: 'hidden',
          minHeight: 0,
        }}
      >
        {/* 标题栏 */}
        <div
          style={{
            padding: '10px 16px',
            borderBottom: '1px solid #f0f0f0',
            background: '#fafafa',
          }}
        >
          <Space style={{ width: '100%', justifyContent: 'space-between' }}>
            <Space size={8}>
              <Avatar
                icon={<RobotOutlined />}
                style={{
                  backgroundColor: '#1890ff',
                  boxShadow: '0 2px 8px rgba(24, 144, 255, 0.3)',
                }}
                size={32}
              />
              <div>
                <div style={{ fontWeight: 600, fontSize: 14, color: '#262626' }}>
                  山西智慧文旅助手
                </div>
                <Text type="secondary" style={{ fontSize: 11 }}>
                  在线 · 随时为您服务
                </Text>
              </div>
            </Space>
            <Popconfirm
              title="确认清除对话历史？"
              description="清除后将重新开始新的对话"
              onConfirm={handleClearSession}
              okText="确认"
              cancelText="取消"
            >
              <Button
                type="text"
                icon={<ReloadOutlined />}
                size="small"
                style={{ color: '#8c8c8c', fontSize: 12 }}
              >
                新对话
              </Button>
            </Popconfirm>
          </Space>
        </div>

        {/* 消息列表 */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            padding: '12px 16px',
            backgroundColor: '#f5f5f5',
          }}
        >
          {messages.map((msg, index) => renderMessage(msg, index))}
          {isLoading && (
            <div style={{ textAlign: 'center', padding: 24 }}>
              <Spin
                tip="AI正在思考..."
                size="large"
              >
                <div style={{ height: 100 }} />
              </Spin>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* 建议问题 */}
        {messages.length <= 1 && (
          <div
            style={{
              padding: '8px 16px',
              borderTop: '1px solid #f0f0f0',
              background: '#fafafa',
            }}
          >
            <Text
              type="secondary"
              style={{ fontSize: 11, display: 'block', marginBottom: 8 }}
            >
              💡 快速开始：
            </Text>
            <Row gutter={[6, 6]}>
              {SUGGESTED_QUESTIONS.map((q, i) => (
                <Col key={i}>
                  <Tag
                    icon={<span style={{ fontSize: 12 }}>{q.icon}</span>}
                    color={q.color}
                    style={{
                      cursor: 'pointer',
                      padding: '4px 10px',
                      borderRadius: 4,
                      fontSize: 12,
                      fontWeight: 500,
                    }}
                    onClick={() => handleSuggestedQuestion(q.text)}
                  >
                    {q.text}
                  </Tag>
                </Col>
              ))}
            </Row>
          </div>
        )}

        {/* 输入区域 */}
        <div
          style={{
            padding: '10px 16px',
            borderTop: '1px solid #f0f0f0',
            background: '#fff',
          }}
        >
          <Space.Compact style={{ width: '100%' }}>
            <TextArea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onPressEnter={(e) => {
                if (!e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="输入您的问题...（按Enter发送，Shift+Enter换行）"
              autoSize={{ minRows: 1, maxRows: 3 }}
              disabled={isLoading}
              style={{ resize: 'none', fontSize: 13 }}
            />
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSend}
              loading={isLoading}
              style={{
                height: 'auto',
                boxShadow: '0 2px 8px rgba(24, 144, 255, 0.3)',
              }}
            >
              发送
            </Button>
          </Space.Compact>
        </div>
      </Card>

      <style>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
      `}</style>
    </div>
  );
}
