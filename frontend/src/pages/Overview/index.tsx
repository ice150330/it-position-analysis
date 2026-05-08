import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import ReactECharts from 'echarts-for-react';
import KpiCard from '../../components/KpiCard';
import GlassCard from '../../components/v2/GlassCard';
import { useAsync } from '../../hooks/useAsync';

import {
  IconBriefcase, IconDollar, IconBuilding, IconMapPin,
  IconTrendUp, IconCode, IconUsers, IconArrowRight,
  IconChart, IconCpu, IconBrain, IconCompass
} from '../../icons';
import { getOverview, getCitySalary, getTechTrends, getJobs } from '../../services/api';
import type { OverviewData, CitySalary, TechTrend, Job } from '../../types';
import styles from './Overview.module.css';

interface OverviewAsyncData {
  overview: OverviewData;
  cityData: CitySalary[];
  techData: TechTrend[];
  hotJobs: Job[];
}

const containerVariants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.1 },
  },
};

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] } },
};

const Overview: React.FC = () => {
  const { data: overviewData, loading, error, execute: loadData } = useAsync<OverviewAsyncData>();

  useEffect(() => {
    const fetchData = async (): Promise<OverviewAsyncData> => {
      const [ov, city, tech, jobs] = await Promise.all([
        getOverview(),
        getCitySalary(10),
        getTechTrends(12),
        getJobs({ page_size: 8, sort_by: 'date_desc' }),
      ]);

      const cityResponse = city as { data: { cities: CitySalary[] } };
      const techResponse = tech as { data: { keywords: TechTrend[] } };

      return {
        overview: ov.data,
        cityData: cityResponse.data.cities,
        techData: techResponse.data.keywords,
        hotJobs: jobs.data?.jobs || [],
      };
    };

    loadData(fetchData());
  }, [loadData]);

  const overview = overviewData?.overview;
  const cityData = overviewData?.cityData || [];
  const techData = overviewData?.techData || [];
  const hotJobs = overviewData?.hotJobs || [];

  const cityChartOption = {
    backgroundColor: 'transparent',
    grid: { left: 80, right: 24, top: 16, bottom: 16 },
    xAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
      axisLabel: { color: 'var(--text-tertiary)', formatter: (v: number) => `¥${(v / 1000).toFixed(0)}k` },
    },
    yAxis: {
      type: 'category',
      data: cityData.map(d => d.city).reverse(),
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: 'var(--text-secondary)' },
    },
    series: [{
      type: 'bar',
      data: cityData.map(d => d.avg_salary).reverse(),
      itemStyle: {
        borderRadius: [0, 6, 6, 0],
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: 'rgba(79, 70, 229, 0.7)' },
            { offset: 1, color: 'rgba(79, 70, 229, 1)' },
          ],
        },
      },
      barWidth: 16,
      label: {
        show: true,
        position: 'right',
        color: 'var(--text-tertiary)',
        formatter: (p: any) => `¥${(p.value / 1000).toFixed(1)}k`,
      },
    }],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'var(--chart-tooltip-bg)',
      borderColor: 'var(--chart-tooltip-border)',
      textStyle: { color: 'var(--chart-tooltip-text)' },
      formatter: (params: any) => {
        const p = params[0];
        return `<div style="font-weight:600;color:var(--color-primary)">${p.name}</div>
                <div>平均薪资: ¥${p.value?.toLocaleString()}</div>`;
      },
    },
  };

  const techChartOption = {
    backgroundColor: 'transparent',
    grid: { left: 16, right: 16, top: 16, bottom: 16 },
    xAxis: {
      type: 'category',
      data: techData.map(d => d.keyword),
      axisLine: { lineStyle: { color: 'var(--border-light)' } },
      axisLabel: { color: 'var(--text-tertiary)', rotate: 30 },
      axisTick: { show: false },
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
      axisLabel: { color: 'var(--text-tertiary)' },
    },
    series: [{
      type: 'bar',
      data: techData.map((d, i) => ({
        value: d.count,
        itemStyle: {
          borderRadius: [4, 4, 0, 0],
          color: ['#4F46E5', '#0D9488', '#D97706', '#7C3AED', '#BE185D', '#0891B2'][i % 6],
        },
      })),
      barWidth: '50%',
    }],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'var(--chart-tooltip-bg)',
      borderColor: 'var(--chart-tooltip-border)',
      textStyle: { color: 'var(--chart-tooltip-text)' },
    },
  };

  const quickLinks = [
    { title: '数据分析', desc: '多维数据探索', path: '/analytics', icon: <IconChart size={24} />, color: 'primary' },
    { title: '行业探索', desc: '公司与领域洞察', path: '/explore', icon: <IconCompass size={24} />, color: 'secondary' },
    { title: '数据挖掘', desc: 'AI算法驱动', path: '/mining', icon: <IconCpu size={24} />, color: 'tertiary' },
    { title: '趋势洞察', desc: '智能预测推荐', path: '/insights', icon: <IconBrain size={24} />, color: 'quaternary' },
  ];

  return (
    <div className={styles.overview}>
      {error && (
        <motion.div
          className={styles.errorBanner}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <span>加载失败: {error.message}</span>
          <button onClick={() => loadData((async (): Promise<OverviewAsyncData> => {
            const [ov, city, tech, jobs] = await Promise.all([
              getOverview(),
              getCitySalary(10),
              getTechTrends(12),
              getJobs({ page_size: 8, sort_by: 'date_desc' }),
            ]);
            const cityResponse = city as { data: { cities: CitySalary[] } };
            const techResponse = tech as { data: { keywords: TechTrend[] } };
            return {
              overview: ov.data,
              cityData: cityResponse.data.cities,
              techData: techResponse.data.keywords,
              hotJobs: jobs.data?.jobs || [],
            };
          })())}>重试</button>
        </motion.div>
      )}

      {/* Hero Section */}
      <motion.section
        className={styles.hero}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <h1 className={styles.heroTitle}>
          <span className="gradient-text">IT岗位招聘</span>
          <br />
          <span>数据分析平台</span>
        </h1>
        <p className={styles.heroSubtitle}>
          洞察招聘市场趋势 · 探索薪资分布规律 · 发现职业发展机会
        </p>
        <div className={styles.heroStats}>
          <div className={styles.heroStat}>
            <span className={styles.heroStatValue}>{overview?.total_jobs?.toLocaleString() || '—'}</span>
            <span className={styles.heroStatLabel}>职位数据</span>
          </div>
          <div className={styles.heroStatDivider} />
          <div className={styles.heroStat}>
            <span className={styles.heroStatValue}>{overview?.total_companies?.toLocaleString() || '—'}</span>
            <span className={styles.heroStatLabel}>覆盖公司</span>
          </div>
          <div className={styles.heroStatDivider} />
          <div className={styles.heroStat}>
            <span className={styles.heroStatValue}>{overview?.top_city || '—'}</span>
            <span className={styles.heroStatLabel}>热门城市</span>
          </div>
        </div>
      </motion.section>

      {/* KPI Cards */}
      <motion.section
        className={styles.kpiGrid}
        variants={containerVariants}
        initial="hidden"
        animate="show"
      >
        <motion.div variants={itemVariants}>
          <KpiCard
            title="总职位数"
            value={overview?.total_jobs || 0}
            suffix="条"
            trend={12.5}
            icon={<IconBriefcase size={24} />}
            color="primary"
            delay={0}
          />
        </motion.div>
        <motion.div variants={itemVariants}>
          <KpiCard
            title="平均薪资"
            value={Math.round(overview?.avg_salary || 0)}
            prefix="¥"
            trend={8.3}
            icon={<IconDollar size={24} />}
            color="secondary"
            delay={0.1}
          />
        </motion.div>
        <motion.div variants={itemVariants}>
          <KpiCard
            title="入驻公司"
            value={overview?.total_companies || 0}
            suffix="家"
            trend={5.2}
            icon={<IconBuilding size={24} />}
            color="tertiary"
            delay={0.2}
          />
        </motion.div>
        <motion.div variants={itemVariants}>
          <KpiCard
            title="热门城市"
            value={overview?.city_count || 0}
            suffix="个"
            icon={<IconMapPin size={24} />}
            color="quaternary"
            delay={0.3}
          />
        </motion.div>
      </motion.section>

      {/* Charts Row */}
      <motion.section
        className={styles.chartsRow}
        variants={containerVariants}
        initial="hidden"
        animate="show"
      >
        <motion.div variants={itemVariants} className={styles.chartCell}>
          <GlassCard>
            <div className={styles.chartHeader}>
              <h3 className={styles.chartTitle}>
                <IconTrendUp size={18} className={styles.chartIcon} />
                城市薪资排行 TOP10
              </h3>
              <Link to="/analytics" className={styles.chartLink}>
                查看更多 <IconArrowRight size={14} />
              </Link>
            </div>
            <div className={styles.chartBody}>
              {loading ? (
                <div className={styles.chartSkeleton} />
              ) : (
                <ReactECharts option={cityChartOption} style={{ height: 300 }} />
              )}
            </div>
          </GlassCard>
        </motion.div>

        <motion.div variants={itemVariants} className={styles.chartCell}>
          <GlassCard>
            <div className={styles.chartHeader}>
              <h3 className={styles.chartTitle}>
                <IconCode size={18} className={styles.chartIcon} />
                技术热度排行
              </h3>
              <Link to="/analytics" className={styles.chartLink}>
                查看更多 <IconArrowRight size={14} />
              </Link>
            </div>
            <div className={styles.chartBody}>
              {loading ? (
                <div className={styles.chartSkeleton} />
              ) : (
                <ReactECharts option={techChartOption} style={{ height: 300 }} />
              )}
            </div>
          </GlassCard>
        </motion.div>
      </motion.section>

      {/* Quick Links */}
      <motion.section
        className={styles.quickLinks}
        variants={containerVariants}
        initial="hidden"
        animate="show"
      >
        <motion.h2 variants={itemVariants} className={styles.sectionTitle}>
          <span className="gradient-text">功能入口</span>
        </motion.h2>
        <div className={styles.quickGrid}>
          {quickLinks.map((link) => (
            <motion.div key={link.path} variants={itemVariants}>
              <Link to={link.path} className={styles.quickLink}>
                <GlassCard>
                  <div className={styles.quickCard}>
                    <div className={styles.quickIcon} style={{
                      color: link.color === 'primary' ? 'var(--color-primary)' :
                             link.color === 'secondary' ? 'var(--color-secondary)' :
                             link.color === 'tertiary' ? 'var(--color-tertiary)' : 'var(--color-quaternary)',
                      background: link.color === 'primary' ? 'var(--color-primary-light)' :
                                 link.color === 'secondary' ? 'var(--color-secondary-light)' :
                                 link.color === 'tertiary' ? 'var(--color-tertiary-light)' : 'var(--color-quaternary-light)',
                    }}>
                      {link.icon}
                    </div>
                    <div className={styles.quickInfo}>
                      <h4 className={styles.quickTitle}>{link.title}</h4>
                      <p className={styles.quickDesc}>{link.desc}</p>
                    </div>
                    <IconArrowRight size={18} className={styles.quickArrow} />
                  </div>
                </GlassCard>
              </Link>
            </motion.div>
          ))}
        </div>
      </motion.section>

      {/* Hot Jobs */}
      <motion.section
        className={styles.hotJobs}
        variants={containerVariants}
        initial="hidden"
        animate="show"
      >
        <motion.div variants={itemVariants}>
          <GlassCard>
            <div className={styles.jobsHeader}>
              <h3 className={styles.chartTitle}>
                <IconUsers size={18} className={styles.chartIcon} />
                最新热门职位
              </h3>
            </div>
            <div className={styles.jobsList}>
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <div key={i} className={styles.jobSkeleton} />
                ))
              ) : (
                hotJobs.map((job, idx) => (
                  <motion.div
                    key={idx}
                    className={styles.jobItem}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.05 }}
                  >
                    <div className={styles.jobInfo}>
                      <span className={styles.jobName}>{job.job_name}</span>
                      <span className={styles.jobCompany}>{job.company_name}</span>
                    </div>
                    <div className={styles.jobMeta}>
                      <span className={styles.jobArea}>{job.area}</span>
                      <span className={styles.jobSalary}>{job.salary_display}</span>
                    </div>
                  </motion.div>
                ))
              )}
            </div>
          </GlassCard>
        </motion.div>
      </motion.section>
    </div>
  );
};

export default Overview;
