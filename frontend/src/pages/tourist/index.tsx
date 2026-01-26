/**
 * 游客端主页面
 */
import { useState } from 'react';
import { Tabs } from 'antd';
import {
  MessageOutlined,
  AppstoreOutlined,
  CalendarOutlined,
  HotelOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import TouristChat from './TouristChat';
import TouristAttractions from './TouristAttractions';
import TouristItinerary from './TouristItinerary';
import TouristHotels from './TouristHotels';
import TouristRecommendations from './TouristRecommendations';

export default function TouristPage() {
  const [activeTab, setActiveTab] = useState('chat');

  const tabItems = [
    {
      key: 'chat',
      label: (
        <span>
          <MessageOutlined />
          智能对话
        </span>
      ),
      children: <TouristChat />,
    },
    {
      key: 'attractions',
      label: (
        <span>
          <AppstoreOutlined />
          景点推荐
        </span>
      ),
      children: <TouristAttractions />,
    },
    {
      key: 'itinerary',
      label: (
        <span>
          <CalendarOutlined />
          行程规划
        </span>
      ),
      children: <TouristItinerary />,
    },
    {
      key: 'hotels',
      label: (
        <span>
          <HotelOutlined />
          酒店预订
        </span>
      ),
      children: <TouristHotels />,
    },
    {
      key: 'recommendations',
      label: (
        <span>
          <ThunderboltOutlined />
          智能推荐
        </span>
      ),
      children: <TouristRecommendations />,
    },
  ];

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={tabItems}
        size="middle"
        tabBarStyle={{ marginBottom: 8, paddingLeft: 0, paddingRight: 0 }}
        style={{ flex: 1, display: 'flex', flexDirection: 'column' }}
        className="tourist-tabs"
      />
      <style>{`
        .tourist-tabs .ant-tabs-content {
          flex: 1;
          height: 100%;
        }
        .tourist-tabs .ant-tabs-tabpane {
          height: 100%;
        }
      `}</style>
    </div>
  );
}
