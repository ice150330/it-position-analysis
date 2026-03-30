import React from 'react';
import { Card } from 'antd';
import { motion } from 'framer-motion';
import styles from './GlassCard.module.css';

interface GlassCardProps {
  children: React.ReactNode;
  title?: React.ReactNode;
  className?: string;
  glowColor?: 'primary' | 'purple' | 'orange' | 'green' | 'none';
  hoverEffect?: boolean;
  onClick?: () => void;
}

/**
 * 玻璃拟态卡片组件 v2.0
 * 特性: 半透明背景、霓虹发光边框、悬浮动效
 */
const GlassCard: React.FC<GlassCardProps> = ({
  children,
  title,
  className = '',
  glowColor = 'primary',
  hoverEffect = true,
  onClick,
}) => {
  const glowClass = glowColor !== 'none' ? styles[`glow-${glowColor}`] : '';
  
  return (
    <motion.div
      className={`${styles.glassCard} ${glowClass} ${className}`}
      whileHover={hoverEffect ? { 
        scale: 1.02,
        boxShadow: '0 0 30px rgba(0, 212, 255, 0.4)',
      } : undefined}
      transition={{ duration: 0.3, ease: 'easeOut' }}
      onClick={onClick}
    >
      {title && (
        <div className={styles.cardHeader}>
          {typeof title === 'string' ? (
            <h3 className={styles.cardTitle}>{title}</h3>
          ) : (
            title
          )}
        </div>
      )}
      <div className={styles.cardContent}>
        {children}
      </div>
      {/* 角落发光装饰 */}
      <div className={styles.cornerGlow} />
    </motion.div>
  );
};

/**
 * 统计数字卡片 - 专门用于展示关键指标
 */
interface StatCardProps {
  title: string;
  value: string | number;
  unit?: string;
  trend?: number;  // 正数上升，负数下降
  icon?: React.ReactNode;
  glowColor?: 'primary' | 'purple' | 'orange' | 'green';
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  unit = '',
  trend,
  icon,
  glowColor = 'primary',
}) => {
  return (
    <GlassCard glowColor={glowColor}>
      <div className={styles.statCard}>
        <div className={styles.statIcon}>{icon}</div>
        <div className={styles.statInfo}>
          <div className={styles.statTitle}>{title}</div>
          <div className={styles.statValue}>
            {value}
            {unit && <span className={styles.statUnit}>{unit}</span>}
          </div>
          {trend !== undefined && (
            <div className={`${styles.statTrend} ${trend >= 0 ? styles.trendUp : styles.trendDown}`}>
              {trend >= 0 ? '↑' : '↓'} {Math.abs(trend)}%
            </div>
          )}
        </div>
      </div>
    </GlassCard>
  );
};

/**
 * 图表卡片 - 专门用于包裹图表组件
 */
interface ChartCardProps {
  title: string;
  children: React.ReactNode;
  height?: number;
  glowColor?: 'primary' | 'purple' | 'orange' | 'green';
  extra?: React.ReactNode;
}

export const ChartCard: React.FC<ChartCardProps> = ({
  title,
  children,
  height = 400,
  glowColor = 'primary',
  extra,
}) => {
  return (
    <GlassCard 
      title={
        <div className={styles.chartCardHeader}>
          <span>{title}</span>
          {extra && <span className={styles.chartCardExtra}>{extra}</span>}
        </div>
      }
      glowColor={glowColor}
    >
      <div className={styles.chartContainer} style={{ height }}>
        {children}
      </div>
    </GlassCard>
  );
};

export default GlassCard;
