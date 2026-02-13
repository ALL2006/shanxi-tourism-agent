/**
 * 山西文旅智能体 - 主应用组件
 */
import React, { useEffect } from 'react';
import { ConfigProvider, theme, Layout, Menu, Button, Space, Badge } from 'antd';
import {
  UserOutlined,
  ShopOutlined,
  BankOutlined,
  MenuUnfoldOutlined,
  MenuFoldOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import zhCN from 'antd/locale/zh_CN';
import enUS from 'antd/locale/en_US';
import { useAppStore } from './stores/appStore';
import { useDataSourceStore } from './stores/dataSourceStore';
import type { UserRole } from './types';
import DataSourceSwitcher from './components/DataSourceSwitcher';
import LanguageSwitcher from './components/LanguageSwitcher';

// 页面组件
import TouristPage from './pages/tourist';
import EnterprisePage from './pages/enterprise';
import GovernmentPage from './pages/government';

const { Header, Sider, Content } = Layout;

// 创建React Query客户端
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000,
    },
  },
});

// 页面图标和颜色配置
const PAGE_CONFIG: Record<UserRole, { icon: React.ReactNode; color: string }> = {
  tourist: { icon: <UserOutlined />, color: '#52c41a' },
  enterprise: { icon: <ShopOutlined />, color: '#1890ff' },
  government: { icon: <BankOutlined />, color: '#722ed1' },
};

function App() {
  const { currentRole, setCurrentRole, sidebarCollapsed, toggleSidebar, language } = useAppStore();
  const { dataSource } = useDataSourceStore();
  const { t } = useTranslation();

  // 同步数据源状态到localStorage
  useEffect(() => {
    localStorage.setItem('dataSource', dataSource);
  }, [dataSource]);

  // 菜单项配置
  const menuItems = [
    {
      key: 'tourist',
      icon: <UserOutlined />,
      label: t('app.sidebar.tourist'),
    },
    {
      key: 'enterprise',
      icon: <ShopOutlined />,
      label: t('app.sidebar.enterprise'),
    },
    {
      key: 'government',
      icon: <BankOutlined />,
      label: t('app.sidebar.government'),
    },
  ];

  // 根据角色渲染页面
  const renderPage = () => {
    switch (currentRole) {
      case 'tourist':
        return <TouristPage />;
      case 'enterprise':
        return <EnterprisePage />;
      case 'government':
        return <GovernmentPage />;
      default:
        return <TouristPage />;
    }
  };

  const currentPage = {
    title: t(`app.pageTitles.${currentRole}`),
    icon: PAGE_CONFIG[currentRole].icon,
    color: PAGE_CONFIG[currentRole].color
  };

  return (
    <QueryClientProvider client={queryClient}>
      <ConfigProvider
        locale={language === 'zh' ? zhCN : enUS}
        theme={{
          algorithm: theme.defaultAlgorithm,
          token: {
            colorPrimary: '#1890ff',
            borderRadius: 8,
            boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
            boxShadowSecondary: '0 2px 8px rgba(0,0,0,0.15)',
          },
          components: {
            Layout: {
              headerBg: '#ffffff',
              headerHeight: 56,
              siderBg: '#001529',
            },
            Menu: {
              darkItemBg: 'transparent',
              darkItemSelectedBg: 'rgba(255, 255, 255, 0.12)',
              darkItemHoverBg: 'rgba(255, 255, 255, 0.08)',
            },
          },
        }}
      >
        <Layout style={{ height: '100vh', background: '#f0f2f5', overflow: 'hidden' }}>
          {/* 侧边栏 */}
          <Sider
            trigger={null}
            collapsible
            collapsed={sidebarCollapsed}
            width={180}
            collapsedWidth={64}
            style={{
              overflow: 'auto',
              height: '100vh',
              position: 'fixed',
              left: 0,
              top: 0,
              bottom: 0,
              background: 'linear-gradient(180deg, #001529 0%, #002140 100%)',
              boxShadow: '2px 0 8px rgba(0,0,0,0.15)',
              zIndex: 10,
            }}
          >
            {/* Logo区域 */}
            <div
              style={{
                height: 56,
                display: 'flex',
                alignItems: 'center',
                justifyContent: sidebarCollapsed ? 'center' : 'flex-start',
                padding: sidebarCollapsed ? 0 : '0 20px',
                borderBottom: '1px solid rgba(255,255,255,0.08)',
                marginBottom: 4,
              }}
            >
              {sidebarCollapsed ? (
                <ThunderboltOutlined style={{ fontSize: 24, color: '#1890ff' }} />
              ) : (
                <Space size={12}>
                  <ThunderboltOutlined style={{ fontSize: 24, color: '#1890ff' }} />
                  <span
                    style={{
                      color: '#fff',
                      fontSize: 18,
                      fontWeight: 600,
                      letterSpacing: 0.5,
                    }}
                  >
                    {t('app.title')}
                  </span>
                </Space>
              )}
            </div>

            {/* 菜单 */}
            <Menu
              theme="dark"
              mode="inline"
              selectedKeys={[currentRole]}
              items={menuItems}
              onClick={({ key }) => setCurrentRole(key as UserRole)}
              style={{
                background: 'transparent',
                border: 'none',
              }}
            />
          </Sider>

          {/* 主内容区 */}
          <Layout
            style={{
              marginLeft: sidebarCollapsed ? 64 : 180,
              height: '100vh',
              display: 'flex',
              flexDirection: 'column',
              transition: 'margin-left 0.2s',
            }}
          >
            {/* 顶部栏 */}
            <Header
              style={{
                padding: '0 20px',
                background: '#fff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                borderBottom: '1px solid #f0f0f0',
                height: 56,
                boxShadow: '0 1px 4px rgba(0,21,41,0.08)',
                flexShrink: 0,
              }}
            >
              <Space size={12}>
                <Button
                  type="text"
                  icon={sidebarCollapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
                  onClick={toggleSidebar}
                  style={{
                    fontSize: 16,
                    width: 40,
                    height: 40,
                    color: 'rgba(0,0,0,0.65)',
                  }}
                />
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <Badge color={currentPage.color} />
                  <span
                    style={{
                      fontSize: 16,
                      fontWeight: 600,
                      color: '#262626',
                    }}
                  >
                    {currentPage.title}
                  </span>
                </div>
              </Space>

              <Space size={16} style={{ alignItems: 'center' }}>
                <DataSourceSwitcher />
                <LanguageSwitcher />
              </Space>
            </Header>

            {/* 内容区 */}
            <Content
              style={{
                flex: 1,
                margin: '8px 8px 8px 8px',
                padding: 0,
                background: 'transparent',
                overflow: 'auto',
                display: 'flex',
                flexDirection: 'column',
              }}
            >
              {renderPage()}
            </Content>
          </Layout>
        </Layout>
      </ConfigProvider>
    </QueryClientProvider>
  );
}

export default App;
