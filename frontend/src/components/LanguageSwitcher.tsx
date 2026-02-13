/**
 * 语言切换组件
 */
import React from 'react';
import { Select, Space } from 'antd';
import { useTranslation } from 'react-i18next';
import { useAppStore } from '../stores/appStore';
import { SUPPORTED_LANGUAGES, type SupportedLanguage } from '../i18n/config';

const LanguageSwitcher: React.FC = () => {
  const { i18n } = useTranslation();
  const { language, setLanguage } = useAppStore();

  const options = [
    {
      label: (
        <Space size={8}>
          <span>🇨🇳</span>
          <span>{SUPPORTED_LANGUAGES.zh}</span>
        </Space>
      ),
      value: 'zh' as SupportedLanguage,
    },
    {
      label: (
        <Space size={8}>
          <span>🇺🇸</span>
          <span>{SUPPORTED_LANGUAGES.en}</span>
        </Space>
      ),
      value: 'en' as SupportedLanguage,
    },
  ];

  const handleChange = (lang: SupportedLanguage) => {
    setLanguage(lang);
    i18n.changeLanguage(lang);
  };

  return (
    <Select
      value={language}
      onChange={handleChange}
      options={options}
      style={{ minWidth: 120 }}
      size="large"
    />
  );
};

export default LanguageSwitcher;
