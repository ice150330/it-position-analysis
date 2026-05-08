import React, { useState, useEffect } from 'react';
import { Button, Badge, Space } from 'antd';
import { SunOutlined, MoonOutlined, BellOutlined, UserOutlined } from '@ant-design/icons';
import { useTheme } from '../../context/ThemeContext';
import './Header.css';

interface HeaderProps {
  // For compatibility with existing code
  collapsed?: boolean;
  setCollapsed?: (collapsed: boolean) => void;
}

const Header: React.FC<HeaderProps> = ({ collapsed, setCollapsed }) => {
  const { isDark, toggleTheme } = useTheme();
  const [currentTime, setCurrentTime] = useState(new Date());

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('zh-CN', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  };

  const formatDate = (date: Date) => {
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      weekday: 'short',
    });
  };

  return (
    <header className="app-header">
      <div className="header-left">
        {setCollapsed && (
          <Button
            type="text"
            onClick={() => setCollapsed(!collapsed)}
            className="collapse-btn"
          >
            {collapsed ? '☰' : '✕'}
          </Button>
        )}
        <div className="header-logo">
          <span className="logo-icon">◈</span>
          <span className="header-title">IT岗位分析平台</span>
        </div>
      </div>

      <div className="header-center">
        <div className="header-time">
          <span className="time-date">{formatDate(currentTime)}</span>
          <span className="time-value">{formatTime(currentTime)}</span>
        </div>
      </div>

      <div className="header-right">
        <Space size={16}>
          <Button
            type="text"
            icon={isDark ? <SunOutlined /> : <MoonOutlined />}
            onClick={toggleTheme}
            className="theme-toggle-btn"
            title={isDark ? '切换到浅色模式' : '切换到深色模式'}
          />
          <Badge count={5} size="small">
            <Button type="text" icon={<BellOutlined />} className="header-btn" />
          </Badge>
          <Button type="text" icon={<UserOutlined />} className="header-btn" />
        </Space>
      </div>
    </header>
  );
};

export default Header;
