/**
 * 天气预警卡片组件
 * 用于显示结构化的天气预警信息
 */
import { Card, List, Tag, Typography, Space, Alert as AntAlert } from 'antd';
import {
  WarningOutlined,
  InfoCircleOutlined,
  ThunderboltOutlined,
  ExclamationCircleOutlined,
  CheckCircleOutlined,
} from '@ant-design/icons';
import type { WeatherAlert as WeatherAlertType } from '../types';

const { Text, Paragraph, Title } = Typography;

interface WeatherAlertCardProps {
  alerts: WeatherAlertType[];
}

// 严重程度对应的配置
const SEVERITY_CONFIG = {
  critical: {
    color: '#ff4d4f',
    icon: <ThunderboltOutlined style={{ fontSize: 20, color: '#ff4d4f' }} />,
    tag: '紧急',
    alertType: 'error' as const,
  },
  severe: {
    color: '#fa8c16',
    icon: <ExclamationCircleOutlined style={{ fontSize: 20, color: '#fa8c16' }} />,
    tag: '严重',
    alertType: 'warning' as const,
  },
  warning: {
    color: '#faad14',
    icon: <WarningOutlined style={{ fontSize: 20, color: '#faad14' }} />,
    tag: '警告',
    alertType: 'warning' as const,
  },
  info: {
    color: '#1890ff',
    icon: <InfoCircleOutlined style={{ fontSize: 20, color: '#1890ff' }} />,
    tag: '提示',
    alertType: 'info' as const,
  },
};

// 预警类别对应的标签
const CATEGORY_LABELS: Record<string, string> = {
  weather_severe: '恶劣天气',
  temperature_extreme: '温度异常',
  wind_condition: '风力状况',
  road_condition: '道路状况',
  tourism_specific: '旅游提醒',
  air_quality: '空气质量',
  weather_condition: '天气状况',
};

export default function WeatherAlertCard({ alerts }: WeatherAlertCardProps) {
  if (!alerts || alerts.length === 0) {
    return (
      <AntAlert
        message="当前无预警"
        description="天气状况良好，适宜出行"
        type="success"
        showIcon
        icon={<CheckCircleOutlined />}
      />
    );
  }

  return (
    <List
      dataSource={alerts}
      renderItem={(alert) => {
        const config = SEVERITY_CONFIG[alert.severity] || SEVERITY_CONFIG.info;
        const categoryLabel = CATEGORY_LABELS[alert.category] || alert.category;

        return (
          <List.Item style={{ border: 'none', padding: '8px 0' }}>
            <Card
              size="small"
              style={{
                width: '100%',
                borderLeft: `4px solid ${config.color}`,
                borderRadius: 4,
              }}
              bodyStyle={{ padding: 12 }}
            >
              {/* 标题行 */}
              <Space direction="vertical" style={{ width: '100%' }}>
                <Space>
                  {config.icon}
                  <Title level={5} style={{ margin: 0, color: config.color }}>
                    {alert.title}
                  </Title>
                  <Tag color={config.color}>{config.tag}</Tag>
                  <Tag>{categoryLabel}</Tag>
                </Space>

                {/* 预警消息 */}
                <Paragraph style={{ margin: 0, marginBottom: 8 }}>
                  {alert.message}
                </Paragraph>

                {/* 受影响城市 */}
                {alert.affected_cities && alert.affected_cities.length > 0 && (
                  <Space wrap>
                    <Text type="secondary">影响区域:</Text>
                    {alert.affected_cities.map((city) => (
                      <Tag key={city} color="blue" style={{ margin: '0 4px 4px 0' }}>
                        {city}
                      </Tag>
                    ))}
                  </Space>
                )}

                {/* 旅游影响 */}
                {alert.tourism_impact && (
                  <div style={{ marginTop: 8, padding: '8px 12px', background: '#fafafa', borderRadius: 4 }}>
                    <Text type="secondary" strong>
                      旅游影响:
                    </Text>
                    <br />
                    <Text style={{ fontSize: 13 }}>{alert.tourism_impact}</Text>
                  </div>
                )}

                {/* 可执行建议 */}
                {alert.actionable_advice && alert.actionable_advice.length > 0 && (
                  <div style={{ marginTop: 8 }}>
                    <Text type="secondary" strong>
                      建议:
                    </Text>
                    <ul style={{ margin: '4px 0 0 0', paddingLeft: 16 }}>
                      {alert.actionable_advice.map((advice, index) => (
                        <li key={index}>
                          <Text style={{ fontSize: 13 }}>{advice}</Text>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </Space>
            </Card>
          </List.Item>
        );
      }}
    />
  );
}

// 添加类型定义到 types/index.ts
/*
export interface WeatherAlert {
  id: string;
  severity: 'info' | 'warning' | 'severe' | 'critical';
  category: string;
  title: string;
  message: string;
  affected_cities: string[];
  tourism_impact: string;
  actionable_advice: string[];
  valid_from: string;
  valid_until?: string;
  source: string;
  metadata: Record<string, unknown>;
}
*/
