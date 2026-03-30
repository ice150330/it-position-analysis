import { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, List, Tag } from 'antd';
import {
  DatabaseOutlined,
  MoneyCollectOutlined,
  TeamOutlined,
  EnvironmentOutlined,
  ArrowRightOutlined,
} from '@ant-design/icons';
import { Link } from 'react-router-dom';
import { getOverview, getJobs } from '../services/api';
import './Overview.css';

const Overview = () => {
  const [overview, setOverview] = useState<any>(null);
  const [hotJobs, setHotJobs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    const [overviewRes, jobsRes] = await Promise.all([
      getOverview(),
      getJobs({ page_size: 10, sort_by: 'date_desc' }),
    ]);
    setOverview(overviewRes.data);
    setHotJobs(jobsRes.data.jobs);
    setLoading(false);
  };

  const quickLinks = [
    { title: '城市分析', desc: '查看各城市薪资分布', path: '/city', color: '#2563eb', icon: <EnvironmentOutlined /> },
    { title: '经验分析', desc: '了解职业成长路径', path: '/experience', color: '#7c3aed', icon: <MoneyCollectOutlined /> },
    { title: '技术栈', desc: '热门技术趋势分析', path: '/tech', color: '#f97316', icon: <TeamOutlined /> },
    { title: '数据挖掘', desc: 'AI智能分析洞察', path: '/mining', color: '#10b981', icon: <DatabaseOutlined /> },
  ];

  return (
    <div className="overview-page">
      {/* 统计卡片 */}
      <Row gutter={[24, 24]} className="stats-row">
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card" loading={loading}>
            <Statistic
              title="总职位数"
              value={overview?.total_jobs}
              prefix={<DatabaseOutlined className="stat-icon blue" />}
              suffix="条"
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card" loading={loading}>
            <Statistic
              title="平均薪资"
              value={overview?.avg_salary}
              prefix={<MoneyCollectOutlined className="stat-icon purple" />}
              formatter={(v) => `¥${(Number(v)/1000).toFixed(1)}k`}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card" loading={loading}>
            <Statistic
              title="覆盖公司"
              value={overview?.total_companies}
              prefix={<TeamOutlined className="stat-icon orange" />}
              suffix="家"
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card" loading={loading}>
            <Statistic
              title="热门城市"
              value={overview?.top_city}
              prefix={<EnvironmentOutlined className="stat-icon green" />}
            />
          </Card>
        </Col>
      </Row>

      {/* 快捷入口 */}
      <Row gutter={[24, 24]} style={{ marginTop: 24 }}>
        {quickLinks.map((link, idx) => (
          <Col xs={24} sm={12} lg={6} key={idx}>
            <Link to={link.path}>
              <Card className="quick-link-card" hoverable
                style={{ borderTop: `4px solid ${link.color}` }}
              >
                <div className="quick-link-content">
                  <div className="quick-icon" style={{ color: link.color }}>
                    {link.icon}
                  </div>
                  <div className="quick-text">
                    <h3>{link.title}</h3>
                    <p>{link.desc}</p>
                  </div>
                  <ArrowRightOutlined className="quick-arrow" />
                </div>
              </Card>
            </Link>
          </Col>
        ))}
      </Row>

      {/* 热门职位 */}
      <Row style={{ marginTop: 24 }}>
        <Col span={24}>
          <Card title="🔥 最新热门职位" loading={loading}>
            <List
              dataSource={hotJobs}
              renderItem={(job) => (
                <List.Item>
                  <List.Item.Meta
                    title={<div className="job-title">
                      <span>{job.job_name}</span>
                      <Tag color="blue">{job.salary_display}</Tag>
                    </div>}
                    description={`${job.company_name} · ${job.area} · ${job.job_exp_clean}`}
                  />
                </List.Item>
              )}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Overview;
