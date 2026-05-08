import React from 'react';
import ReactDOM from 'react-dom/client';
import { ConfigProvider } from 'antd';
import App from './App';
import { AppProvider } from './context/AppContext';
import { ThemeProvider } from './context/ThemeContext';
import './styles/theme.css';
import './styles/globals.css';

const antdTheme = {
  token: {
    colorPrimary: '#4F46E5',
    colorBgBase: '#F4F6F8',
    colorBgContainer: '#FFFFFF',
    colorBgElevated: '#FFFFFF',
    colorText: '#1E293B',
    colorTextSecondary: '#475569',
    colorBorder: '#E2E8F0',
    borderRadius: 8,
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  },
  components: {
    Card: {
      colorBgContainer: 'rgba(255,255,255,0.75)',
      colorBorderSecondary: 'rgba(0,0,0,0.06)',
    },
    Table: {
      colorBgContainer: 'rgba(255,255,255,0.75)',
      headerBg: 'rgba(255,255,255,0.9)',
      borderColor: '#E2E8F0',
    },
    Select: {
      colorBgContainer: '#FFFFFF',
      colorBorder: '#E2E8F0',
    },
    Input: {
      colorBgContainer: '#FFFFFF',
      colorBorder: '#E2E8F0',
      colorText: '#1E293B',
    },
    Modal: {
      colorBgElevated: '#FFFFFF',
      contentBg: '#FFFFFF',
      headerBg: '#FFFFFF',
    },
    Menu: {
      colorBgContainer: 'transparent',
      colorItemBgSelected: 'rgba(79, 70, 229, 0.1)',
      colorItemTextSelected: '#4F46E5',
    },
    Button: {
      colorPrimary: '#4F46E5',
      colorPrimaryHover: '#4338CA',
      colorPrimaryActive: '#3730A3',
    },
    Tabs: {
      colorPrimary: '#4F46E5',
      itemSelectedColor: '#4F46E5',
      inkBarColor: '#4F46E5',
    },
  },
};

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider theme={antdTheme}>
      <ThemeProvider>
        <AppProvider>
          <App />
        </AppProvider>
      </ThemeProvider>
    </ConfigProvider>
  </React.StrictMode>,
);
