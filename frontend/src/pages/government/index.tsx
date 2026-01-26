/**
 * 政府端主页面
 */
import { useState } from 'react';
import { Tabs } from 'antd';
import {
  DashboardOutlined,
  FireOutlined,
  LineChartOutlined,
  BarChartOutlined,
  DatabaseOutlined,
} from '@ant-design/icons';
import GovernmentDashboard from './GovernmentDashboard';
import GovernmentHeatmap from './GovernmentHeatmap';
import GovernmentPrediction from './GovernmentPrediction';
import GovernmentDataScreen from './GovernmentDataScreen';
import { Heatmap3D } from '../../components/3d';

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
    {
      key: 'heatmap3d',
      label: (
        <span>
          <BarChartOutlined />
          3D热力图
        </span>
      ),
      children: (
        <div style={{ height: '600px' }}>
          <Heatmap3D
            data={Array.from({ length: 100 }, (_, i) => ({
              position: {
                x: (Math.random() - 0.5) * 20,
                y: Math.random() * 2,
                z: (Math.random() - 0.5) * 15,
              },
              value: Math.random() * 6000,
            }))}
          />
        </div>
      ),
    },
    {
      key: 'prediction',
      label: (
        <span>
          <LineChartOutlined />
          预测分析
        </span>
      ),
      children: <GovernmentPrediction />,
    },
    {
      key: 'bigscreen',
      label: (
        <span>
          <DatabaseOutlined />
          实时数据大屏
        </span>
      ),
      children: <GovernmentDataScreen />,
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
