/**
 * 企业端主页面
 */
import { useState } from 'react';
import { Tabs } from 'antd';
import {
  DashboardOutlined,
  BarChartOutlined,
} from '@ant-design/icons';
import EnterpriseDashboard from './EnterpriseDashboard';
import EnterpriseAnalytics from './EnterpriseAnalytics';

export default function EnterprisePage() {
  const [activeTab, setActiveTab] = useState('dashboard');

  const tabItems = [
    {
      key: 'dashboard',
      label: (
        <span>
          <DashboardOutlined />
          数据看板
        </span>
      ),
      children: <EnterpriseDashboard />,
    },
    {
      key: 'analytics',
      label: (
        <span>
          <BarChartOutlined />
          客户分析
        </span>
      ),
      children: <EnterpriseAnalytics />,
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
        className="enterprise-tabs"
      />
      <style>{`
        .enterprise-tabs .ant-tabs-content {
          flex: 1;
          height: 100%;
        }
        .enterprise-tabs .ant-tabs-tabpane {
          height: 100%;
        }
      `}</style>
    </div>
  );
}
