import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Row, Col } from 'antd';
import { 
  DashboardOutlined, 
  EnvironmentOutlined,
  RiseOutlined,
  TeamOutlined,
  FireOutlined
} from '@ant-design/icons';
import { StatCard, ChartCard } from '../../components/v2/GlassCard';
import CityRanking from './components/CityRanking';
import TechCloud from './components/TechCloud';
import ChinaMap from '../../components/v2/ChinaMap';
import SkillNetwork from '../../components/v2/SkillNetwork';
import SmartRecommendation from '../../components/v2/SmartRecommendation';
import styles from './Dashboard.module.css';

/**
 * 数据大屏首页 v2.0
 * 核心特性: 沉浸式布局、实时数据、地图热力图、技能网络
 */
const Dashboard: React.FC = () => {
  const [overviewData, setOverviewData] = useState<any>(null);
  const [mapData, setMapData] = useState<any[]>([]);
  const [skillNetworkData, setSkillNetworkData] = useState<any>({ nodes: [], edges: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // 加载概览数据
    Promise.all([
      fetch('/api/v2/overview').then(res => res.json()),
      fetch('/api/v2/map/heatmap').then(res => res.json()),
      fetch('/api/v2/skills/network?center=Python&depth=1').then(res => res.json()),
    ])
      .then(([overview, map, network]) => {
        setOverviewData(overview);
        setMapData(map.data || []);
        setSkillNetworkData(network);
        setLoading(false);
      })
      .catch(err => {
        console.error('加载数据失败:', err);
        setLoading(false);
      });
  }, []);

  const handleCityClick = (city: string) => {
    console.log('点击城市:', city);
    // 可以在这里添加城市详情弹窗
  };

  if (loading) {
    return (
      <div className={styles.loadingContainer}>
        <motion.div
          className={styles.loadingSpinner}
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
        />
        <p className={styles.loadingText}>正在加载数据大屏...</p>
      </div>
    );
  }

  const stats = overviewData?.statistics || {};

  return (
    <div className={styles.dashboard}>
      {/* 顶部统计栏 */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <Row gutter={[16, 16]} className={styles.statsRow}>
          <Col xs={24} sm={12} lg={6}>
            <StatCard
              title="总职位数"
              value={stats.total_jobs?.toLocaleString() || '0'}
              icon={<DashboardOutlined />}
              glowColor="primary"
            />
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <StatCard
              title="平均薪资"
              value={stats.avg_salary?.toLocaleString() || '0'}
              unit="元/月"
              icon={<RiseOutlined />}
              glowColor="orange"
            />
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <StatCard
              title="入驻公司"
              value={stats.total_companies?.toLocaleString() || '0'}
              icon={<TeamOutlined />}
              glowColor="purple"
            />
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <StatCard
              title="远程职位均薪"
              value={stats.remote_avg_salary?.toLocaleString() || '0'}
              unit="元/月"
              icon={<FireOutlined />}
              glowColor="green"
            />
          </Col>
        </Row>
      </motion.div>

      {/* 主体内容区 - 三栏布局 */}
      <Row gutter={[16, 16]} className={styles.mainContent}>
        {/* 左侧 - 城市排行 */}
        <Col xs={24} lg={6}>
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <CityRanking data={overviewData?.top_cities || []} />
          </motion.div>
        </Col>

        {/* 中间 - 中国地图热力图 */}
        <Col xs={24} lg={12}>
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            <ChartCard
              title="全国薪资热力分布"
              height={500}
              glowColor="primary"
              extra={
                <span className={styles.mapLegend}>
                  <EnvironmentOutlined /> 点击查看城市详情
                </span>
              }
            >
              <ChinaMap 
                data={mapData} 
                metric="avg_salary" 
                onCityClick={handleCityClick}
              />
            </ChartCard>
          </motion.div>
        </Col>

        {/* 右侧 - 技术云图 */}
        <Col xs={24} lg={6}>
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
          >
            <TechCloud data={overviewData?.top_skills || []} />
          </motion.div>
        </Col>
      </Row>

      {/* 底部图表区 */}
      <Row gutter={[16, 16]} className={styles.bottomCharts}>
        <Col xs={24} lg={12}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.5 }}
          >
            <ChartCard
              title="技能关联网络"
              height={400}
              glowColor="purple"
            >
              <SkillNetwork 
                nodes={skillNetworkData.nodes || []}
                edges={skillNetworkData.edges || []}
                center={skillNetworkData.center || 'Python'}
              />
            </ChartCard>
          </motion.div>
        </Col>
        <Col xs={24} lg={12}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.6 }}
          >
            <ChartCard
              title="AI智能推荐"
              height={600}
              glowColor="orange"
            >
              <SmartRecommendation />
            </ChartCard>
          </motion.div>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
