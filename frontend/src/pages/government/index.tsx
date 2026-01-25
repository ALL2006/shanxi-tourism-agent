/**
 * 政府端主页面
 */
import { useState } from 'react';
import { Tabs } from 'antd';
import {
  DashboardOutlined,
  FireOutlined,
} from '@ant-design/icons';
import GovernmentDashboard from './GovernmentDashboard';
import GovernmentHeatmap from './GovernmentHeatmap';

export default function GovernmentPage() {
  const [activeTab, setActiveTab] = useState('dashboard');

  const tabItems = [
    {
      key: 'dashboard',
      label: (
        <span>
          <DashboardOutlined />
          决策指挥舱
        </span>
      ),
      children: <GovernmentDashboard />,
    },
    {
      key: 'heatmap',
      label: (
        <span>
          <FireOutlined />
          热力图分析
        </span>
      ),
      children: <GovernmentHeatmap />,
    },
  ];

  return (
    <Tabs
      activeKey={activeTab}
      onChange={setActiveTab}
      items={tabItems}
      size="middle"
    />
  );
}
