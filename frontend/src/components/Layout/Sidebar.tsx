import React from 'react';
import { Layout, Menu } from 'antd';
import {
  HomeOutlined,
  EnvironmentOutlined,
  RiseOutlined,
  CodeOutlined,
  RobotOutlined,
  GlobalOutlined,
} from '@ant-design/icons';
import { Link, useLocation } from 'react-router-dom';
import './Sidebar.css';

const { Sider } = Layout;

interface SidebarProps {
  collapsed: boolean;
}

const menuItems = [
  {
    key: '/',
    icon: <HomeOutlined />,
    label: <Link to="/">首页概览</Link>,
  },
  {
    key: '/city',
    icon: <EnvironmentOutlined />,
    label: <Link to="/city">城市分析</Link>,
  },
  {
    key: '/experience',
    icon: <RiseOutlined />,
    label: <Link to="/experience">经验分析</Link>,
  },
  {
    key: '/tech',
    icon: <CodeOutlined />,
    label: <Link to="/tech">技术栈</Link>,
  },
  {
    key: '/mining',
    icon: <RobotOutlined />,
    label: <Link to="/mining">数据挖掘</Link>,
  },
  {
    key: '/v2/dashboard',
    icon: <GlobalOutlined />,
    label: <Link to="/v2/dashboard">多维数据</Link>,
  },
];

const Sidebar: React.FC<SidebarProps> = ({ collapsed }) => {
  const location = useLocation();

  return (
    <Sider
      trigger={null}
      collapsible
      collapsed={collapsed}
      className="sidebar"
      theme="light"
    >
      <div className="sidebar-logo">
        <div className="logo-icon">◈</div>
        {!collapsed && <span className="logo-text">IT招聘分析</span>}
      </div>
      <Menu
        mode="inline"
        selectedKeys={[location.pathname]}
        items={menuItems}
        className="sidebar-menu"
      />
    </Sider>
  );
};

export default Sidebar;
