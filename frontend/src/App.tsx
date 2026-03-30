import { useEffect, useState } from 'react';
import { Layout, Spin, message } from 'antd';
import Dashboard from './pages/Dashboard';
import { getOverview } from './services/api';
import './App.css';

const { Header, Content } = Layout;

function App() {
  const [loading, setLoading] = useState(true);
  const [overview, setOverview] = useState<any>(null);

  useEffect(() => {
    loadOverview();
  }, []);

  const loadOverview = async () => {
    try {
      const res = await getOverview();
      setOverview(res.data);
      setLoading(false);
    } catch (error) {
      message.error('数据加载失败，请检查后端服务');
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <Spin size="large" tip="加载数据中..." />
      </div>
    );
  }

  return (
    <Layout className="app-layout">
      <Header className="app-header">
        <div className="header-content">
          <div className="logo">
            <span className="logo-icon">◈</span>
            <span className="logo-text">IT岗位招聘数据分析</span>
          </div>
          <div className="header-stats">
            <div className="stat-item">
              <span className="stat-label">数据量</span>
              <span className="stat-value glow-text">
                {overview?.total_jobs?.toLocaleString()}
              </span>
            </div>
            <div className="stat-item">
              <span className="stat-label">平均薪资</span>
              <span className="stat-value glow-text">
                ¥{(overview?.avg_salary / 1000).toFixed(1)}k
              </span>
            </div>
          </div>
        </div>
      </Header>
      <Content className="app-content">
        <Dashboard />
      </Content>
    </Layout>
  );
}

export default App;
