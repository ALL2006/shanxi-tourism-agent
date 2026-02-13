/**
 * i18next 国际化配置
 */
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';
import zhTranslation from './locales/zh/translation.json';
import enTranslation from './locales/en/translation.json';

// 支持的语言
export const SUPPORTED_LANGUAGES = {
  zh: '中文',
  en: 'English'
} as const;

export type SupportedLanguage = keyof typeof SUPPORTED_LANGUAGES;

// i18next配置
i18n
  .use(LanguageDetector) // 语言检测
  .use(initReactI18next) // React集成
  .init({
    resources: {
      zh: { translation: zhTranslation },
      en: { translation: enTranslation }
    },
    fallbackLng: 'zh', // 默认语言
    lng: 'zh', // 初始语言

    // 语言检测选项
    detection: {
      order: ['localStorage', 'navigator'], // 检测顺序
      caches: ['localStorage'], // 缓存位置
      lookupLocalStorage: 'shanxi-tourism-language' // localStorage key
    },

    interpolation: {
      escapeValue: false // React已自动转义
    },

    react: {
      useSuspense: false // 禁用Suspense避免加载问题
    },

    debug: import.meta.env.DEV // 开发环境显示调试信息
  });

export default i18n;
