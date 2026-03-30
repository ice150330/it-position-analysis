import React from 'react';
import { Layout, Button, Space, Badge } from 'antd';
import {
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  BellOutlined,
  UserOutlined,
} from '@ant-design/icons';
import './Header.css';

const { Header: AntHeader } = Layout;

interface HeaderProps {
  collapsed: boolean;
  setCollapsed: (collapsed: boolean) => void;
}

const Header: React.FC<HeaderProps> = ({ collapsed, setCollapsed }) => {
  return (
    <AntHeader className="app-header">
      <div className="header-left">
        <Button
          type="text"
          icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
          onClick={() => setCollapsed(!collapsed)}
          className="collapse-btn"
        />
        <span className="header-title">IT岗位招聘数据分析平台</span>
      </div>
      <div className="header-right">
        <Space size={16}>
          <Badge count={5} size="small">
            <Button type="text" icon={<BellOutlined />} className="header-btn" />
          </Badge>
          <Button type="text" icon={<UserOutlined />} className="header-btn" />
        </Space>
      </div>
    </AntHeader>
  );
};

export default Header;
