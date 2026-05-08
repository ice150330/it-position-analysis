import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import ReactECharts from 'echarts-for-react';
import { Tabs } from 'antd';
import GlassCard from '../../components/v2/GlassCard';
import GlassButton from '../../components/GlassButton';
import {
  IconMapPin, IconDollar, IconGraduationCap, IconCode,
  IconBarChart, IconPieChart, IconActivity, IconDownload
} from '../../icons';
import { getCitySalary, getExpSalary, getSalaryDistribution, getTechTrends } from '../../services/api';
import type { CitySalary, ExpSalary, SalaryDistribution, TechTrend } from '../../types';
import styles from './Analytics.module.css';

const containerVariants = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.08 } },
};

const itemVariants = {
  hidden: { opacity: 0, y: 24 },
  show: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] } },
};

const Analytics: React.FC = () => {
  const [cityData, setCityData] = useState<CitySalary[]>([]);
  const [expData, setExpData] = useState<ExpSalary[]>([]);
  const [salaryDist, setSalaryDist] = useState<SalaryDistribution[]>([]);
  const [techData, setTechData] = useState<TechTrend[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('city');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [city, exp, salary, tech] = await Promise.all([
        getCitySalary(15),
        getExpSalary(),
        getSalaryDistribution(),
        getTechTrends(15),
      ]);
      setCityData(city.data?.cities || []);
      setExpData(exp.data?.exp_levels || []);
      setSalaryDist(salary.data?.bins || []);
      setTechData(tech.data?.keywords || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const cityOption = {
    backgroundColor: 'transparent',
    grid: { left: 100, right: 40, top: 30, bottom: 30 },
    xAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
      axisLabel: { color: 'var(--text-tertiary)', formatter: (v: number) => `¥${(v/1000).toFixed(0)}k` },
    },
    yAxis: {
      type: 'category',
      data: cityData.map(d => d.city).reverse(),
      axisLine: { show: false },
      axisLabel: { color: 'var(--text-secondary)', fontSize: 13 },
    },
    series: [{
      type: 'bar',
      data: cityData.map(d => d.avg_salary).reverse(),
      itemStyle: {
        borderRadius: [0, 8, 8, 0],
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: 'rgba(79, 70, 229, 0.6)' },
            { offset: 1, color: 'rgba(79, 70, 229, 1)' },
          ],
        },
      },
      barWidth: 18,
      label: { show: true, position: 'right', color: 'var(--text-tertiary)', formatter: (p: { value: number }) => `¥${(p.value/1000).toFixed(1)}k` },
    }],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'var(--chart-tooltip-bg)',
      borderColor: 'var(--chart-tooltip-border)',
      textStyle: { color: 'var(--chart-tooltip-text)' },
    },
  };

  const salaryOption = {
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 30, bottom: 40 },
    xAxis: {
      type: 'category',
      data: salaryDist.map(d => d.range),
      axisLine: { lineStyle: { color: 'var(--border-light)' } },
      axisLabel: { color: 'var(--text-tertiary)', rotate: 30 },
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
      axisLabel: { color: 'var(--text-tertiary)' },
    },
    series: [{
      type: 'bar',
      data: salaryDist.map(d => d.count),
      itemStyle: {
        borderRadius: [8, 8, 0, 0],
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(79, 70, 229, 0.8)' },
            { offset: 1, color: 'rgba(79, 70, 229, 0.3)' },
          ],
        },
      },
      barWidth: '60%',
    }],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'var(--chart-tooltip-bg)',
      borderColor: 'var(--chart-tooltip-border)',
      textStyle: { color: 'var(--chart-tooltip-text)' },
    },
  };

  const expOption = {
    backgroundColor: 'transparent',
    grid: { left: 80, right: 40, top: 30, bottom: 30 },
    xAxis: {
      type: 'category',
      data: expData.map(d => d.exp),
      axisLine: { lineStyle: { color: 'var(--border-light)' } },
      axisLabel: { color: 'var(--text-secondary)' },
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
      axisLabel: { color: 'var(--text-tertiary)', formatter: (v: number) => `¥${(v/1000).toFixed(0)}k` },
    },
    series: [{
      type: 'line',
      data: expData.map(d => d.avg_salary),
      smooth: true,
      symbol: 'circle',
      symbolSize: 10,
      lineStyle: { color: '#D97706', width: 3 },
      itemStyle: { color: '#D97706', borderColor: '#fff', borderWidth: 2 },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(217, 119, 6, 0.25)' },
            { offset: 1, color: 'rgba(217, 119, 6, 0)' },
          ],
        },
      },
    }],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'var(--chart-tooltip-bg)',
      borderColor: 'var(--chart-tooltip-border)',
      textStyle: { color: 'var(--chart-tooltip-text)' },
    },
  };

  const techOption = {
    backgroundColor: 'transparent',
    grid: { left: 30, right: 30, top: 30, bottom: 50 },
    xAxis: {
      type: 'category',
      data: techData.map(d => d.keyword),
      axisLine: { lineStyle: { color: 'var(--border-light)' } },
      axisLabel: { color: 'var(--text-tertiary)', rotate: 35 },
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: 'var(--chart-grid)' } },
      axisLabel: { color: 'var(--text-tertiary)' },
    },
    series: [{
      type: 'bar',
      data: techData.map((d, i) => ({
        value: d.count,
        itemStyle: {
          color: ['#4F46E5', '#0D9488', '#D97706', '#7C3AED', '#BE185D', '#0891B2'][i % 6],
          borderRadius: [4, 4, 0, 0],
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

  const tabs = [
    { key: 'city', label: '城市分析', icon: <IconMapPin size={16} />, option: cityOption, height: 450 },
    { key: 'salary', label: '薪资分布', icon: <IconDollar size={16} />, option: salaryOption, height: 400 },
    { key: 'experience', label: '经验趋势', icon: <IconGraduationCap size={16} />, option: expOption, height: 400 },
    { key: 'tech', label: '技术热度', icon: <IconCode size={16} />, option: techOption, height: 420 },
  ];

  return (
    <motion.div
      className={styles.analytics}
      variants={containerVariants}
      initial="hidden"
      animate="show"
    >
      {/* Header */}
      <motion.div variants={itemVariants} className={styles.header}>
        <div>
          <h1 className={styles.title}>
            <span className="gradient-text">数据分析</span>
          </h1>
          <p className={styles.subtitle}>深度探索招聘市场的多维数据</p>
        </div>
        <GlassButton variant="secondary" size="sm" icon={<IconDownload size={16} />}>
          导出数据
        </GlassButton>
      </motion.div>

      {/* Stats Summary */}
      <motion.div variants={itemVariants} className={styles.summary}>
        <div className={styles.summaryItem}>
          <IconBarChart size={20} className={styles.summaryIcon} />
          <div>
            <div className={styles.summaryValue}>{cityData.length}</div>
            <div className={styles.summaryLabel}>覆盖城市</div>
          </div>
        </div>
        <div className={styles.summaryDivider} />
        <div className={styles.summaryItem}>
          <IconPieChart size={20} className={styles.summaryIcon} />
          <div>
            <div className={styles.summaryValue}>{techData.length}</div>
            <div className={styles.summaryLabel}>技术标签</div>
          </div>
        </div>
        <div className={styles.summaryDivider} />
        <div className={styles.summaryItem}>
          <IconActivity size={20} className={styles.summaryIcon} />
          <div>
            <div className={styles.summaryValue}>{salaryDist.length}</div>
            <div className={styles.summaryLabel}>薪资区间</div>
          </div>
        </div>
        <div className={styles.summaryDivider} />
        <div className={styles.summaryItem}>
          <IconGraduationCap size={20} className={styles.summaryIcon} />
          <div>
            <div className={styles.summaryValue}>{expData.length}</div>
            <div className={styles.summaryLabel}>经验层级</div>
          </div>
        </div>
      </motion.div>

      {/* Main Chart Area */}
      <motion.div variants={itemVariants}>
        <GlassCard>
          <div className={styles.chartContainer}>
            <Tabs
              activeKey={activeTab}
              onChange={setActiveTab}
              className={styles.customTabs}
              items={tabs.map(tab => ({
                key: tab.key,
                label: (
                  <span className={styles.tabLabel}>
                    {tab.icon}
                    {tab.label}
                  </span>
                ),
                children: (
                  <div className={styles.tabContent}>
                    {loading ? (
                      <div className={styles.chartSkeleton} style={{ height: tab.height }} />
                    ) : (
                      <ReactECharts option={tab.option} style={{ height: tab.height }} />
                    )}
                  </div>
                ),
              }))}
            />
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  );
};

export default Analytics;
