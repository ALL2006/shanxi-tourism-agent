/**
 * 数据源切换组件
 */
import React from 'react';
import { Select, Tag, Space, Tooltip } from 'antd';
import { DatabaseOutlined, InfoCircleOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import { useDataSourceStore, type DataSource } from '../stores/dataSourceStore';

const DataSourceSwitcher: React.FC = () => {
  const { t } = useTranslation();
  const { dataSource, setDataSource } = useDataSourceStore();

  const options = [
    {
      label: (
        <Space size={8}>
          <DatabaseOutlined />
          <span>{t('dataSource.mock')}</span>
        </Space>
      ),
      value: 'mock' as DataSource,
    },
    {
      label: (
        <Space size={8}>
          <DatabaseOutlined />
          <span>{t('dataSource.real')}</span>
        </Space>
      ),
      value: 'real' as DataSource,
    },
  ];

  const config = {
    mock: {
      text: t('dataSource.demoMode'),
      color: '#faad14',
      bgColor: '#fffbe6',
      borderColor: '#ffe58f',
      tooltip: t('dataSource.demoTooltip'),
    },
    real: {
      text: t('dataSource.productionMode'),
      color: '#52c41a',
      bgColor: '#f6ffed',
      borderColor: '#b7eb8f',
      tooltip: t('dataSource.productionTooltip'),
    },
  };

  const currentConfig = config[dataSource];

  return (
    <Space size={12}>
      <Select
        value={dataSource}
        onChange={setDataSource}
        options={options}
        style={{ minWidth: 140 }}
        size="large"
      />
      <Tooltip title={currentConfig.tooltip}>
        <Tag
          color={currentConfig.color}
          style={{
            margin: 0,
            padding: '4px 12px',
            fontSize: 13,
            fontWeight: 500,
            borderRadius: 4,
            cursor: 'help',
          }}
        >
          {currentConfig.text}
        </Tag>
      </Tooltip>
      <Tooltip title={t('dataSource.switchTooltip')}>
        <InfoCircleOutlined style={{ color: '#8c8c8c', fontSize: 16 }} />
      </Tooltip>
    </Space>
  );
};

export default DataSourceSwitcher;
